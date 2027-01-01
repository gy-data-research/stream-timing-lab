# Stream Timing Lab

How often does one feed deliver an event before another, and how much does the answer depend on the events both feeds deliver?

This small Python study pairs events by ID and compares their first arrival times. It runs offline with the standard library. All example observations are synthetic.

![Sorted differences for 115 synthetic pairs, with a median of one millisecond](timing.svg)

## Run the example

Use Python 3.10 or later from the project directory.

```sh
python timing.py example.csv
python -m unittest
```

To recreate the CSV and chart, run `python demo.py`. This replaces both example files.

## What the example shows

Of 120 distinct event IDs, 115 appear in both feeds. Feed A arrives first for 72 pairs, B arrives first for 38, and 5 tie. The median favors A by 1 ms. The middle 90% of observed differences spans −8 to +12 ms.

| Observation | Count | Treatment |
| --- | ---: | --- |
| A only | 3 | Count separately |
| B only | 2 | Count separately |
| Repeated records | 8 | Keep the earliest timestamp per feed and ID |

Dividing 72 by 115 answers how often A wins among matched events. Dividing 72 by 120 answers how often an A win is observable across the union of IDs. Unmatched events have unknown differences. Treating each as a tie would silently change the question.

## Method

Use a CSV with three columns. Each ID must identify one distinct event across the entire observation window.

```csv
source,event_id,received_ns
A,e001,2000000
B,e001,3500000
```

Record both feeds against one monotonic clock at the same point in the receiving code. For each matched ID, subtract the earliest A timestamp from the earliest B timestamp and divide by one million. Positive values mean A arrived earlier. Percentiles use inclusive linear interpolation.

## Limits

The measurements include local scheduling and buffering. Events near the start or end of a capture can appear in only one feed. For repeated experiments, use a warm-up period and compare separate windows before pooling observations. The example illustrates the method and makes no claim about production systems.
