import re

REGEXP = re.compile(
    r"\[\s*\d+\]\s+"
    r"(?P<interval>\d+\.\d+-\d+\.\d+)\s+sec\s+"
    r"(?P<transfer>[\d.]+)\s+(?P<transfer_unit>[KMG]?)Bytes\s+"
    r"(?P<bitrate>[\d.]+)\s+(?P<bitrate_unit>[KMG]?)bits/sec\s+"
    r"(?P<retr>\d+)\s+"
    r"(?P<cwnd>[\d.]+)\s+(?P<cwnd_unit>[KMG]?)Bytes"
)

BYTES = {"": 1, "K": 1024, "M": 1024 ** 2, "G": 1024 ** 3}
BITS = {"": 1, "K": 1000, "M": 1000 ** 2, "G": 1000 ** 3}


def parser(output):
    result = []
    for m in REGEXP.finditer(output):
        transfer = float(m["transfer"]) * BYTES[m["transfer_unit"]]
        bitrate = float(m["bitrate"]) * BITS[m["bitrate_unit"]]
        cwnd = float(m["cwnd"]) * BYTES[m["cwnd_unit"]]
        result.append({
            "Interval": m["interval"],
            "Transfer": round(transfer / BYTES["M"], 2),
            "Bitrate": round(bitrate / BITS["M"], 2),
            "Retr": float(m["retr"]),
            "Cwnd": round(cwnd / BYTES["K"], 2),
        })
    return result


def duration(interval):
    start, end = re.findall(r"\d+\.\d+", interval)
    return float(end) - float(start)
