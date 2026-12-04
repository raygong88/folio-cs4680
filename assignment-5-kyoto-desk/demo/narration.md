# Demo narration

## One request, two routes

Kyoto Desk is a one-person travel agency. Two adults want two hours at Lake Kawaguchiko, fifteen minutes to change trains, and an arrival by six. Using a fixed classroom timetable lets us check the team's advice.

## The coordinator assigns the work

The coordinator receives the request and writes four tickets. The planner calculates feasible routes. The editor prepares the passenger handout. The reviewer checks it against the original timetable. Each role passes files to the next.

## Primary and fallback routes

The primary route reaches Kyoto at 16:35 and costs 35,400 yen for two. If the travelers miss the 12:15 bus, they can take the 13:10 bus and reach Kyoto at 17:40 for 36,400 yen.

## What changed after review?

The revised handout gives the arrival and departure times at Mishima. On the primary route the bus arrives at 13:55 and the train leaves at 14:15. The travelers have twenty minutes to change trains, five more than the required fifteen.

## Single-prompt comparison

The one-prompt answer found the same routes and fares. The team’s final handout also shows how much time each connection allows beyond the minimum.

## Reproduce the recorded setup

Open Herdr in the project directory and run `python3 desk.py launch --partner agy`. Codex coordinates and edits. Antigravity plans the route and reviews the draft.
