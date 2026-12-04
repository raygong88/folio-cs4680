"""Enumerate valid routes for the fixed classroom brief using integer minutes."""
import itertools
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def minutes(time):
    hour, minute = map(int, time.split(":"))
    return hour * 60 + minute


def candidates():
    text = (ROOT / "inputs/request.txt").read_text()
    groups = []
    for prefix in "RBK":
        rows = re.findall(r"\b(" + prefix + r"\d+) (\d\d:\d\d)-(\d\d:\d\d) JPY ([\d,]+)", text)
        groups.append([(code, minutes(start), minutes(end), int(fare.replace(",", "")))
                       for code, start, end, fare in rows])
    if not all(groups):
        raise ValueError("Missing timetable rows")
    for rail, bus, train in itertools.product(*groups):
        lake = bus[1] - rail[2]
        connection = train[1] - bus[2]
        slack = minutes("18:00") - train[2]
        if rail[1] >= minutes("08:00") and lake >= 120 and connection >= 15 and slack >= 0:
            yield (rail[0], bus[0], train[0], train[2], lake, connection, slack,
                   2 * (rail[3] + bus[3] + train[3]))


if __name__ == "__main__":
    routes = sorted(candidates(), key=lambda row: row[3])
    print("Route       Kyoto   Lake   Transfer   Slack   Two adults")
    for rail, bus, train, arrival, lake, transfer, slack, total in routes:
        print(f"{rail}-{bus}-{train}    {arrival//60:02}:{arrival%60:02}   {lake:3}m   {transfer:3}m      {slack:3}m    JPY {total:,}")
    best = routes[0]
    fallback = next(row for row in routes if row[1] != best[1] and row[4] > best[4])
    assert best == ("R2", "B2", "K2", 995, 130, 20, 85, 35400)
    assert fallback == ("R2", "B3", "K4", 1060, 185, 20, 20, 36400)
    print("PASS: earliest feasible primary and later-bus fallback verified.")
