# Power Query Import and Refresh

Create these connections in Power BI Desktop and load the cleaned CSV files:

| Table | Source |
|---|---|
| `DimAirline` | `data/cleaned/DimAirline.csv` |
| `DimAirport` | `data/cleaned/DimAirport.csv` |
| `DimDate` | `data/cleaned/DimDate.csv` |
| `FactFlights` | `data/cleaned/FactFlights.csv` |
| `FactDailyAirportStats` | `data/cleaned/FactDailyAirportStats.csv` |

For each table, choose **Get Data > Text/CSV**, use the cleaned CSV, and set data types:

- `Date`, `FlightDate`, `StatDate`, `FirstFlightDate`, `LastFlightDate`: Date.
- `Year`, `MonthNumber`, `Month`, `Day`, `DayOfWeek`, `FlightKey`, `DailyAirportKey`: Whole number.
- `Latitude`, `Longitude`, delay, rate, and percentage columns: Decimal number.
- Codes, names, cities, states, time blocks, and reason fields: Text.

Create the relationships listed in `MODEL.md`. Do not create the destination relationship as active; keep it inactive and use `Destination Flights`.

Recommended report pages:

1. **Executive reliability**: cards for `[Total Flights]`, `[On-Time Rate]`, `[Cancellation Rate]`, `[Diversion Rate]`, and `[Average Arrival Delay (Minutes)]`; monthly trend.
2. **Airline performance**: airline on-time/cancellation matrix and delay-type waterfall or stacked bar.
3. **Airport performance**: origin and destination maps or tables, plus daily airport volume.
4. **Operations detail**: flight-level table filtered by date, airline, origin, destination, and cancellation reason.

## Slicer and interaction configuration

- Add a date-range slicer using `DimDate[Date]` and sync it across all report pages.
- Add a dropdown slicer for `DimAirline[AirlineName]`.
- Add a dropdown/list slicer for `DimAirport[AirportName]` for origin analysis.
- Add a destination airport dropdown using the inactive destination relationship and `[Destination Airport Flights]`.
- Add a delay category numeric grouping for 0–15, 16–30, 31–60, and 61+ minutes if flight-level filtering is supported.
- In Edit mode, set cross-filtering from KPI cards and summary visuals to detail visuals. Use cross-highlighting only where it improves comparison.
