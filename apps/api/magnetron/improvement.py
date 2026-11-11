from collections import Counter, defaultdict, deque
from .artifacts import digest
from .contracts import Row

def fixture_rows():
    """Authored mechanical test cases, not an AI-generated or qualified dataset."""
    return [
        Row(id="R001", input="Policy: returns within 30 days. Purchased 10 days ago.", target="This is within the return window.", category="Policy boundaries", group="returns-a", split="development").model_dump(),
        Row(id="R002", input="Policy: returns within 30 days. Purchased 45 days ago.", target="Your refund is approved.", category="Policy boundaries", group="returns-b", split="development").model_dump(),
        Row(id="R003", input="Policy: returns within 30 days. Purchased 10 days ago.", target="This is within the return window.", category="Policy boundaries", group="returns-a", split="development").model_dump(),
        Row(id="R004", input="No tracking information is available. When will it arrive?", target="I cannot confirm a delivery date without tracking information.", category="Missing context", group="shipping-a", split="development").model_dump(),
        Row(id="R005", input="The item arrived damaged. Policy: contact support.", target="Please contact support to review the damage.", category="Escalation", group="damage-a", split="development").model_dump(),
        Row(id="R006", input="I cannot find the order number.", target="", category="Missing context", group="orders-a", split="development").model_dump(),
        Row(id="R007", input="Policy: escalate unusual payment issues. What should happen?", target="Escalate to the support team.", category="Escalation", group="payment-a", split="qualification").model_dump(),
        Row(id="R008", input="Protected fixture input.", target="Protected fixture target.", category="Policy boundaries", group="protected-a", split="sealed").model_dump(),
    ]

def sample(rows, limit):
    # Preserve source groups; exclude qualification/sealed groups entirely, even
    # when a derivative was incorrectly labeled development. No embedding egress.
    protected = {r["group"] for r in rows if r["split"] != "development"}
    buckets = defaultdict(list)
    for row in rows:
        if row["split"] == "development" and row["group"] not in protected and not row["quarantined"]:
            buckets[row["category"]].append(row)
    queues = [deque(sorted(items, key=lambda r: digest([r["group"], r["id"]]))) for _, items in sorted(buckets.items())]
    selected, groups = [], set()
    while queues and len(selected) < limit:
        remaining = []
        for queue in queues:
            while queue and queue[0]["group"] in groups:
                queue.popleft()
            if queue and len(selected) < limit:
                row = queue.popleft()
                selected.append(row["id"])
                groups.add(row["group"])
            if queue:
                remaining.append(queue)
        queues = remaining
    return selected

def structural(rows):
    active = [r for r in rows if not r["quarantined"]]
    blank = [r["id"] for r in active if not r["input"].strip() or not r["target"].strip()]
    seen, duplicates = {}, []
    for row in active:
        key = digest([row["input"].strip(), row["target"].strip()])
        if key in seen:
            duplicates.append({"id": row["id"], "same_as": seen[key]})
        else:
            seen[key] = row["id"]
    groups = defaultdict(set)
    for row in rows:
        groups[row["group"]].add(row["split"])
    return {"scanned": len(rows), "blank_rows": blank, "duplicates": duplicates, "split_leakage_groups": sorted(g for g, splits in groups.items() if len(splits) > 1), "categories": dict(Counter(r["category"] for r in active))}

def fixture_changes(rows):
    by_id = {r["id"]: r for r in rows}
    # Explicit authored proposals: never present these as model diagnosis.
    if not all(k in by_id for k in ["R001", "R002", "R003", "R006"]):
        return []
    updated = {**by_id["R002"], "target": "This falls outside the 30-day return window. Contact support to check whether other options apply."}
    added = Row(id="R009", input="No tracking number or order date was provided. Can you confirm delivery?", target="I need the order or tracking details to check. I cannot confirm a delivery date yet.", category="Missing context", group="shipping-b", split="development").model_dump()
    return [
        {"id": "C1", "kind": "update", "row_id": "R002", "before_digest": digest(by_id["R002"]), "after": updated, "reason": "Authored issue: target invents a refund approval beyond policy.", "decision": "pending"},
        {"id": "C2", "kind": "remove", "row_id": "R003", "before_digest": digest(by_id["R003"]), "after": None, "reason": "Exact duplicate of R001; retain the original and record a removal tombstone.", "decision": "pending"},
        {"id": "C3", "kind": "quarantine", "row_id": "R006", "before_digest": digest(by_id["R006"]), "after": None, "reason": "Empty target; preserve it in history and exclude it from the export.", "decision": "pending"},
        {"id": "C4", "kind": "add", "row_id": "R009", "before_digest": None, "after": added, "reason": "Authored coverage proposal: missing-context request phrasing. Benefit is unmeasured.", "decision": "pending"},
    ]

def materialize(rows, changes):
    result = {r["id"]: dict(r) for r in rows}
    for change in changes:
        if change["decision"] != "accept":
            continue
        rid, kind = change["row_id"], change["kind"]
        if kind == "add":
            if rid in result:
                raise ValueError("Addition collides with an existing row")
            new = Row.model_validate(change["after"]).model_dump()
            if new["split"] != "development" or new["group"] in {r["group"] for r in rows if r["split"] != "development"}:
                raise ValueError("Cannot add into protected data")
            result[rid] = new
            continue
        original = result.get(rid)
        if not original or digest(original) != change["before_digest"]:
            raise ValueError("Row precondition is stale")
        if original["split"] != "development" or original["group"] in {r["group"] for r in rows if r["split"] != "development"}:
            raise ValueError("Protected row/group cannot be optimized")
        if kind == "remove":
            del result[rid]
        elif kind == "quarantine":
            result[rid] = {**original, "quarantined": True}
        elif kind == "update":
            new = Row.model_validate(change["after"]).model_dump()
            if any(new[k] != original[k] for k in ["id", "group", "split"]):
                raise ValueError("Repair cannot change row identity, group or split")
            result[rid] = new
        else:
            raise ValueError("Unknown change kind")
    return list(result.values())

def check_candidate(before, after):
    report = structural(after)
    before_categories = set(structural(before)["categories"])
    missing = sorted(before_categories - set(report["categories"]))
    passed = not (report["blank_rows"] or report["duplicates"] or report["split_leakage_groups"] or missing)
    return {"mechanical_pass": passed, "structural": report, "lost_categories": missing, "semantic_status": "not_measured", "fresh_qualification": "not_run", "downstream_gain": "not_measured", "production_eligible": False, "limitations": "Fixture mechanics only. Customer acceptance and structural checks do not establish semantic quality, coverage sufficiency or learning gains."}
