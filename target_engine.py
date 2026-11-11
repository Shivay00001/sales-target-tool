#!/usr/bin/env python3
"""Sales Target Tool — item #93.

Set a monthly/quarterly target (overall or per product), enter
actuals, track % achieved and the gap. Pure arithmetic on the
user's own figures: % achieved = actual / target x 100;
gap = target - actual (negative = exceeded). No benchmark or
"typical" target is invented.
"""
MAX_PRODUCTS = 500

PERIODS = ("monthly", "quarterly")


def _num(value, field, minimum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    return n


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    period = str(payload.get("period", "monthly") or "monthly").strip().lower()
    if period not in PERIODS:
        raise ValueError("period must be 'monthly' or 'quarterly'")
    label = str(payload.get("label", payload.get("month", "")) or "").strip()[:100]
    products = payload.get("products", payload.get("breakdown", None))
    if products is not None:
        if not isinstance(products, list) or not products:
            raise ValueError("products must be a non-empty list")
        if len(products) > MAX_PRODUCTS:
            raise ValueError("too many products (max %d)" % MAX_PRODUCTS)
        parsed = []
        for p in products:
            if not isinstance(p, dict):
                raise ValueError("each product must be an object")
            name = str(p.get("product", p.get("name", "")) or "").strip()
            if not name:
                raise ValueError("product name is required")
            target = _num(p.get("target"), "target for %s" % name, minimum=0)
            actual = _num(p.get("actual"), "actual for %s" % name, minimum=0)
            if target == 0 and actual == 0:
                raise ValueError("target for %s is 0 — set a target" % name)
            parsed.append({"product": name[:200], "target": target, "actual": actual})
        return {"period": period, "label": label, "products": parsed,
                "target": None, "actual": None}
    target = _num(payload.get("target"), "target", minimum=0)
    actual = _num(payload.get("actual"), "actual", minimum=0)
    if target == 0:
        raise ValueError("target must be > 0")
    return {"period": period, "label": label, "products": None,
            "target": target, "actual": actual}


def _row(name, target, actual):
    pct = round(actual / target * 100.0, 2) if target > 0 else 0.0
    gap = round(target - actual, 2)
    status = "Exceeded" if gap < 0 else ("Achieved" if gap == 0 else "Behind")
    return {"product": name, "target": round(target, 2),
            "actual": round(actual, 2), "pct_achieved": pct,
            "gap": gap, "status": status}


def build(inp):
    if inp["products"] is not None:
        rows = [_row(p["product"], p["target"], p["actual"]) for p in inp["products"]]
        target = round(sum(r["target"] for r in rows), 2)
        actual = round(sum(r["actual"] for r in rows), 2)
    else:
        rows = [_row("Overall", inp["target"], inp["actual"])]
        target, actual = inp["target"], inp["actual"]
    overall = _row("Overall", target, actual)
    return {
        "title": "Sales target (%s%s) — %s%% achieved, gap Rs %s"
                 % (inp["period"], (" — " + inp["label"]) if inp["label"] else "",
                    _inr(overall["pct_achieved"]), _inr(overall["gap"])),
        "period": inp["period"],
        "label": inp["label"],
        "target": target,
        "actual": actual,
        "pct_achieved": overall["pct_achieved"],
        "gap": overall["gap"],
        "status": overall["status"],
        "rows": rows,
        "summary": [
            "Target Rs %s, actual Rs %s — %s%% achieved." % (_inr(target), _inr(actual), _inr(overall["pct_achieved"])),
            "Gap: Rs %s (%s)." % (_inr(overall["gap"]), overall["status"].lower()),
        ],
        "footnotes": [
            "% achieved = actual / target x 100; gap = target - actual (negative gap means the target was exceeded).",
            "Targets and actuals are your own figures — no benchmark is applied.",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        lines.append("**Period:** %s%s" % (result["period"], (" — " + result["label"]) if result["label"] else ""))
        lines.append("**Target:** Rs %s" % _inr(result["target"]))
        lines.append("**Actual:** Rs %s" % _inr(result["actual"]))
        lines.append("**Achieved:** %s%%" % _inr(result["pct_achieved"]))
        lines.append("**Gap:** Rs %s (%s)" % (_inr(result["gap"]), result["status"]))
        lines.append("")
        lines.append("## By product")
        for r in result["rows"]:
            lines.append("- %s: target Rs %s, actual Rs %s, %s%%, gap Rs %s (%s)"
                         % (r["product"], _inr(r["target"]), _inr(r["actual"]),
                            _inr(r["pct_achieved"]), _inr(r["gap"]), r["status"]))
    else:
        lines.append(result["title"])
        lines.append("Target: Rs %s" % _inr(result["target"]))
        lines.append("Actual: Rs %s" % _inr(result["actual"]))
        lines.append("Achieved: %s%%" % _inr(result["pct_achieved"]))
        lines.append("Gap: Rs %s (%s)" % (_inr(result["gap"]), result["status"]))
        lines.append("")
        for r in result["rows"]:
            lines.append("%s: target Rs %s, actual Rs %s, %s%%, gap Rs %s (%s)"
                         % (r["product"], _inr(r["target"]), _inr(r["actual"]),
                            _inr(r["pct_achieved"]), _inr(r["gap"]), r["status"]))
    lines.append("")
    for f in result["footnotes"]:
        lines.append("- " + f)
    return "\n".join(lines) + "\n"
