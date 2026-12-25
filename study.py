"""A controlled membership comparison using the free 2022 H2 stock ZIP."""

import argparse
import csv
import hashlib
import io
import json
from decimal import Decimal
from pathlib import Path
from zipfile import ZipFile

SOURCE = "https://historicaldata.net/file/stocks_sample_2022H2.zip"
SHA256 = "b4510d3ebdd93de0b082890ecdd24f438e21b952979762ee9f96ee6c62e8736f"
HERE = Path(__file__).resolve().parent
START = "2022-07-01"
SCREEN = "2022-12-30"
FILES = {
    "KO": "day_by_symbol/KO_day.csv",
    "TSLA": "day_by_symbol/TSLA_day.csv",
    "TWTR": "day_by_symbol/TWTR_day_delisted_2022-10-31.csv",
    "SPY": "day_by_symbol/SPY_day.csv",
}
STOCKS = ("KO", "TSLA", "TWTR")


def prices(rows):
    series = {}
    for row in rows:
        day = row["date"]
        if day in series:
            raise ValueError(f"Duplicate observation on {day}")
        if not row["adj_close"]:
            raise ValueError(f"Missing adjusted close on {day}")
        value = Decimal(row["adj_close"])
        if not value.is_finite() or value <= 0:
            raise ValueError(f"Invalid adjusted close on {day}")
        series[day] = value
    return series


def read_archive(archive):
    if hashlib.sha256(Path(archive).read_bytes()).hexdigest() != SHA256:
        raise ValueError("Sample ZIP changed. Check the source and version before comparing.")
    data = {}
    with ZipFile(archive) as source:
        files = json.loads(source.read("manifest.json"))["files"]
        manifest = {entry["name"]: entry for entry in files}
        for ticker, name in FILES.items():
            raw = source.read(name)
            if len(raw) != manifest[name]["bytes"] or hashlib.sha256(raw).hexdigest() != manifest[name]["sha256"]:
                raise ValueError(f"Unexpected CSV version for {ticker}")
            data[ticker] = prices(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    return data


def buy_and_hold(data, tickers, start, end):
    """Return in percent with the same initial capital per ticker and no rebalancing."""
    if not tickers or start >= end:
        raise ValueError("Need a nonempty basket and two ordered dates")
    growth = [data[t][end] / data[t][start] for t in tickers]
    return 100 * (sum(growth) / len(growth) - 1)


def snapshot(data, tickers, day):
    """Observed membership on one date. Absence alone does not establish delisting."""
    return [t for t in tickers if day in data[t]]


def compare(data, original, screened, start, end):
    base = buy_and_hold(data, original, start, end)
    filtered = buy_and_hold(data, screened, start, end)
    return {
        "start": start, "end": end,
        "original_pct": float(round(base, 6)),
        "screened_pct": float(round(filtered, 6)),
        "screened_minus_original_pp": float(round(filtered - base, 6)),
    }


def analyze(data):
    original = snapshot(data, STOCKS, START)
    screened = snapshot(data, original, SCREEN)
    if original != list(STOCKS) or screened != ["KO", "TSLA"]:
        raise ValueError("Unexpected membership for the reference sample")
    # The ETF supplies observed session dates only. It never enters either basket.
    calendar = sorted(d for d in data["SPY"] if START <= d <= SCREEN)
    if len(calendar) != 127 or calendar[0] != START or calendar[-1] != SCREEN:
        raise ValueError("Incomplete reference calendar")
    end = min(max(data[t]) for t in original)
    shared = [d for d in calendar if d <= end]
    for t in original:
        expected = calendar if t in screened else shared
        if sorted(data[t]) != expected:
            raise ValueError(f"Session gap or unexpected dates for {t}")
    starts = {}
    for day in shared:
        if day < end:
            starts.setdefault(day[:7], day)
    windows = [compare(data, original, screened, d, end) for d in starts.values()]
    checks = {}
    for excluded in original:
        remaining = [t for t in original if t != excluded]
        difference = compare(data, original, remaining, START, end)
        checks[excluded] = difference["screened_minus_original_pp"]
    return {
        "source": SOURCE, "sha256": SHA256, "field": "adj_close",
        "initial_weighting": "equal capital, buy and hold", "calendar_reference": "SPY",
        "original_members": original, "screen_date": SCREEN, "screened_members": screened,
        "observations_by_symbol": {k: len(v) for k, v in data.items()},
        "last_shared_session": end, "shared_sessions": len(shared),
        "close_to_close_intervals": len(shared) - 1,
        "delisting_date_from_filename": FILES["TWTR"][-14:-4],
        "primary": windows[0], "first_session_of_each_month": windows,
        "omit_one_minus_original_pp": checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--write", action="store_true", help="Regenerate results.json and figure.svg")
    args = parser.parse_args()
    result = analyze(read_archive(args.archive))
    from chart import render
    artifacts = {"results.json": json.dumps(result, indent=2) + "\n", "figure.svg": render(result)}
    for name, text in artifacts.items():
        if args.write:
            (HERE / name).write_bytes(text.encode("utf-8"))
        elif text != (HERE / name).read_text(encoding="utf-8"):
            raise SystemExit(f"Mismatch in {name}")
    print("Wrote" if args.write else "Verified", ", ".join(artifacts))
    print(result["primary"])


if __name__ == "__main__":
    main()
