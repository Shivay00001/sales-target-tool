#!/usr/bin/env python3
"""Sim tests for sales-target-tool (no server, no LLM)."""
import sys

import target_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    # (a) overall: target 500000, actual 375000 -> 75%, gap 125000, Behind
    r = target_engine.build(target_engine.parse_inputs(
        {"period": "monthly", "label": "Nov 2026", "target": 500000, "actual": 375000}))
    check("a: pct 75", r["pct_achieved"] == 75, str(r["pct_achieved"]))
    check("a: gap 125000", r["gap"] == 125000, str(r["gap"]))
    check("a: Behind", r["status"] == "Behind")
    # (b) exceeded: actual 600000 -> 120%, gap -100000, Exceeded
    r = target_engine.build(target_engine.parse_inputs(
        {"period": "quarterly", "target": 500000, "actual": 600000}))
    check("b: pct 120 Exceeded", r["pct_achieved"] == 120 and r["status"] == "Exceeded", str(r))
    check("b: gap -100000", r["gap"] == -100000)
    # (c) exact: gap 0, Achieved
    r = target_engine.build(target_engine.parse_inputs(
        {"target": 100000, "actual": 100000}))
    check("c: exact Achieved", r["pct_achieved"] == 100 and r["status"] == "Achieved", str(r))
    # (d) per-product breakdown sums to overall
    r = target_engine.build(target_engine.parse_inputs({
        "period": "monthly", "products": [
            {"product": "Shoes", "target": 300000, "actual": 250000},
            {"product": "Bags", "target": 200000, "actual": 125000}]}))
    check("d: overall pct 75", r["pct_achieved"] == 75, str(r["pct_achieved"]))
    check("d: rows 2", len(r["rows"]) == 2)
    check("d: Shoes 83.33", abs(r["rows"][0]["pct_achieved"] - 83.33) < 0.01, str(r["rows"][0]))
    check("d: Bags gap 75000", r["rows"][1]["gap"] == 75000)
    # (e) zero actual -> 0%
    r = target_engine.build(target_engine.parse_inputs({"target": 50000, "actual": 0}))
    check("e: zero actual 0%", r["pct_achieved"] == 0 and r["status"] == "Behind")
    # validation
    for bad, why in [
            ({"target": 0, "actual": 0}, "zero target"),
            ({"target": -1, "actual": 0}, "negative target"),
            ({"target": 100, "actual": -5}, "negative actual"),
            ({"period": "weekly", "target": 100, "actual": 50}, "bad period"),
            ({"products": []}, "empty products"),
            ({"products": [{"product": "", "target": 1, "actual": 1}]}, "empty product name"),
            ({"products": [{"product": "X", "target": 0, "actual": 0}]}, "product zero/zero"),
            ("not a dict", "non-dict"),
    ]:
        try:
            target_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    # export renders
    r = target_engine.build(target_engine.parse_inputs({"target": 500000, "actual": 375000}))
    md = target_engine.export_text(r, "md")
    check("export md has 75", "75.00" in md, md[:200])
    txt = target_engine.export_text(r, "txt")
    check("export txt has gap", "125,000.00" in txt)

    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
