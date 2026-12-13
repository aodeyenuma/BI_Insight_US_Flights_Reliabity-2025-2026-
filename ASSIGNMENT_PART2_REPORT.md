# Assignment 2 - Part 2: Flight Reliability Dashboard Report

## Element 1: Executive KPI Card / Strip

The five KPI measures summarize the decision context at the top of the dashboard: flight volume, on-time performance, cancellation rate, diversion rate, and average arrival delay. This strip gives executives and operations leaders a fast baseline for overall reliability and is designed to respond to all slicers rather than presenting a disconnected static summary.

## Element 2: Monthly On-Time and Flight Volume Combo Chart

The combo chart combines monthly volume bars with an on-time percentage line so planners can identify whether reliability changes coincide with seasonal demand or capacity pressure. It supports date-range and airline or airport filtering, making it useful for both monthly operations reviews and longer-term network planning.

## Element 3: Airline Reliability Comparison

The airline comparison presents on-time percentage and cancellation percentage side by side, with flight volume available as a scale check. This makes carrier-level differences visible to operational leaders and procurement or network strategy teams while discouraging conclusions from an airline with too little observed volume.

## Element 4: Geographic / Airport View

The airport comparison ranks origin airports by flight volume and on-time performance, providing a clear geographic/airport fallback that does not depend on external map geometry or an internet map service. It helps station managers and network planners identify hubs or stations that deserve capacity, staffing, or disruption-response attention.

## Element 5: Delay Severity / Distribution

The stacked delay-distribution view separates arrival delays into 0–15, 16–30, 31–60, and 61+ minute buckets by airline. The view distinguishes short disruptions from severe operational failures and supports root-cause prioritization for operations, customer experience, and recovery teams.

## Element 6: Operational Trend / Detail Table

The route detail table and month-by-airline heatmap expose patterns behind the headline KPIs, including route-specific reliability and recurring low-performance periods. Analysts and duty managers can use the detail to select a route or airline/date pattern, investigate it operationally, and monitor corrective actions.

## Conclusion

Operational decisions include same-day or weekly actions by airport, airline, and route, such as staffing recovery teams, adjusting ground rotations, contacting delayed carriers, or prioritizing severe-delay follow-up. Strategic decisions include network schedule design, seasonal capacity planning, carrier negotiations, and airport investment priorities based on sustained reliability patterns. Realistic stakeholders include station managers, airline operations leaders, network planning teams, airport operations staff, customer-experience managers, and senior transportation executives. Actionable examples are reopening a staffing review for a low-performing airport, renegotiating or adding buffer to repeated late-arriving routes, and scheduling seasonal capacity where volume and low on-time performance coincide.
