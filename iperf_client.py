import subprocess
import sys

import parser

SERVER_IP = "10.0.0.1"


def client(server_ip):
    process = subprocess.Popen(
        ["iperf3", "-c", server_ip, "-i", "1"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        output, error = process.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        process.kill()
        output, error = process.communicate()
        error = error or "iperf3 не відповів за 30 секунд"
    return output, error


def main():
    result, error = client(SERVER_IP)
    if error:
        print("Помилка:", error)
        sys.exit(1)

    values = parser.parser(result)
    good = [v for v in values if v["Transfer"] > 2 and v["Bitrate"] > 20]
    for value in good:
        print(value)
    print(f"Інтервалів: {len(values)}, з них Transfer > 2 і Bitrate > 20: {len(good)}")


if __name__ == "__main__":
    main()
