# US Flight Reliability BI

This repository contains a flight reliability BI package built from the four attached CSV sources.

## Deliverables

- `data/` - original attached CSV files preserved unchanged.
- `data/cleaned/` - Power BI-ready cleaned fact and dimension tables.
- `CLEANING_REPORT.json` - source hashes, row counts, and cleaning summary.
- `MODEL.md` - star schema and relationship definitions.
- `MEASURES.dax` - DAX measures for reliability, delay, and volume analysis.
- `POWER_QUERY.md` - Power Query import and report setup instructions.
- `dashboard/flight_reliability.html` - standalone preview dashboard.
- `US_Flight_Reliability.pbix` - native Power BI Desktop report file with embedded model and report pages.
- `scripts/build_bi.py` - reproducible cleaning, modeling, and dashboard build script.
- `ASSIGNMENT_PART2_REPORT.md` - Part 2 justification report with exactly six element paragraphs and a conclusion.

## Source coverage

The flight sample contains 500,000 rows from 2025-01-01 through 2026-08-31. The attached airline and airport dimensions cover 14 airlines and 361 airports. The daily airport fact contains 202,872 rows.

## Rebuild

```powershell
python scripts\build_bi.py
```

The source CSV filenames include attachment UUID prefixes. This is preserved by design.

## Power BI

Power BI Desktop can import the cleaned CSV tables directly. Follow `POWER_QUERY.md`, create the relationships in `MODEL.md`, and add the measures in `MEASURES.dax`. No public data was downloaded.

## Assignment 2 dashboard specification

The standalone preview contains exactly six dashboard elements: KPI strip, monthly volume/on-time combo, airline comparison, airport comparison, delay distribution, and operational detail/heatmap. It includes date-from/date-to, airline, origin airport, destination airport, and delay-category slicers; the HTML preview and Power BI documentation define cross-filtering behavior.

The `.pbix` is a saved Power BI Desktop copy of the loaded US flight reliability report (January 2025–August 2026). It contains a native embedded `DataModel` and report definitions; the report has 7 pages and 39 visual definitions.