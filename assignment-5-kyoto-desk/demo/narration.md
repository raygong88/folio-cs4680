# Demo narration

## One request, two routes

Kyoto Desk is a one-person travel agency. Two adults want two hours at Lake Kawaguchiko, fifteen minutes to change trains, and an arrival by six. Using a fixed classroom timetable lets us check the team's advice.

## The coordinator assigns the work

The coordinator receives the request and writes four tickets. The planner calculates feasible routes. The editor prepares the passenger handout. The reviewer checks it against the original timetable. Each role passes files to the next.

## Check every feasible combination

This checker enumerates every feasible combination. The earliest arrival is four thirty-five, for thirty-five thousand four hundred yen for two. Missing the planned bus changes the answer to five forty, with twenty minutes to spare.

## A review that changes the handout

The draft correctly allowed twenty minutes at Mishima. But what if passengers see an earlier train? The reviewer asked for a warning. The revised row names both trains to skip. Each gives just ten minutes to change.

## What did one prompt achieve?

The independent single-prompt answer got both routes and both fares right, and it was shorter. The team added the fare arithmetic and explained why the earlier trains fail. Its advantage here was clarity and traceability, at the cost of extra steps.

## Reproduce the two-tool run

These files came from four separate Work agents. The live launcher assigns two roles to Codex and two to Claude Code in separate Herdr terminals. This host blocks Herdr's local socket, so the recorded case demonstrates the file workflow. On a compatible machine, open Herdr and run the launch command.
