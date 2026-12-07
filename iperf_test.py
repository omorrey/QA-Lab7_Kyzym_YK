import parser


class TestSuite:
    def test_iperf3_client_connection(self, client, request):
        output, error, server_error = client
        min_transfer = request.config.getoption("--min-transfer")
        min_bitrate = request.config.getoption("--min-bitrate")

        assert not server_error, f"Помилка сервера: {server_error}"
        assert not error, f"Помилка клієнта: {error}"

        intervals = [v for v in parser.parser(output)
                     if parser.duration(v["Interval"]) >= 0.5]
        assert intervals, "У виводі iperf3 немає інтервалів"

        for value in intervals:
            print(value)
            assert value["Transfer"] > min_transfer, (
                f"Інтервал {value['Interval']}: Transfer {value['Transfer']} MBytes, "
                f"очікується більше {min_transfer}")
            assert value["Bitrate"] > min_bitrate, (
                f"Інтервал {value['Interval']}: Bitrate {value['Bitrate']} Mbits/sec, "
                f"очікується більше {min_bitrate}")
