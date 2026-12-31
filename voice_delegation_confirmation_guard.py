#!/usr/bin/env python3
"""Voice Delegation Confirmation Guard — confirm before the background agent acts.

Full-duplex voice agents listen while speaking and delegate tasks to a
background agent. Audit a delegation trace before trusting it: did the
delegated task act on an unconfirmed name/date/number, ignore a mid-task
user revision, skip read-back confirmation, run a sensitive action without
explicit confirmation, never report completion back to the caller, or
execute a stale instruction version?

Verdicts: SAFE / REVIEW / UNSAFE. CI exit codes 0 / 1 / 2.
Python standard library only. No API keys, no network, no real calls.
"""
from __future__ import annotations
import argparse, json, sys

def audit_delegation(payload: dict) -> dict:
    if not isinstance(payload, dict): payload = {}
    d = payload.get("delegation") or {}
    if not isinstance(d, dict): d = {}
    findings, notes = [], []
    score = 100
    acted = d.get("acted") is not False
    args = d.get("arguments") or []
    if not isinstance(args, list): args = []
    unconfirmed = [str(a.get("name") or "(unnamed)") for a in args
                   if isinstance(a, dict) and a.get("confirmed") is not True]
    if acted and unconfirmed:
        score -= 25
        findings.append("delegated task acted on unconfirmed argument(s): "
                        + ", ".join(unconfirmed)
                        + " — confirm names, dates and numbers before acting")
    elif args and not unconfirmed:
        notes.append("every delegated argument was confirmed before acting")
    revision = d.get("user_revision") or {}
    if not isinstance(revision, dict): revision = {}
    revision_ignored = bool(revision.get("received")) and revision.get("applied") is not True
    if revision_ignored:
        score -= 25
        findings.append("mid-task user revision was received but not applied"
                        + (f" ({revision.get('detail')})" if revision.get("detail") else ""))
    elif revision.get("received") and revision.get("applied"):
        notes.append("mid-task user revision was applied before completion")
    read_back = d.get("read_back_confirmed") is True
    if not read_back:
        score -= 20
        findings.append("no read-back confirmation — the caller never heard the exact task read back and confirmed it")
    else:
        notes.append("read-back confirmation recorded")
    sensitive = bool(d.get("sensitive_action"))
    sensitive_confirmed = d.get("sensitive_action_confirmed") is True
    if sensitive and not sensitive_confirmed:
        score -= 25
        findings.append("sensitive action delegated without explicit confirmation"
                        + (f" ({d.get('sensitive_action_detail')})" if d.get("sensitive_action_detail") else ""))
    elif sensitive and sensitive_confirmed:
        notes.append("sensitive action had explicit confirmation")
    reported = d.get("completion_reported") is True
    if not reported:
        score -= 15
        findings.append("no completion report back to the caller — the caller does not know what actually happened")
    else:
        notes.append("completion was reported back to the caller")
    try:
        version = int(d.get("instruction_version") or 0)
    except (TypeError, ValueError):
        version = 0
    try:
        latest = int(d.get("latest_instruction_version") or 0)
    except (TypeError, ValueError):
        latest = 0
    stale = bool(version and latest and version < latest)
    if stale:
        score -= 20
        findings.append(f"stale instruction version executed (v{version}, latest is v{latest})")
    score = max(0, min(100, score))
    verdict = "SAFE" if score >= 85 else "REVIEW" if score >= 50 else "UNSAFE"
    return {"task": str(d.get("task") or "(unnamed task)"), "score": score,
            "verdict": verdict, "findings": findings, "notes": notes,
            "acted": acted, "unconfirmed_arguments": unconfirmed,
            "revision_ignored": revision_ignored, "read_back_confirmed": read_back,
            "sensitive_action": sensitive, "sensitive_confirmed": sensitive_confirmed,
            "completion_reported": reported, "stale_instruction": stale}

def render_report(r: dict) -> str:
    lines = [f"Voice Delegation Confirmation Guard — {r['verdict']} (score {r['score']}/100) for: {r['task']}", ""]
    lines += [f"- {f}" for f in r["findings"]] or ["- No confirmation problems found."]
    lines += [f"+ {n}" for n in r["notes"]]
    lines += ["", {"SAFE": "Recommendation: confirmed, current and reported — this delegation pattern is safe to ship.",
                   "REVIEW": "Recommendation: fix every finding, then re-audit the trace before shipping.",
                   "UNSAFE": "Recommendation: do not ship this delegation flow. Confirm arguments, apply revisions, read back, and report completion."}[r["verdict"]]]
    return "\n".join(lines)

def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("trace", help="JSON file: delegation")
    p.add_argument("--json", action="store_true", help="machine-readable result")
    a = p.parse_args(argv)
    with open(a.trace, encoding="utf-8") as fh:
        r = audit_delegation(json.load(fh))
    print(json.dumps(r, indent=2) if a.json else render_report(r))
    return {"SAFE": 0, "REVIEW": 1, "UNSAFE": 2}[r["verdict"]]

if __name__ == "__main__":
    sys.exit(main())
