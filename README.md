# Sales Target Tool

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Set monthly / quarterly sales targets (overall or per product), enter actuals -> % achieved and the gap.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules

- % achieved = actual / target x 100; gap = target - actual (a negative gap means the target was exceeded).
- Status: Exceeded (gap < 0), Achieved (gap = 0), Behind (gap > 0).
- Targets and actuals are your own figures — no benchmark is applied.