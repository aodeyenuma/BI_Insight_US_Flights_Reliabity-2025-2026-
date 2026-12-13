# Flight Reliability Data Model

The cleaned model follows a star schema. All cleaned CSVs are in `data/cleaned/`.

```mermaid
erDiagram
    DIMDATE ||--o{ FACTFLIGHTS : "FlightDate"
    DIMAIRLINE ||--o{ FACTFLIGHTS : "AirlineCode"
    DIMAIRPORT ||--o{ FACTFLIGHTS : "Origin"
    DIMAIRPORT ||--o{ FACTFLIGHTS : "Destination"
    DIMDATE ||--o{ FACTDAILYAIRPORTSTATS : "StatDate"
    DIMAIRPORT ||--o{ FACTDAILYAIRPORTSTATS : "AirportCode"

    FACTFLIGHTS {
        int FlightKey
        date FlightDate
        string AirlineCode
        string Origin
        string Destination
        int Cancelled
        int Diverted
        int ArrivalDel15
        int OnTime
    }
    DIMAIRLINE {
        string AirlineKey
        string AirlineCode
        string AirlineName
    }
    DIMAIRPORT {
        string AirportKey
        string IATA
        string AirportName
    }
    DIMDATE {
        date Date
        int Year
        int MonthNumber
        string MonthYear
    }
    FACTDAILYAIRPORTSTATS {
        int DailyAirportKey
        date StatDate
        string AirportCode
        int ScheduledDepartures
        int CancelledFlights
        int DivertedFlights
        decimal ArrivalDelay15Rate
    }
```

## Relationships

| From | To | Cardinality | Status |
|---|---|---|---|
| `DimDate[Date]` | `FactFlights[FlightDate]` | 1:* | Active |
| `DimAirline[AirlineCode]` | `FactFlights[AirlineCode]` | 1:* | Active |
| `DimAirport[AirportKey]` | `FactFlights[Origin]` | 1:* | Active |
| `DimAirport[AirportKey]` | `FactFlights[Destination]` | 1:* | Inactive role; use `USERELATIONSHIP` |
| `DimDate[Date]` | `FactDailyAirportStats[StatDate]` | 1:* | Active |
| `DimAirport[AirportKey]` | `FactDailyAirportStats[AirportCode]` | 1:* | Active |

Set cross-filter direction to **single** for dimensions to facts. Mark `DimDate` as the model date table.

## Slicer and interaction model

- Date range slicers filter `FactFlights[FlightDate]` and `FactDailyAirportStats[StatDate]` through `DimDate[Date]`.
- Airline, origin airport, destination airport, and delay-category slicers cross-filter the report.
- Origin airport uses the active `DimAirport[AirportKey] -> FactFlights[Origin]` relationship.
- Destination airport uses the same single `DimAirport` dimension through the inactive `DimAirport[AirportKey] -> FactFlights[Destination]` relationship and `[Destination Airport Flights]`/destination visual measures with `USERELATIONSHIP`.
- Keep cross-filter direction single from each dimension to facts. Do not duplicate airport dimensions.
