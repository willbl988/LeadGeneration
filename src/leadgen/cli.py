import argparse
import csv
import os
from dataclasses import asdict
from typing import Iterable

from dotenv import load_dotenv

from leadgen.scanner import LeadResult, LeadScanner


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rowell, GA lead generation agent")
    parser.add_argument("--location", default="Rowell, GA", help="City or area to scan")
    parser.add_argument("--radius-miles", type=int, default=15, help="Search radius in miles")
    parser.add_argument("--output", default="leads.csv", help="Output CSV file")
    parser.add_argument("--query", default="business", help="Search query for Places")
    return parser.parse_args()


def write_csv(results: Iterable[LeadResult], output_path: str) -> None:
    rows = [asdict(result) for result in results]
    if not rows:
        return
    fieldnames = list(rows[0].keys())
    with open(output_path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    load_dotenv()
    args = parse_args()
    api_key = os.environ.get("GOOGLE_PLACES_API_KEY")
    if not api_key:
        raise SystemExit("GOOGLE_PLACES_API_KEY is required")

    scanner = LeadScanner(
        api_key=api_key,
        whois_api_key=os.environ.get("WHOIS_API_KEY"),
    )
    results = list(
        scanner.scan(
            location=args.location,
            radius_miles=args.radius_miles,
            query=args.query,
        )
    )
    write_csv(results, args.output)
    print(f"Wrote {len(results)} leads to {args.output}")


if __name__ == "__main__":
    main()
