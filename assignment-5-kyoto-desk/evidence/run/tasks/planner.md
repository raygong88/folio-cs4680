# Timetable analysis
Owner: planner. Inputs: this ticket and the closed classroom timetable and conditions in inputs/request.txt.

Compare the listed combinations for two adults, including what is possible after missing the primary bus. Select the earliest feasible primary arrival and a feasible fallback. Own the feasibility decisions and explain the rejected departures and connections that could mislead a traveler.

Deliver output/analysis.md, then create the empty done/planner marker. Acceptance requires exact leg IDs and times, departure at or after 08:00, lake time of at least 120 minutes, transfer time of at least 15 minutes and arrival by 18:00. Show each route's lake time, transfer, deadline margin, per-person leg fares, party total and arithmetic. Establish earliest feasible arrival and what follows if both eligible buses are missed. Use only the classroom rows and stated assumptions.
