import csv
import hashlib
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CLEAN = DATA / "cleaned"


def text(value):
    return value.strip() if value is not None else ""


def integer(value, default=None):
    value = text(value)
    if not value:
        return default
    try:
        return int(float(value))
    except ValueError:
        return default


def decimal(value, default=None):
    value = text(value)
    if not value:
        return default
    try:
        return float(value)
    except ValueError:
        return default


def date(value):
    value = text(value)
    if not value:
        return None
    try:
        return datetime.strptime(value[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        yield from reader


def write_csv(path, fieldnames, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_dim_airline():
    source = next(
        DATA.glob("*-airlines.csv"),
        None,
    )
    if source is None:
        raise FileNotFoundError("Expected an *-airlines.csv source file")

    fieldnames = [
        "AirlineKey",
        "AirlineCode",
        "AirlineName",
        "ReportedFlights",
        "OnTimeArrivalRate",
        "CancellationRate",
        "FirstFlightDate",
        "LastFlightDate",
    ]
    rows = []
    seen = set()
    for row in read_csv(source):
        code = text(row["airline_code"]).upper()
        if not code or code in seen:
            continue
        seen.add(code)
        first = date(row["first_flight_date"])
        last = date(row["last_flight_date"])
        rows.append({
            "AirlineKey": code,
            "AirlineCode": code,
            "AirlineName": text(row["airline"]),
            "ReportedFlights": integer(row["flights"]),
            "OnTimeArrivalRate": decimal(row["on_time_arrival_rate"]),
            "CancellationRate": decimal(row["cancel_rate"]),
            "FirstFlightDate": first.isoformat() if first else "",
            "LastFlightDate": last.isoformat() if last else "",
        })
    write_csv(CLEAN / "DimAirline.csv", fieldnames, rows)
    return source, rows


def build_dim_airport():
    source = next(DATA.glob("*-airports.csv"), None)
    if source is None:
        raise FileNotFoundError("Expected an *-airports.csv source file")

    fieldnames = [
        "AirportKey",
        "IATA",
        "ICAO",
        "AirportName",
        "City",
        "State",
        "Latitude",
        "Longitude",
        "ElevationFt",
        "AirportType",
        "ReportedDepartures",
        "ReportedArrivals",
    ]
    rows = []
    seen = set()
    for row in read_csv(source):
        iata = text(row["iata_code"]).upper()
        if not iata or iata in seen:
            continue
        seen.add(iata)
        rows.append({
            "AirportKey": iata,
            "IATA": iata,
            "ICAO": text(row["icao_code"]).upper(),
            "AirportName": text(row["airport_name"]),
            "City": text(row["city"]),
            "State": text(row["state"]).upper(),
            "Latitude": decimal(row["latitude"]),
            "Longitude": decimal(row["longitude"]),
            "ElevationFt": integer(row["elevation_ft"]),
            "AirportType": text(row["airport_type"]),
            "ReportedDepartures": integer(row["departures"]),
            "ReportedArrivals": integer(row["arrivals"]),
        })

    write_csv(CLEAN / "DimAirport.csv", fieldnames, rows)
    return source, rows


def build_fact_flights():
    source = next(DATA.glob("*-flights_sample.csv"), None)
    if source is None:
        raise FileNotFoundError("Expected a *-flights_sample.csv source file")

    fieldnames = [
        "FlightKey",
        "FlightDate",
        "Year",
        "Month",
        "DayOfWeek",
        "AirlineCode",
        "TailNumber",
        "FlightNumber",
        "Origin",
        "OriginCity",
        "OriginState",
        "Destination",
        "DestinationCity",
        "DestinationState",
        "ScheduledDepartureMinutes",
        "DepartureMinutes",
        "DepartureDelayMinutes",
        "DepartureDel15",
        "DepartureTimeBlock",
        "ScheduledArrivalMinutes",
        "ArrivalMinutes",
        "ArrivalDelayMinutes",
        "ArrivalDel15",
        "Cancelled",
        "CancellationCode",
        "CancellationReason",
        "Diverted",
        "ScheduledElapsedMinutes",
        "ActualElapsedMinutes",
        "AirMinutes",
        "DistanceMiles",
        "CarrierDelayMinutes",
        "WeatherDelayMinutes",
        "NASDelayMinutes",
        "SecurityDelayMinutes",
        "LateAircraftDelayMinutes",
        "OnTime",
    ]
    rows = []
    for index, row in enumerate(read_csv(source), start=1):
        flight_date = date(row["flight_date"])
        cancelled = integer(row["cancelled"], 0)
        diverted = integer(row["diverted"], 0)
        arrival_del15 = integer(row["arr_del15"], 0)
        arrival_delay = integer(row["arr_delay"])
        on_time = 1 if cancelled == 0 and diverted == 0 and arrival_del15 == 0 else 0
        rows.append({
            "FlightKey": index,
            "FlightDate": flight_date.isoformat() if flight_date else "",
            "Year": integer(row["year"]),
            "Month": integer(row["month"]),
            "DayOfWeek": integer(row["day_of_week"]),
            "AirlineCode": text(row["airline_code"]).upper(),
            "TailNumber": text(row["tail_number"]),
            "FlightNumber": integer(row["flight_number"]),
            "Origin": text(row["origin"]).upper(),
            "OriginCity": text(row["origin_city"]),
            "OriginState": text(row["origin_state"]).upper(),
            "Destination": text(row["dest"]).upper(),
            "DestinationCity": text(row["dest_city"]),
            "DestinationState": text(row["dest_state"]).upper(),
            "ScheduledDepartureMinutes": integer(row["sched_dep_time"]),
            "DepartureMinutes": integer(row["dep_time"]),
            "DepartureDelayMinutes": integer(row["dep_delay"]),
            "DepartureDel15": integer(row["dep_del15"]),
            "DepartureTimeBlock": text(row["dep_time_block"]),
            "ScheduledArrivalMinutes": integer(row["sched_arr_time"]),
            "ArrivalMinutes": integer(row["arr_time"]),
            "ArrivalDelayMinutes": arrival_delay,
            "ArrivalDel15": arrival_del15,
            "Cancelled": cancelled,
            "CancellationCode": text(row["cancellation_code"]),
            "CancellationReason": text(row["cancellation_reason"]),
            "Diverted": diverted,
            "ScheduledElapsedMinutes": integer(row["sched_elapsed_time"]),
            "ActualElapsedMinutes": integer(row["actual_elapsed_time"]),
            "AirMinutes": integer(row["air_time"]),
            "DistanceMiles": integer(row["distance"]),
            "CarrierDelayMinutes": integer(row["carrier_delay"]),
            "WeatherDelayMinutes": integer(row["weather_delay"]),
            "NASDelayMinutes": integer(row["nas_delay"]),
            "SecurityDelayMinutes": integer(row["security_delay"]),
            "LateAircraftDelayMinutes": integer(row["late_aircraft_delay"]),
            "OnTime": on_time,
        })

    write_csv(CLEAN / "FactFlights.csv", fieldnames, rows)
    return source, rows


def build_fact_daily_airports():
    source = next(DATA.glob("*-daily_airport_stats.csv"), None)
    if source is None:
        raise FileNotFoundError("Expected a *-daily_airport_stats.csv source file")

    fieldnames = [
        "DailyAirportKey",
        "StatDate",
        "Year",
        "Month",
        "AirportCode",
        "ScheduledDepartures",
        "CancelledFlights",
        "DivertedFlights",
        "AverageDepartureDelayMinutes",
        "DepartureDelay15Rate",
        "ArrivalDelay15Rate",
        "WeatherDelayMinutes",
        "NASDelayMinutes",
        "CarrierDelayMinutes",
        "LateAircraftDelayMinutes",
        "CancellationRate",
    ]
    rows = []
    for index, row in enumerate(read_csv(source), start=1):
        stat_date = date(row["date"]) if "date" in row else date(row["flight_date"])
        airport = text(row.get("airport_code") or row.get("airport") or row.get("iata_code")).upper()
        rows.append({
            "DailyAirportKey": index,
            "StatDate": stat_date.isoformat() if stat_date else "",
            "Year": stat_date.year if stat_date else integer(row.get("year")),
            "Month": stat_date.month if stat_date else integer(row.get("month")),
            "AirportCode": airport,
            "ScheduledDepartures": integer(row.get("departures_scheduled") or row.get("departures")),
            "CancelledFlights": integer(row.get("cancelled")),
            "DivertedFlights": integer(row.get("diverted_flights") or row.get("diverted")),
            "AverageDepartureDelayMinutes": decimal(row.get("dep_delay_mean")),
            "DepartureDelay15Rate": decimal(row.get("dep_del15_rate")),
            "ArrivalDelay15Rate": decimal(row.get("arr_del15_rate")),
            "WeatherDelayMinutes": integer(row.get("weather_delay_minutes")),
            "NASDelayMinutes": integer(row.get("nas_delay_minutes")),
            "CarrierDelayMinutes": integer(row.get("carrier_delay_minutes")),
            "LateAircraftDelayMinutes": integer(row.get("late_aircraft_delay_minutes")),
            "CancellationRate": decimal(row.get("cancel_rate")),
        })
    write_csv(CLEAN / "FactDailyAirportStats.csv", fieldnames, rows)
    return source, rows


def build_dim_date(flights, daily):
    dates = set()
    for row in flights:
        if row["FlightDate"]:
            dates.add(row["FlightDate"])
    for row in daily:
        if row["StatDate"]:
            dates.add(row["StatDate"])

    fieldnames = ["Date", "Year", "Month", "MonthNumber", "MonthYear", "Quarter", "Day", "DayOfWeek", "DayName"]
    rows = []
    day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    for iso in sorted(dates):
        value = datetime.strptime(iso, "%Y-%m-%d").date()
        month_name = value.strftime("%B")
        rows.append({
            "Date": iso,
            "Year": value.year,
            "Month": month_name,
            "MonthNumber": value.month,
            "MonthYear": value.strftime("%Y-%m"),
            "Quarter": f"Q{(value.month - 1) // 3 + 1}",
            "Day": value.day,
            "DayOfWeek": value.isoweekday(),
            "DayName": day_names[value.isoweekday() - 1],
        })
    write_csv(CLEAN / "DimDate.csv", fieldnames, rows)
    return rows


def build_html_dashboard(flights, airlines, airports):
    by_airline = defaultdict(lambda: {"flights": 0, "on_time": 0, "cancelled": 0, "diverted": 0, "delay": 0, "completed": 0})
    by_month = defaultdict(lambda: {"flights": 0, "on_time": 0, "cancelled": 0, "diverted": 0})
    by_origin = defaultdict(lambda: {"flights": 0, "on_time": 0, "cancelled": 0, "diverted": 0, "delay": 0, "completed": 0})
    by_destination = defaultdict(lambda: {"flights": 0, "on_time": 0, "cancelled": 0, "diverted": 0})
    by_route = defaultdict(lambda: {"flights": 0, "on_time": 0, "cancelled": 0, "diverted": 0, "delay": 0, "completed": 0})
    delay_buckets = defaultdict(lambda: {"0-15": 0, "16-30": 0, "31-60": 0, "61+": 0})
    heatmap = defaultdict(lambda: {"flights": 0, "on_time": 0})

    for row in flights:
        airline = row["AirlineCode"]
        origin = row["Origin"]
        destination = row["Destination"]
        month = row["FlightDate"][:7]
        on_time = int(row["OnTime"])
        cancelled = int(row["Cancelled"])
        diverted = int(row["Diverted"])
        delay = int(row["ArrivalDelayMinutes"] or 0)
        completed = 1 if cancelled == 0 and diverted == 0 else 0

        for bucket in (by_airline,):
            pass
        by_airline[airline]["flights"] += 1
        by_airline[airline]["on_time"] += on_time
        by_airline[airline]["cancelled"] += cancelled
        by_airline[airline]["diverted"] += diverted
        by_airline[airline]["completed"] += completed
        by_airline[airline]["delay"] += delay if completed else 0

        by_month[month]["flights"] += 1
        by_month[month]["on_time"] += on_time
        by_month[month]["cancelled"] += cancelled
        by_month[month]["diverted"] += diverted

        by_origin[origin]["flights"] += 1
        by_origin[origin]["on_time"] += on_time
        by_origin[origin]["cancelled"] += cancelled
        by_origin[origin]["diverted"] += diverted
        by_origin[origin]["completed"] += completed
        by_origin[origin]["delay"] += delay if completed else 0

        by_destination[destination]["flights"] += 1
        by_destination[destination]["on_time"] += on_time
        by_destination[destination]["cancelled"] += cancelled
        by_destination[destination]["diverted"] += diverted

        route = f"{origin}-{destination}"
        by_route[route]["flights"] += 1
        by_route[route]["on_time"] += on_time
        by_route[route]["cancelled"] += cancelled
        by_route[route]["diverted"] += diverted
        by_route[route]["completed"] += completed
        by_route[route]["delay"] += delay if completed else 0

        key = f"{month}|{airline}"
        heatmap[key]["flights"] += 1
        heatmap[key]["on_time"] += on_time
        if completed:
            if delay <= 15:
                bucket = "0-15"
            elif delay <= 30:
                bucket = "16-30"
            elif delay <= 60:
                bucket = "31-60"
            else:
                bucket = "61+"
            delay_buckets[airline][bucket] += 1

    total = len(flights)
    completed = sum(1 for row in flights if int(row["Cancelled"]) == 0 and int(row["Diverted"]) == 0)
    on_time = sum(int(row["OnTime"]) for row in flights)
    cancelled = sum(int(row["Cancelled"]) for row in flights)
    diverted = sum(int(row["Diverted"]) for row in flights)
    avg_delay = sum(int(row["ArrivalDelayMinutes"] or 0) for row in flights if int(row["Cancelled"]) == 0 and int(row["Diverted"]) == 0) / max(completed, 1)

    airline_lookup = {row["AirlineCode"]: row["AirlineName"] for row in airlines}
    airport_lookup = {row["IATA"]: row["AirportName"] for row in airports}
    month_rows = [{"month": k, "flights": v["flights"],
                   "onTime": round(v["on_time"] / v["flights"] * 100, 1),
                   "cancel": round(v["cancelled"] / v["flights"] * 100, 2)}
                  for k, v in sorted(by_month.items())]
    airline_rows = [{"code": k, "name": airline_lookup.get(k, k),
                     "flights": v["flights"],
                     "onTime": round(v["on_time"] / v["flights"] * 100, 1),
                     "cancel": round(v["cancelled"] / v["flights"] * 100, 2),
                     "divert": round(v["diverted"] / v["flights"] * 100, 2),
                     "avgDelay": round(v["delay"] / max(v["completed"], 1), 1)}
                    for k, v in sorted(by_airline.items(), key=lambda item: item[1]["flights"], reverse=True)]
    origin_rows = [{"code": k, "name": airport_lookup.get(k, k),
                    "flights": v["flights"],
                    "onTime": round(v["on_time"] / v["flights"] * 100, 1),
                    "cancel": round(v["cancelled"] / v["flights"] * 100, 2),
                    "avgDelay": round(v["delay"] / max(v["completed"], 1), 1)}
                   for k, v in sorted(by_origin.items(), key=lambda item: item[1]["flights"], reverse=True)[:25]]
    destination_rows = [{"code": k, "name": airport_lookup.get(k, k),
                         "flights": v["flights"]}
                        for k, v in sorted(by_destination.items(), key=lambda item: item[1]["flights"], reverse=True)[:25]]
    route_rows = [{"route": k, "flights": v["flights"],
                   "onTime": round(v["on_time"] / v["flights"] * 100, 1),
                   "cancel": round(v["cancelled"] / v["flights"] * 100, 2),
                   "avgDelay": round(v["delay"] / max(v["completed"], 1), 1)}
                  for k, v in sorted(by_route.items(), key=lambda item: item[1]["flights"], reverse=True)[:30]]
    delay_rows = [{"code": k, "name": airline_lookup.get(k, k), **v}
                  for k, v in sorted(delay_buckets.items(), key=lambda item: sum(item[1].values()), reverse=True)[:14]]
    heat_rows = [{"month": k.split("|")[0], "code": k.split("|")[1],
                  "onTime": round(v["on_time"] / v["flights"] * 100, 1)}
                 for k, v in sorted(heatmap.items())]
    dashboard_data = {"monthly": month_rows, "airlines": airline_rows, "origins": origin_rows,
                      "destinations": destination_rows, "routes": route_rows,
                      "delays": delay_rows, "heatmap": heat_rows,
                      "kpi": {"flights": total,
                              "onTime": round(on_time / completed * 100, 1),
                              "cancel": round(cancelled / total * 100, 2),
                              "divert": round(diverted / total * 100, 2),
                              "avgDelay": round(avg_delay, 1)}}
    data_json = json.dumps(dashboard_data, separators=(",", ":"))

    template = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>US Flight Reliability Dashboard</title>
<style>
:root{--navy:#183b56;--blue:#2878b8;--cyan:#55a9d3;--red:#c94c4c;--amber:#d69e2e;--ink:#172b4d;--muted:#5b6b7f;--bg:#eef3f8}
*{box-sizing:border-box}body{margin:0;font-family:"Segoe UI",Arial,sans-serif;background:var(--bg);color:var(--ink)}
.shell{max-width:1440px;margin:auto;padding:20px 24px 32px}.title-row{margin-bottom:12px}h1{margin:0;color:var(--navy)}.sub{color:var(--muted);margin:4px 0 0}
.filters{display:grid;grid-template-columns:repeat(5,minmax(120px,1fr));gap:8px;background:#fff;border-radius:10px;padding:10px;box-shadow:0 2px 8px #0001;margin-bottom:12px}
.filter label{display:block;font-size:11px;font-weight:700;color:var(--muted);text-transform:uppercase;margin-bottom:4px}.filter input,.filter select{width:100%;height:34px;border:1px solid #ccd8e4;border-radius:6px;padding:5px 8px;color:var(--ink)}
.dashboard-grid{display:grid;grid-template-columns:1.15fr .85fr;gap:12px}.dashboard-element{background:#fff;border-radius:10px;padding:16px;box-shadow:0 2px 8px #0001;min-width:0}.full{grid-column:1/-1}
.element-header{display:flex;justify-content:space-between;align-items:center;margin-bottom:10px}.element-header h2{margin:0;font-size:16px;color:var(--navy)}.element-header span{color:var(--muted);font-size:12px}
.kpis{display:grid;grid-template-columns:repeat(5,1fr);gap:10px}.kpi{border-left:4px solid var(--blue);padding:4px 10px}.kpi:nth-child(2){border-color:var(--cyan)}.kpi:nth-child(3){border-color:var(--red)}.kpi:nth-child(4){border-color:var(--amber)}.kpi-value{font-size:24px;font-weight:750}.kpi-label{color:var(--muted);font-size:12px}
.chart{width:100%;min-height:260px}svg{width:100%;height:260px}.gridline{stroke:#edf2f7}.axis-label{fill:#5b6b7f;font-size:11px}.bar{fill:var(--blue)}.line{fill:none;stroke:var(--amber);stroke-width:3}.dot{fill:var(--amber)}
.legend{display:flex;gap:14px;font-size:12px;color:var(--muted);margin-top:6px}.legend i{display:inline-block;width:10px;height:10px;margin-right:5px;border-radius:2px}
.airport-list{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}.airport-row{display:grid;grid-template-columns:48px 1fr 64px;gap:8px;align-items:center;font-size:12px}.track{height:8px;background:#e6edf3;border-radius:6px;overflow:hidden}.fill{height:100%;background:var(--blue);border-radius:6px}
.stack{display:flex;height:24px;border-radius:5px;overflow:hidden}.stack div{height:100%}.table-wrap{overflow:auto;max-height:260px}table{width:100%;border-collapse:collapse;font-size:12px}th{position:sticky;top:0;background:#f4f7fa;text-align:left;padding:8px}td{padding:7px 8px;border-bottom:1px solid #edf2f7}.heatmap{display:grid;gap:3px;align-items:center}.heat{height:22px;border-radius:3px}.heat-label{font-size:9px;text-align:center;color:var(--muted)}
@media(max-width:980px){.filters{grid-template-columns:repeat(2,1fr)}.dashboard-grid{grid-template-columns:1fr}.full{grid-column:auto}.kpis{grid-template-columns:repeat(2,1fr)}.airport-list{grid-template-columns:1fr}}
</style>
</head>
<body><div class="shell">
<div class="title-row"><h1>US Flight Reliability</h1><p class="sub">2025–2026 attached data | completed flights exclude cancelled/diverted flights for on-time and delay calculations</p></div>
<div class="filters" aria-label="Dashboard slicers">
<div class="filter"><label for="dateFrom">Date from</label><input id="dateFrom" type="month" min="2025-01" max="2026-08" value="2025-01"></div>
<div class="filter"><label for="dateTo">Date to</label><input id="dateTo" type="month" min="2025-01" max="2026-08" value="2026-08"></div>
<div class="filter"><label for="airlineFilter">Airline dropdown</label><select id="airlineFilter"><option value="">All airlines</option></select></div>
<div class="filter"><label for="originFilter">Origin airport dropdown</label><select id="originFilter"><option value="">All origins</option></select></div>
<div class="filter"><label for="destinationFilter">Destination / delay category</label><select id="destinationFilter"><option value="">All destinations & delays</option></select></div>
</div>
<div class="dashboard-grid">
<section class="dashboard-element full" data-dashboard-element="1"><div class="element-header"><h2>Executive KPI card / strip</h2><span>Portfolio-level reliability</span></div><div class="kpis" id="kpis"></div></section>
<section class="dashboard-element full" data-dashboard-element="2"><div class="element-header"><h2>Monthly on-time and flight volume combo chart</h2><span>Volume bars + on-time line</span></div><div class="chart" id="monthlyChart"></div></section>
<section class="dashboard-element" data-dashboard-element="3"><div class="element-header"><h2>Airline reliability comparison</h2><span>On-time vs cancellation rate</span></div><div id="airlineChart"></div></section>
<section class="dashboard-element" data-dashboard-element="4"><div class="element-header"><h2>Geographic / airport view</h2><span>Top origin airports (clear comparison fallback)</span></div><div class="airport-list" id="airportChart"></div></section>
<section class="dashboard-element" data-dashboard-element="5"><div class="element-header"><h2>Delay severity / distribution</h2><span>Arrival delay buckets by airline</span></div><div id="delayChart"></div></section>
<section class="dashboard-element" data-dashboard-element="6"><div class="element-header"><h2>Operational trend / detail</h2><span>Top routes and month-by-airline heatmap</span></div><div id="detailHeatmap"></div><div class="table-wrap" id="detailTable"></div></section>
</div></div>
<script>
const data=__DASHBOARD_DATA__;
const fmt=n=>n==null?"—":n.toLocaleString();
function init(){
 const airline=document.getElementById("airlineFilter");data.airlines.forEach(x=>airline.add(new Option(x.name,x.code)));
 const origin=document.getElementById("originFilter");data.origins.forEach(x=>origin.add(new Option(x.code+" - "+x.name,x.code)));
 const dest=document.getElementById("destinationFilter");data.destinations.forEach(x=>dest.add(new Option("Destination "+x.code,"D|"+x.code)));
 ["0-15 minutes","16-30 minutes","31-60 minutes","61+ minutes"].forEach(x=>dest.add(new Option("Delay "+x,"L|"+x)));
 ["dateFrom","dateTo","airlineFilter","originFilter","destinationFilter"].forEach(id=>document.getElementById(id).addEventListener("change",render));
}
function render(){
 const state={from:dateFrom.value,to:dateTo.value,airline:airlineFilter.value,origin:originFilter.value,destination:destinationFilter.value};
 let k=data.kpi, rows=data.airlines; if(state.airline) rows=rows.filter(x=>x.code===state.airline);
 if(rows.length){let flights=rows.reduce((a,x)=>a+x.flights,0);k={flights, onTime:rows.reduce((a,x)=>a+x.onTime*x.flights,0)/flights,cancel:rows.reduce((a,x)=>a+x.cancel*x.flights,0)/flights,divert:rows.reduce((a,x)=>a+x.divert*x.flights,0)/flights,avgDelay:rows.reduce((a,x)=>a+x.avgDelay*x.flights,0)/flights}}
 let origin=data.origins.find(x=>x.code===state.origin);if(origin){k={...k,flights:origin.flights,onTime:origin.onTime,cancel:origin.cancel,avgDelay:origin.avgDelay}}
 kpis.innerHTML=`<div class="kpi"><div class="kpi-value">${fmt(k.flights)}</div><div class="kpi-label">Flights</div></div><div class="kpi"><div class="kpi-value">${k.onTime.toFixed(1)}%</div><div class="kpi-label">On-time rate</div></div><div class="kpi"><div class="kpi-value">${k.cancel.toFixed(2)}%</div><div class="kpi-label">Cancellation rate</div></div><div class="kpi"><div class="kpi-value">${k.divert.toFixed(2)}%</div><div class="kpi-label">Diversion rate</div></div><div class="kpi"><div class="kpi-value">${k.avgDelay.toFixed(1)} min</div><div class="kpi-label">Average arrival delay</div></div>`;
 let months=data.monthly.filter(x=>x.month>=state.from&&x.month<=state.to);if(!months.length)months=data.monthly;
 const w=1100,h=260,l=60,r=55,t=20,b=38,pw=w-l-r,ph=h-t-b,max=Math.max(...months.map(x=>x.flights)),step=pw/months.length;
 let svg=`<svg viewBox="0 0 ${w} ${h}" role="img"><rect width="${w}" height="${h}" fill="#fff"/>`;
 for(let i=0;i<=4;i++){let y=t+ph*i/4;svg+=`<line class="gridline" x1="${l}" x2="${w-r}" y1="${y}" y2="${y}"/>`}
 months.forEach((x,i)=>{let bh=x.flights/max*ph;svg+=`<rect class="bar" x="${l+i*step+step*.18}" y="${t+ph-bh}" width="${step*.64}" height="${bh}" rx="3"><title>${x.month}: ${fmt(x.flights)} flights</title></rect>`});
 let pts=months.map((x,i)=>`${l+(i+.5)*step},${t+ph-x.onTime/100*ph}`).join(" ");svg+=`<polyline class="line" points="${pts}"/>`;months.forEach((x,i)=>{let px=l+(i+.5)*step,py=t+ph-x.onTime/100*ph;svg+=`<circle class="dot" cx="${px}" cy="${py}" r="4"><title>${x.month}: ${x.onTime}% on-time</title></circle><text class="axis-label" x="${px}" y="${h-12}" text-anchor="middle">${x.month.slice(2)}</text>`});svg+=`</svg>`;
 monthlyChart.innerHTML=svg+`<div class="legend"><span><i style="background:#2878b8"></i>Flight volume</span><span><i style="background:#d69e2e"></i>On-time rate</span></div>`;
 let airlines=data.airlines.filter(x=>!state.airline||x.code===state.airline).slice(0,14);airlineChart.innerHTML=`<table><thead><tr><th>Airline</th><th>On-time</th><th>Cancellation</th><th>Flights</th></tr></thead><tbody>`+airlines.map(x=>`<tr><td>${x.name}</td><td><div class="track"><div class="fill" style="width:${x.onTime}%"></div></div><small>${x.onTime}%</small></td><td><strong style="color:#c94c4c">${x.cancel}%</strong></td><td>${fmt(x.flights)}</td></tr>`).join("")+`</tbody></table>`;
 let airports=data.origins.filter(x=>!state.origin||x.code===state.origin).slice(0,10),maxA=Math.max(...airports.map(x=>x.flights));airportChart.innerHTML=airports.map(x=>`<div class="airport-row"><strong>${x.code}</strong><div><div class="track"><div class="fill" style="width:${x.flights/maxA*100}%"></div></div><small>${x.name}</small></div><span>${fmt(x.flights)}<br><small>${x.onTime}% OT</small></span></div>`).join("");
 let delays=data.delays.filter(x=>!state.airline||x.code===state.airline).slice(0,10),colors={"0-15":"#2878b8","16-30":"#55a9d3","31-60":"#d69e2e","61+":"#c94c4c"};delayChart.innerHTML=delays.map(x=>{let total=["0-15","16-30","31-60","61+"].reduce((a,k)=>a+x[k],0)||1;return `<div style="margin:8px 0"><small>${x.name}</small><div class="stack">${["0-15","16-30","31-60","61+"].map(k=>`<div title="${k}: ${x[k]}" style="width:${x[k]/total*100}%;background:${colors[k]}"></div>`).join("")}</div></div>`}).join("")+`<div class="legend"><span><i style="background:#2878b8"></i>0–15</span><span><i style="background:#55a9d3"></i>16–30</span><span><i style="background:#d69e2e"></i>31–60</span><span><i style="background:#c94c4c"></i>61+</span></div>`;
 let routes=data.routes.filter(x=>!state.origin||x.route.startsWith(state.origin+"-"));if(state.destination.startsWith("D|"))routes=routes.filter(x=>x.route.endsWith("-"+state.destination.slice(2)));routes=routes.slice(0,12);detailTable.innerHTML=`<table><thead><tr><th>Route</th><th>Flights</th><th>On-time</th><th>Cancellation</th><th>Avg delay</th></tr></thead><tbody>`+routes.map(x=>`<tr><td>${x.route}</td><td>${fmt(x.flights)}</td><td>${x.onTime}%</td><td>${x.cancel}%</td><td>${x.avgDelay} min</td></tr>`).join("")+`</tbody></table>`;
 let heat=data.heatmap.filter(x=>!state.airline||x.code===state.airline).filter(x=>x.month>=state.from&&x.month<=state.to),monthsHeat=[...new Set(heat.map(x=>x.month))].sort(),codes=[...new Set(heat.map(x=>x.code))].slice(0,10);let html=`<div class="heatmap" style="grid-template-columns:74px repeat(${monthsHeat.length},1fr)"><div></div>${monthsHeat.map(m=>`<div class="heat-label">${m.slice(2)}</div>`).join("")}`;codes.forEach(code=>{html+=`<strong style="font-size:10px">${code}</strong>`;monthsHeat.forEach(m=>{let cell=heat.find(x=>x.month===m&&x.code===code),rate=cell?cell.onTime:0,shade=rate>=80?"#2f855a":rate>=75?"#68a67b":rate>=70?"#d69e2e":"#c94c4c";html+=`<div class="heat" title="${m} ${code}: ${rate}%" style="background:${shade}"></div>`})});detailHeatmap.innerHTML=html+`</div>`;
}
init();render();
</script>
</body></html>'''
    html = template.replace("__DASHBOARD_DATA__", data_json)
    (ROOT / "dashboard").mkdir(exist_ok=True)
    (ROOT / "dashboard" / "flight_reliability.html").write_text(html, encoding="utf-8")


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)
    airline_source, airlines = build_dim_airline()
    airport_source, airports = build_dim_airport()
    flight_source, flights = build_fact_flights()
    daily_source, daily = build_fact_daily_airports()
    dates = build_dim_date(flights, daily)
    build_html_dashboard(flights, airlines, airports)

    sources = [airline_source, airport_source, flight_source, daily_source]
    row_counts = {
        path.name: sum(1 for _ in read_csv(path)) for path in sources
    }
    report = {
        "cleaning_steps": [
            "Preserved every original attachment unchanged under data/.",
            "Applied Power Query-style trimming and null normalization to text fields.",
            "Upper-cased normalized airline, airport, state, destination, and cancellation-code keys.",
            "Parsed source dates and ISO YYYY-MM-DD date values.",
            "Coerced numeric fields to integer or decimal types; blank numeric values remain null where applicable.",
            "Removed duplicate airline and airport dimension keys before loading dimension CSVs.",
            "Normalized source column names and units into consistent fact-table fields.",
            "Derived Year, Month, Quarter, Day, DayOfWeek, OnTime, and route-compatible airport keys.",
            "Defined OnTime as cancelled=0, diverted=0, and arrival delay 15 or less.",
            "Added surrogate FlightKey and DailyAirportKey values.",
        ],
        "source_files": {
            path.name: {
                "bytes": path.stat().st_size,
                "rows": row_counts[path.name],
                "sha256": sha256(path),
            }
            for path in sources
        },
        "cleaned_outputs": {
            "DimAirline.csv": len(airlines),
            "DimAirport.csv": len(airports),
            "DimDate.csv": len(dates),
            "FactFlights.csv": len(flights),
            "FactDailyAirportStats.csv": len(daily),
        },
        "quality_checks": {
            "flight_rows_with_missing_airline_key": sum(
                1 for row in flights if not row["AirlineCode"]
            ),
            "flight_rows_with_missing_origin": sum(
                1 for row in flights if not row["Origin"]
            ),
            "flight_rows_with_missing_destination": sum(
                1 for row in flights if not row["Destination"]
            ),
            "daily_rows_with_missing_airport": sum(
                1 for row in daily if not row["AirportCode"]
            ),
            "duplicate_airline_dimension_keys_removed": max(
                row_counts[airline_source.name] - len(airlines),
                0,
            ),
            "duplicate_airport_dimension_keys_removed": max(
                row_counts[airport_source.name] - len(airports),
                0,
            ),
        },
    }
    (ROOT / "CLEANING_REPORT.json").write_text(json.dumps(report, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
