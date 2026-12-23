# Task 01: Define process constraints (simulated warehouse)

## Run (Python 3, no extra libraries)
    python simulate.py input/practice-data.csv output/schedule.csv
    python simulate.py tests/synthetic_empty.csv

## Workflow
input/practice-data.csv (unchanged) -> checks C01-C05, C07-C11 -> queue simulation -> check C06 -> output/schedule.csv

## Station map
| Station | Capacity | Jobs | Busy (min) | Total wait (min) | Last finish (min) |
|---|---|---|---|---|---|
| 1 | 1 | 5 | 30 | 3 | 61 |
| 2 | 1 | 5 | 28 | 11 | 59 |
| 3 | 1 | 5 | 26 | 3 | 69 |
| 4 | 1 | 5 | 26 | 10 | 67 |
| 5 | 1 | 4 | 25 | 6 | 59 |

Full constraints: output/constraints-table.csv

## Decisions
- One job per station: the data gives no capacity, so the simplest value is used.
- Priority, then arrival, then job_id: urgent jobs go first and ties are repeatable.
- No preemption.
- Queue limit of 3 is an assumed value, not taken from the data.
- Invalid input rejects the whole file. No value is filled in or dropped.

## Result
All 24 jobs are accepted. Total wait is 33 min and the longest wait is 9 min (JOB-0007).

## Changes to data
The original input is unchanged. The schedule adds start_min, wait_min and end_min. Files named synthetic_* were made for testing only.

## Limitations
- Capacity, queue limit and arrival window are assumptions and need confirmation.
- No travel time, breakdowns, setup time or variation in processing time.
- Each job visits one station only.
- arrival_min is limited to 0-60, but some jobs finish after minute 60.
- Small fictional sample, so results say nothing about a real warehouse.
