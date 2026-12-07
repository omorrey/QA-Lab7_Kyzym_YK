import configparser
import time
from pathlib import Path

import paramiko
import pytest

import iperf_client


def pytest_addoption(parser):
    parser.addoption("--min-transfer", type=float, default=2.0)
    parser.addoption("--min-bitrate", type=float, default=20.0)
    parser.addoption("--no-server", action="store_true")


def run(ssh, command):
    _, stdout, stderr = ssh.exec_command(command, timeout=15)
    code = stdout.channel.recv_exit_status()
    return code, stderr.read().decode()


@pytest.fixture(scope="session")
def config():
    ini = configparser.ConfigParser(interpolation=None)
    if not ini.read(Path(__file__).with_name("config.ini")):
        pytest.fail("Немає файлу config.ini")
    return ini["server"]


@pytest.fixture(scope="function")
def server(request, config):
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(config["host"], username=config["username"],
                password=config["password"], timeout=10)
    print("\nSSH-з'єднання відкрито")
    try:
        run(ssh, "pkill -x iperf3")
        error = ""
        if request.config.getoption("--no-server"):
            print("iperf3-сервер не запускається (--no-server)")
        else:
            _, error = run(ssh, "iperf3 -s -D")
            time.sleep(1)
            if run(ssh, "pgrep -x iperf3")[0] == 0:
                print("iperf3-сервер запущено")
            else:
                error = error or "iperf3-сервер не запустився"
        yield error
    finally:
        run(ssh, "pkill -x iperf3")
        ssh.close()
        print("\niperf3 зупинено, SSH-з'єднання закрито")


@pytest.fixture(scope="function")
def client(server, config):
    output, error = iperf_client.client(config["host"])
    return output, error, server
