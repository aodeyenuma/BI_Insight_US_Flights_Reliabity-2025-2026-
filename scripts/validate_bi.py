import csv
import re
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CLEAN = DATA / "cleaned"


def rows(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        data = list(reader)
    return reader.fieldnames, data


def source_files():
    patterns = ("*-airlines.csv", "*-airports.csv", "*-daily_airport_stats.csv", "*-flights_sample.csv")
    return [next(DATA.glob(pattern)) for pattern in patterns]


def main():
    checks = []
    sources = source_files()
    expected = {
        "airlines": 14,
        "airports": 361,
        "daily_airport_stats": 202872,
        "flights_sample": 500000,
    }

    for source in sources:
        _, data = rows(source)
        kind = next(key for key in expected if key in source.name)
        checks.append((f"{source.name}: row count", len(data) == expected[kind], len(data)))

    _, airlines = rows(CLEAN / "DimAirline.csv")
    _, airports = rows(CLEAN / "DimAirport.csv")
    _, dates = rows(CLEAN / "DimDate.csv")
    _, flights = rows(CLEAN / "FactFlights.csv")
    _, daily = rows(CLEAN / "FactDailyAirportStats.csv")

    checks.append(("DimAirline unique key", len({r["AirlineCode"] for r in airlines}) == len(airlines), len(airlines)))
    checks.append(("DimAirport unique key", len({r["IATA"] for r in airports}) == len(airports), len(airports)))
    checks.append(("DimDate unique key", len({r["Date"] for r in dates}) == len(dates), len(dates)))
    checks.append(("FactFlights row count", len(flights) == 500000, len(flights)))
    checks.append(("FactDailyAirportStats row count", len(daily) == 202872, len(daily)))

    airline_codes = {r["AirlineCode"] for r in airlines}
    airport_codes = {r["IATA"] for r in airports}
    missing_airline = {r["AirlineCode"] for r in flights} - airline_codes
    missing_origin = {r["Origin"] for r in flights} - airport_codes
    missing_destination = {r["Destination"] for r in flights} - airport_codes
    missing_daily_airports = {r["AirportCode"] for r in daily} - airport_codes
    checks.append(("Flight airline keys covered", not missing_airline, len(missing_airline)))
    checks.append(("Flight origin keys covered", not missing_origin, len(missing_origin)))
    checks.append(("Flight destination keys covered", not missing_destination, len(missing_destination)))
    checks.append(("Daily airport keys covered", not missing_daily_airports, len(missing_daily_airports)))

    flight_dates = [r["FlightDate"] for r in flights if r["FlightDate"]]
    checks.append(("Flight date range", (min(flight_dates), max(flight_dates)) == ("2025-01-01", "2026-08-31"), (min(flight_dates), max(flight_dates))))
    checks.append(("Dashboard exists", (ROOT / "dashboard" / "flight_reliability.html").is_file(), str(ROOT / "dashboard" / "flight_reliability.html")))
    checks.append(("Cleaning report exists", (ROOT / "CLEANING_REPORT.json").is_file(), str(ROOT / "CLEANING_REPORT.json")))

    html = (ROOT / "dashboard" / "flight_reliability.html").read_text(encoding="utf-8")
    element_ids = re.findall(r'data-dashboard-element="([1-6])"', html)
    checks.append(("Exactly six dashboard elements", sorted(element_ids) == ["1", "2", "3", "4", "5", "6"], len(element_ids)))
    slicer_ids = ["dateFrom", "dateTo", "airlineFilter", "originFilter", "destinationFilter"]
    checks.append(("Five dashboard slicers", all(f'id="{slicer_id}"' in html for slicer_id in slicer_ids), len(slicer_ids)))

    dax = (ROOT / "MEASURES.dax").read_text(encoding="utf-8")
    required_dax = ["CALCULATE", "FILTER", "SUMX", "TOTALYTD", "DATESYTD", "USERELATIONSHIP", "RANKX", "VAR"]
    missing_dax = [token for token in required_dax if token not in dax]
    checks.append(("Required DAX constructs", not missing_dax, missing_dax))

    report = (ROOT / "ASSIGNMENT_PART2_REPORT.md").read_text(encoding="utf-8")
    element_headings = re.findall(r'^## Element ([1-6]):', report, flags=re.MULTILINE)
    checks.append(("Exactly six report justifications", sorted(element_headings) == ["1", "2", "3", "4", "5", "6"], len(element_headings)))
    checks.append(("Report conclusion present", "## Conclusion" in report and "Operational decisions" in report and "Strategic decisions" in report, "Conclusion section"))

    pbix = ROOT / "US_Flight_Reliability.pbix"
    pbix_valid = False
    pbix_details = "missing"
    if pbix.is_file() and zipfile.is_zipfile(pbix):
        with zipfile.ZipFile(pbix) as archive:
            names = set(archive.namelist())
            pbix_valid = (
                "DataModel" in names
                and "Report/definition/report.json" in names
                and "Report/definition/pages/pages.json" in names
            )
            pbix_details = f"{pbix.stat().st_size} bytes, embedded model and report definitions present"
    checks.append(("Native PBIX package", pbix_valid, pbix_details))

    failed = [check for check in checks if not check[1]]
    for name, ok, detail in checks:
        print(f"{'PASS' if ok is True else 'FAIL'} {name}: {detail}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
