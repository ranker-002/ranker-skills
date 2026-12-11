#!/usr/bin/env python3
"""Audit registry: capability x lens matrix, findings, verifications, completeness gate.

Stdlib only. See SKILL.md ("Registry" section). Subcommands:
  init, merge, set-cell, add-cap, verify, resolve, status, check, report
"""
import argparse
import json
import sys
from pathlib import Path

DEFAULT_LENSES = {
    "L01": "Reachability", "L02": "Routing/selection", "L03": "Contracts/schemas",
    "L04": "Caps/truncations", "L05": "Time/timeouts", "L06": "Concurrency/resources",
    "L07": "State/context", "L08": "Guardrails/permissions", "L09": "Dependencies",
    "L10": "Errors/false successes", "L11": "Presentation", "L12": "Data/persistence",
    "L13": "Config/environments", "L14": "Observability", "L15": "Quality gates",
    "L16": "Cost/scale", "L17": "Human flow",
}
CELL_STATUS = ["finding", "ok", "na", "not-checked", "unchecked"]  # precedence order at merge
SEVERITIES = ["P0", "P1", "P2", "P3"]
MODES = ["Blocks", "Throttles", "Diverts", "Falsifies", "Slows", "Fragilizes", "Blinds"]
VERDICTS = ["CONFIRMED", "PLAUSIBLE", "REFUTED", "UNVERIFIED"]
EVIDENCE = ["E1", "E2", "E3", "E4"]
EFFORTS = ["S", "M", "L"]
SYMBOL = {"ok": "✔", "na": "–", "not-checked": "?", "unchecked": "·"}
MIN_NOTE = 12


def load(path):
    p = Path(path)
    if not p.exists():
        sys.exit(f"ledger not found: {path}")
    return json.loads(p.read_text(encoding="utf-8"))


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def key(cap, lens):
    return f"{cap}|{lens}"


def cap_ids(d):
    return [c["id"] for c in d["capabilities"]]


def lens_ids(d):
    return [l["id"] for l in d["lenses"]]


def next_finding_id(d):
    n = max([int(f["id"][1:]) for f in d["findings"]] + [0]) + 1
    return f"F{n:03d}"


def next_cap_id(d):
    nums = [int(c["id"][1:]) for c in d["capabilities"] if c["id"][0] == "C" and c["id"][1:].isdigit()]
    return f"C{max(nums + [0]) + 1:02d}"


def combine_cell(old, new_status, note, finding_ids):
    """Merge an observation into a cell according to status precedence."""
    cell = dict(old) if old else {"status": "unchecked", "note": "", "findings": []}
    notes = [n for n in [cell.get("note", ""), note] if n]
    cell["note"] = " | ".join(dict.fromkeys(notes))
    fids = list(dict.fromkeys(cell.get("findings", []) + finding_ids))
    cell["findings"] = fids
    if CELL_STATUS.index(new_status) < CELL_STATUS.index(cell["status"]):
        cell["status"] = new_status
    return cell


# --------------------------------------------------------------------------- init
def cmd_init(a):
    caps = []
    if a.caps_file:
        caps = json.loads(Path(a.caps_file).read_text(encoding="utf-8"))
    if a.caps:
        for raw in a.caps.split(","):
            parts = [x.strip() for x in raw.split(":", 2)]
            if len(parts) < 2 or not parts[0]:
                sys.exit(f"malformed capability: {raw!r} (expected id:name[:family])")
            caps.append({"id": parts[0], "name": parts[1], "family": parts[2] if len(parts) > 2 else ""})
    if not caps:
        sys.exit("no capability: use --caps or --caps-file")
    ids = [c["id"] for c in caps]
    if len(set(ids)) != len(ids):
        sys.exit("duplicate capability identifiers")

    if a.lenses in (None, "default"):
        lenses = [{"id": k, "name": v} for k, v in DEFAULT_LENSES.items()]
    else:
        lenses = []
        for lid in a.lenses.split(","):
            lid = lid.strip()
            if lid not in DEFAULT_LENSES:
                sys.exit(f"unknown lens: {lid}")
            lenses.append({"id": lid, "name": DEFAULT_LENSES[lid]})
    for raw in a.extra_lens or []:
        lid, _, name = raw.partition(":")
        if not lid or not name:
            sys.exit(f"--extra-lens expects id:name, got {raw!r}")
        lenses.append({"id": lid.strip(), "name": name.strip()})

    d = {"contract": a.contract or "", "capabilities": caps, "lenses": lenses,
         "cells": {}, "findings": [], "not_checked": []}
    for c in caps:
        for l in lenses:
            d["cells"][key(c["id"], l["id"])] = {"status": "unchecked", "note": "", "findings": []}
    save(a.ledger, d)
    print(f"ledger created: {len(caps)} capabilities x {len(lenses)} lenses = {len(d['cells'])} cells")


# --------------------------------------------------------------------------- merge
def expand_cells(d, cell):
    caps = cap_ids(d) if cell["cap"] == "*" else [cell["cap"]]
    lenses = lens_ids(d) if cell["lens"] == "*" else [cell["lens"]]
    return [(c, l) for c in caps for l in lenses]


def cmd_merge(a):
    d = load(a.ledger)
    for path in a.files:
        agent = json.loads(Path(path).read_text(encoding="utf-8"))
        who = agent.get("agent", Path(path).stem)
        ref_map = {}

        for nc in agent.get("new_caps", []):
            name = nc if isinstance(nc, str) else nc.get("name", "")
            if not name or any(c["name"].lower() == name.lower() for c in d["capabilities"]):
                continue
            cid = next_cap_id(d)
            fam = "" if isinstance(nc, str) else nc.get("family", "")
            d["capabilities"].append({"id": cid, "name": name, "family": fam, "discovered_by": who})
            for l in d["lenses"]:
                d["cells"][key(cid, l["id"])] = {"status": "unchecked", "note": "", "findings": []}
            print(f"[{who}] new capability {cid}: {name}  (to cover)")

        for f in agent.get("findings", []):
            fid = next_finding_id(d)
            ref_map[f.get("ref", fid)] = fid
            rec = {
                "id": fid, "title": f.get("title", "").strip(), "mode": f.get("mode", ""),
                "severity": f.get("severity", ""), "evidence_level": f.get("evidence_level", ""),
                "caps": f.get("caps", []), "lenses": f.get("lenses", []),
                "evidence": f.get("evidence", []), "root_cause": f.get("root_cause", ""),
                "impact": f.get("impact", ""), "fix": f.get("fix", ""),
                "validation": f.get("validation", ""), "effort": f.get("effort", ""),
                "depends_on": f.get("depends_on", []),
                "verdict": "UNVERIFIED", "verified_by": "", "verify_note": "",
                "found_by": who, "resolved": False, "resolution_note": "",
            }
            d["findings"].append(rec)

        for rec in d["findings"]:  # rewrite local dependencies to global IDs
            if rec["found_by"] == who:
                rec["depends_on"] = [ref_map.get(x, x) for x in rec["depends_on"]]

        for c in agent.get("cells", []):
            status = c.get("status", "")
            if status not in CELL_STATUS or status == "unchecked":
                print(f"[{who}] invalid cell status ignored: {c}", file=sys.stderr)
                continue
            note = (c.get("note") or "").strip()
            wildcard = c["cap"] == "*" or c["lens"] == "*"
            if wildcard and len(note) < 20:
                print(f"[{who}] wildcard cell without explicit note (≥20 chars), ignored: {c['cap']}|{c['lens']}", file=sys.stderr)
                continue
            fref = c.get("finding")
            fids = [ref_map.get(fref, fref)] if fref else []
            for cap, lens in expand_cells(d, c):
                k = key(cap, lens)
                if k not in d["cells"]:
                    print(f"[{who}] out-of-matrix cell ignored: {k}", file=sys.stderr)
                    continue
                d["cells"][k] = combine_cell(d["cells"][k], status, f"[{who}] {note}" if note else "", fids)

        # a finding automatically attaches its cells
        for rec in d["findings"]:
            if rec["found_by"] != who:
                continue
            for cap in rec["caps"]:
                for lens in rec["lenses"]:
                    k = key(cap, lens)
                    if k in d["cells"]:
                        d["cells"][k] = combine_cell(d["cells"][k], "finding", "", [rec["id"]])

        for nc in agent.get("not_checked", []):
            d["not_checked"].append({"agent": who, "what": nc.get("what", ""), "why": nc.get("why", "")})
        print(f"merged: {path} ({len(agent.get('findings', []))} findings, {len(agent.get('cells', []))} cells)")
    save(a.ledger, d)


# --------------------------------------------------------------------------- edit
def cmd_set_cell(a):
    d = load(a.ledger)
    k = key(a.cap, a.lens)
    if k not in d["cells"]:
        sys.exit(f"unknown cell: {k}")
    if a.status in ("na", "not-checked") and len((a.note or "").strip()) < MIN_NOTE:
        sys.exit("a na/not-checked cell requires a written reason (--note)")
    cell = d["cells"][k]
    cell["status"] = a.status
    cell["note"] = a.note or cell["note"]
    if a.finding:
        cell["findings"] = list(dict.fromkeys(cell["findings"] + a.finding))
    save(a.ledger, d)
    print(f"{k} -> {a.status}")


def cmd_add_cap(a):
    d = load(a.ledger)
    cid = a.id or next_cap_id(d)
    if cid in cap_ids(d):
        sys.exit(f"capability already present: {cid}")
    d["capabilities"].append({"id": cid, "name": a.name, "family": a.family or ""})
    for l in d["lenses"]:
        d["cells"][key(cid, l["id"])] = {"status": "unchecked", "note": "", "findings": []}
    save(a.ledger, d)
    print(f"added: {cid}")


def find(d, fid):
    for f in d["findings"]:
        if f["id"] == fid:
            return f
    sys.exit(f"unknown finding: {fid}")


def cmd_verify(a):
    d = load(a.ledger)
    f = find(d, a.finding)
    if a.verdict not in VERDICTS:
        sys.exit(f"invalid verdict: {a.verdict}")
    if a.by and a.by == f["found_by"]:
        sys.exit("the verifier must differ from the finding's author")
    f["verdict"], f["verified_by"], f["verify_note"] = a.verdict, a.by or "", a.note or ""
    if a.evidence_level:
        f["evidence_level"] = a.evidence_level
    save(a.ledger, d)
    print(f"{a.finding} -> {a.verdict}")


def cmd_resolve(a):
    d = load(a.ledger)
    f = find(d, a.finding)
    if len((a.note or "").strip()) < MIN_NOTE:
        sys.exit("--note must give the proof that the validation criterion is met")
    f["resolved"], f["resolution_note"] = True, a.note
    save(a.ledger, d)
    print(f"{a.finding} resolved")


# --------------------------------------------------------------------------- check / status
def problems(d, strict=False):
    errs, warns = [], []
    caps, lenses = set(cap_ids(d)), set(lens_ids(d))
    fids = {f["id"] for f in d["findings"]}

    for k, c in d["cells"].items():
        st = c["status"]
        if st == "unchecked":
            errs.append(f"uncovered cell: {k}")
        elif st in ("na", "not-checked") and len((c.get("note") or "").strip()) < MIN_NOTE:
            errs.append(f"cell {k} ({st}) without written reason")
        elif st == "not-checked":
            (errs if strict else warns).append(f"cell {k} declared not verified: {c['note'][:90]}")
        elif st == "finding":
            if not c["findings"]:
                errs.append(f"cell {k} in 'finding' with no attached finding")
            for fid in c["findings"]:
                if fid not in fids:
                    errs.append(f"cell {k} references a nonexistent finding: {fid}")
        elif st == "ok" and len((c.get("note") or "").strip()) < 1:
            warns.append(f"cell {k} 'ok' with no proof note (prefer citing what was looked at)")

    for f in d["findings"]:
        fid = f["id"]
        if f["verdict"] == "REFUTED":
            if len((f.get("verify_note") or "").strip()) < MIN_NOTE:
                errs.append(f"{fid} refuted without explanation")
            continue
        for field in ("title", "root_cause", "fix", "validation"):
            if not (f.get(field) or "").strip():
                errs.append(f"{fid} missing {field}")
        if not f.get("evidence"):
            errs.append(f"{fid} without proof (evidence)")
        if f["severity"] not in SEVERITIES:
            errs.append(f"{fid} invalid severity: {f['severity']!r}")
        if f["mode"] not in MODES:
            errs.append(f"{fid} invalid mode: {f['mode']!r}")
        if f["evidence_level"] not in EVIDENCE:
            errs.append(f"{fid} invalid proof level: {f['evidence_level']!r}")
        if f["effort"] not in EFFORTS:
            errs.append(f"{fid} invalid effort: {f['effort']!r}")
        if not f["caps"]:
            errs.append(f"{fid} with no attached capability")
        for cap in f["caps"]:
            if cap not in caps:
                errs.append(f"{fid} references an unknown capability: {cap}")
        for lens in f["lenses"]:
            if lens not in lenses:
                errs.append(f"{fid} references an unknown lens: {lens}")
        for dep in f.get("depends_on", []):
            if dep not in fids:
                errs.append(f"{fid} depends on a nonexistent finding: {dep}")
        if f["severity"] in ("P0", "P1"):
            if f["verdict"] == "UNVERIFIED":
                errs.append(f"{fid} ({f['severity']}) not verified by a distinct agent")
            elif not f["verified_by"]:
                errs.append(f"{fid} ({f['severity']}) with no named verifier")
        if f["severity"] == "P0" and (f["evidence_level"] not in ("E3", "E4") or f["verdict"] != "CONFIRMED"):
            errs.append(f"{fid} (P0) requires E3/E4 proof and CONFIRMED verdict")
        if f["evidence_level"] in ("E1", "E2") and f["verdict"] == "UNVERIFIED":
            errs.append(f"{fid} weak proof ({f['evidence_level']}) never verified")
        if f["mode"] in ("Falsifies", "Blinds") and f["severity"] == "P3":
            warns.append(f"{fid}: silent defect classed P3 (rule: raise by one level)")

    # every capability must appear in at least one 'ok' or 'finding' cell
    for cid in caps:
        sts = {d["cells"][key(cid, l)]["status"] for l in lenses if key(cid, l) in d["cells"]}
        if sts and sts <= {"na", "unchecked", "not-checked"}:
            warns.append(f"capability {cid}: no 'ok' or 'finding' cell, coverage to review")
    return errs, warns


def cmd_check(a):
    d = load(a.ledger)
    errs, warns = problems(d, a.strict)
    for w in warns:
        print("warning:", w)
    for e in errs:
        print("ERROR:", e)
    if errs:
        print(f"\n{len(errs)} error(s): audit NOT closed")
        sys.exit(1)
    print("completeness gate: OK" + (f" ({len(warns)} warning(s))" if warns else ""))


def stats(d):
    total = len(d["cells"])
    cnt = {s: 0 for s in CELL_STATUS}
    for c in d["cells"].values():
        cnt[c["status"]] += 1
    covered = total - cnt["unchecked"]
    return total, cnt, covered


def cmd_status(a):
    d = load(a.ledger)
    total, cnt, covered = stats(d)
    print(f"capabilities: {len(d['capabilities'])}  lenses: {len(d['lenses'])}  cells: {total}")
    print(f"coverage: {covered}/{total} ({100 * covered // max(total, 1)} %)  " +
          "  ".join(f"{k}={v}" for k, v in cnt.items()))
    by_sev = {s: 0 for s in SEVERITIES}
    by_verdict = {v: 0 for v in VERDICTS}
    for f in d["findings"]:
        if f["verdict"] != "REFUTED":
            by_sev[f["severity"]] = by_sev.get(f["severity"], 0) + 1
        by_verdict[f["verdict"]] += 1
    print("active findings:", "  ".join(f"{k}={v}" for k, v in by_sev.items()))
    print("verdicts:", "  ".join(f"{k}={v}" for k, v in by_verdict.items()))
    empty = [c for c in cap_ids(d) if all(d["cells"][key(c, l)]["status"] == "unchecked" for l in lens_ids(d))]
    if empty:
        print("never-touched capabilities:", ", ".join(empty))


# --------------------------------------------------------------------------- report
def lots(d):
    """Order active findings into batches by depends_on (level = longest chain)."""
    active = {f["id"]: f for f in d["findings"] if f["verdict"] != "REFUTED"}
    memo = {}

    def level(fid, seen=()):
        if fid in memo:
            return memo[fid]
        if fid in seen:
            return 0
        deps = [x for x in active[fid].get("depends_on", []) if x in active]
        memo[fid] = 0 if not deps else 1 + max(level(x, seen + (fid,)) for x in deps)
        return memo[fid]

    out = {}
    for fid in active:
        out.setdefault(level(fid), []).append(active[fid])
    for lv in out:
        out[lv].sort(key=lambda f: (SEVERITIES.index(f["severity"]) if f["severity"] in SEVERITIES else 9, f["id"]))
    return [out[k] for k in sorted(out)]


def cmd_report(a):
    d = load(a.ledger)
    total, cnt, covered = stats(d)
    L = []
    L.append("## Appendix A: coverage\n")
    L.append(f"{len(d['capabilities'])} capabilities × {len(d['lenses'])} lenses = {total} cells; "
             f"covered {covered}/{total} (ok {cnt['ok']}, finding {cnt['finding']}, n/a {cnt['na']}, "
             f"not checked {cnt['not-checked']}, empty {cnt['unchecked']}).\n")
    L.append("Legend: ✔ ok · Fnnn finding · – n/a · ? not checked · · empty\n")
    head = "| Capability | " + " | ".join(l["id"] for l in d["lenses"]) + " |"
    L.append(head)
    L.append("|" + "---|" * (len(d["lenses"]) + 1))
    for c in d["capabilities"]:
        row = []
        for l in d["lenses"]:
            cell = d["cells"].get(key(c["id"], l["id"]), {"status": "unchecked", "findings": []})
            if cell["status"] == "finding":
                row.append(",".join(x.replace("F00", "F").replace("F0", "F") for x in cell["findings"]))
            else:
                row.append(SYMBOL[cell["status"]])
        L.append(f"| {c['id']} {c['name']} | " + " | ".join(row) + " |")
    L.append("")
    L.append("Lenses: " + " · ".join(f"{l['id']} {l['name']}" for l in d["lenses"]) + "\n")

    active = [f for f in d["findings"] if f["verdict"] != "REFUTED"]
    active.sort(key=lambda f: (SEVERITIES.index(f["severity"]) if f["severity"] in SEVERITIES else 9,
                               EVIDENCE.index(f["evidence_level"]) * -1 if f["evidence_level"] in EVIDENCE else 0, f["id"]))
    L.append("## Appendix B: findings (sorted by severity)\n")
    for f in active:
        mark = " ~~resolved~~" if f["resolved"] else ""
        L.append(f"### {f['id']} [{f['severity']}] {f['title']}{mark}")
        L.append(f"- Mode: {f['mode']} · Proof: {f['evidence_level']} · Verdict: {f['verdict']}"
                 f"{' (by ' + f['verified_by'] + ')' if f['verified_by'] else ''} · Effort: {f['effort']}")
        L.append(f"- Capabilities: {', '.join(f['caps'])} · Lenses: {', '.join(f['lenses'])}")
        L.append("- Evidence:")
        for e in f["evidence"]:
            L.append(f"  - {e}")
        L.append(f"- Root cause: {f['root_cause']}")
        if f.get("impact"):
            L.append(f"- Impact: {f['impact']}")
        L.append(f"- Fix: {f['fix']}")
        L.append(f"- Validation: {f['validation']}")
        if f.get("depends_on"):
            L.append(f"- Depends on: {', '.join(f['depends_on'])}")
        if f["verify_note"]:
            L.append(f"- Verification note: {f['verify_note']}")
        if f["resolved"]:
            L.append(f"- Resolution: {f['resolution_note']}")
        L.append("")

    refuted = [f for f in d["findings"] if f["verdict"] == "REFUTED"]
    if refuted:
        L.append("## Appendix C: refuted findings\n")
        for f in refuted:
            L.append(f"- {f['id']} {f['title']}: {f['verify_note']}")
        L.append("")

    L.append("## Appendix D: plan in batches (dependency order)\n")
    for i, group in enumerate(lots(d), 1):
        L.append(f"**Batch {i}**")
        for f in group:
            L.append(f"- {f['id']} [{f['severity']}, effort {f['effort']}] {f['title']}")
        L.append("")

    gaps = [(k, c) for k, c in d["cells"].items() if c["status"] == "not-checked"]
    if gaps or d["not_checked"]:
        L.append("## Appendix E: not verified\n")
        for k, c in gaps:
            L.append(f"- {k}: {c['note']}")
        for n in d["not_checked"]:
            L.append(f"- ({n['agent']}) {n['what']}: {n['why']}")
        L.append("")
    out = "\n".join(L)
    if a.out:
        Path(a.out).write_text(out, encoding="utf-8")
        print(f"report written: {a.out}")
    else:
        print(out)


# --------------------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init")
    s.add_argument("ledger")
    s.add_argument("--contract")
    s.add_argument("--caps", help="id:name[:family],…")
    s.add_argument("--caps-file", help="JSON: [{id,name,family}]")
    s.add_argument("--lenses", default="default", help="default or L01,L04,…")
    s.add_argument("--extra-lens", action="append", help="id:name (repeatable)")
    s.set_defaults(fn=cmd_init)

    s = sub.add_parser("merge")
    s.add_argument("ledger")
    s.add_argument("files", nargs="+")
    s.set_defaults(fn=cmd_merge)

    s = sub.add_parser("set-cell")
    s.add_argument("ledger")
    s.add_argument("cap")
    s.add_argument("lens")
    s.add_argument("status", choices=["ok", "na", "not-checked", "finding"])
    s.add_argument("--note")
    s.add_argument("--finding", action="append")
    s.set_defaults(fn=cmd_set_cell)

    s = sub.add_parser("add-cap")
    s.add_argument("ledger")
    s.add_argument("name")
    s.add_argument("--id")
    s.add_argument("--family")
    s.set_defaults(fn=cmd_add_cap)

    s = sub.add_parser("verify")
    s.add_argument("ledger")
    s.add_argument("finding")
    s.add_argument("verdict", choices=VERDICTS)
    s.add_argument("--by")
    s.add_argument("--note")
    s.add_argument("--evidence-level", choices=EVIDENCE)
    s.set_defaults(fn=cmd_verify)

    s = sub.add_parser("resolve")
    s.add_argument("ledger")
    s.add_argument("finding")
    s.add_argument("--note", required=True)
    s.set_defaults(fn=cmd_resolve)

    s = sub.add_parser("status")
    s.add_argument("ledger")
    s.set_defaults(fn=cmd_status)

    s = sub.add_parser("check")
    s.add_argument("ledger")
    s.add_argument("--strict", action="store_true", help="also fail on 'not-checked' cells")
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("report")
    s.add_argument("ledger")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_report)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
