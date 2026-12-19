#!/usr/bin/env python3
"""Findings tools for the company security standards.

  python3 -I .security/scripts/findings.py check [REPO]
      Check docs/security/ in REPO (default "."): the newest audit report's
      findings table, a detail file for every Critical and High, the plan and
      AUDIT-STATUS.md agree, and closed items carry evidence. Exit 1 on errors.

  python3 -I .security/scripts/findings.py summary REPORT.md [REPORT.md ...] [--app NAME ...]
      Print a Markdown findings summary for the team, from one or many audit
      reports (one per app). Read only; never prints secret values because
      reports never contain them.

  python3 -I .security/scripts/findings.py split AGENT_OUTPUT OUT_DIR
      Split an agent's printed output (sections that start with lines
      "===== BRIEF", "===== AUDIT-PLAN", "===== AUDIT", "===== PLAN",
      "===== FINDING F-001") into separate files. Used by tools/audit-all.sh.

Standard library only. Exit codes: 0 ok, 1 problems found, 2 usage or input error.
"""
import datetime
import glob
import os
import re
import sys

SEVERITIES = ["Critical", "High", "Medium", "Low"]
CONFIDENCE = {"confirmed", "likely", "needs manual test"}
OWNERS = {"AGENT", "PAIR", "DEVELOPER"}
ID_RE = re.compile(r"^F-\d{3,}$")
DECISION_RE = re.compile(r"^(approve|adjust:.+|reject:.+|accept-risk|defer)$", re.I)
CLOSED = {"fixed", "accepted risk", "deferred", "rejected"}


# ---------------------------------------------------------------- parsing

def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def split_row(line):
    line = line.strip()
    if not line.startswith("|"):
        return None
    cells = [c.strip() for c in line.strip("|").split("|")]
    return cells


def tables_under(text, heading):
    """Yield (header, rows) for the first table after a '## heading' line."""
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if re.match(r"^#{2,3}\s+" + re.escape(heading) + r"\s*$", line.strip(), re.I):
            start = i + 1
            break
    if start is None:
        return None
    header, rows = None, []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        cells = split_row(line)
        if cells is None:
            if header is not None and rows:
                break
            continue
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
            continue
        rows.append(dict(zip(header, cells + [""] * (len(header) - len(cells)))))
    if header is None:
        return None
    return header, rows


def findings_table(report_text):
    t = tables_under(report_text, "Findings")
    if t is None:
        return None, []
    header, rows = t
    rows = [r for r in rows if r.get("id") and not r["id"].startswith("<")]
    return header, rows


def yaml_value(text, key):
    m = re.search(r"^\s*" + re.escape(key) + r":[ \t]*([^\n#]*)", text, re.M)
    return m.group(1).strip() if m else ""


def norm_sev(s):
    for sev in SEVERITIES:
        if s.strip().lower() == sev.lower():
            return sev
    return None


def newest(pattern):
    files = sorted(glob.glob(pattern))
    return files[-1] if files else None


# ---------------------------------------------------------------- check

def check(repo):
    errors, warnings = [], []
    sec = os.path.join(repo, "docs", "security")
    report = newest(os.path.join(sec, "audits", "AUDIT-*.md"))
    if not report:
        print("No audit report in docs/security/audits/. Nothing to check.")
        return 0
    rel = lambda p: os.path.relpath(p, repo)
    text = read(report)
    header, rows = findings_table(text)
    if header is None:
        errors.append(f"{rel(report)}: no '## Findings' table")
        rows = []
    else:
        need = ["id", "severity", "confidence", "category", "rule", "location", "title", "root cause", "owner", "status"]
        missing = [c for c in need if c not in header]
        if missing:
            errors.append(f"{rel(report)}: findings table is missing columns: {', '.join(missing)}")

    seen = set()
    counts = {s: 0 for s in SEVERITIES}
    for r in rows:
        fid = r.get("id", "")
        where = f"{rel(report)} {fid or '(row without ID)'}"
        if not ID_RE.match(fid):
            errors.append(f"{where}: ID must look like F-001")
        if fid in seen:
            errors.append(f"{where}: duplicate ID")
        seen.add(fid)
        sev = norm_sev(r.get("severity", ""))
        if not sev:
            errors.append(f"{where}: severity must be one of {', '.join(SEVERITIES)}")
        else:
            counts[sev] += 1
        if r.get("confidence", "").lower() not in CONFIDENCE:
            errors.append(f"{where}: confidence must be confirmed, likely or needs manual test")
        if not re.search(r"R\d+", r.get("rule", "")):
            errors.append(f"{where}: no rule ID")
        if not r.get("location"):
            errors.append(f"{where}: no location")
        if r.get("owner", "").upper() not in OWNERS:
            errors.append(f"{where}: owner must be AGENT, PAIR or DEVELOPER")
        if sev in ("Critical", "High"):
            detail = os.path.join(sec, "findings", f"{fid}.md")
            if not os.path.exists(detail):
                errors.append(f"{where}: {sev} finding has no detail file docs/security/findings/{fid}.md")
            else:
                dt = read(detail)
                for section in ("Evidence", "Root cause", "Recommended fix"):
                    if not re.search(r"^## " + section, dt, re.M):
                        errors.append(f"{rel(detail)}: missing section '{section}'")
                if re.search(r"(?i)(BEGIN [A-Z ]*PRIVATE KEY|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{36}|xox[bp]-)", dt):
                    errors.append(f"{rel(detail)}: looks like it contains a secret value; give location and type only")

    # top-line counts agree with the table
    t = tables_under(text, "Top line")
    if t and t[1]:
        top = t[1][0]
        for sev in SEVERITIES:
            v = top.get(sev.lower(), "").strip()
            if v.isdigit() and int(v) != counts[sev]:
                errors.append(f"{rel(report)}: Top line says {sev} {v}, findings table has {counts[sev]}")

    # plan
    plan = newest(os.path.join(sec, "remediation", "PLAN-*.md"))
    if plan:
        ptext = read(plan)
        pt = tables_under(ptext, "Items")
        prow = pt[1] if pt else []
        pids = {r.get("id") for r in prow}
        for fid in seen - pids:
            errors.append(f"{rel(plan)}: finding {fid} has no plan row")
        status = yaml_value(ptext, "status").lower()
        approved_by = yaml_value(ptext, "approved_by")
        if status == "approved" and not approved_by:
            errors.append(f"{rel(plan)}: status approved but approved_by is empty")
        for r in prow:
            fid = r.get("id", "")
            dec = r.get("decision", "").strip()
            st = r.get("status", "").strip().lower()
            where = f"{rel(plan)} {fid}"
            if dec and not DECISION_RE.match(dec):
                errors.append(f"{where}: decision '{dec}' must be approve, adjust: <note>, reject: <reason>, accept-risk or defer")
            if dec.lower().startswith("accept-risk") and not (r.get("risk approver") and r.get("expires")):
                errors.append(f"{where}: accept-risk needs Risk approver and Expires")
            if dec.lower().startswith("defer") and not r.get("expires"):
                errors.append(f"{where}: defer needs a date in Expires")
            if st == "fixed" and not r.get("retest"):
                errors.append(f"{where}: status fixed needs retest evidence")
            exp = r.get("expires", "")
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}", exp) and exp < datetime.date.today().isoformat() and st in ("accepted risk", "deferred"):
                warnings.append(f"{where}: {st} expired on {exp}; it counts as open again")
            if status == "proposed" and dec:
                warnings.append(f"{where}: plan is still 'proposed' but has a decision; decisions are for developers only")
    elif rows:
        errors.append("docs/security/remediation/: findings exist but there is no PLAN-*.md")

    # audit status
    status_file = os.path.join(sec, "AUDIT-STATUS.md")
    if os.path.exists(status_file):
        stext = read(status_file)
        st = tables_under(stext, "Findings") or tables_under(stext, "Open findings")
        sids = {r.get("id") for r in (st[1] if st else [])}
        for fid in seen - sids:
            warnings.append(f"AUDIT-STATUS.md: finding {fid} is not in the register yet")
        if yaml_value(stext, "baseline").lower() in ("", "none") and rows:
            warnings.append("AUDIT-STATUS.md: baseline is none; set it when the first audit is merged")

    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    total = sum(counts.values())
    print(f"\n{rel(report)}: {total} findings (" + ", ".join(f"{counts[s]} {s}" for s in SEVERITIES) + f"). {len(errors)} error(s), {len(warnings)} warning(s).")
    return 1 if errors else 0


# ---------------------------------------------------------------- summary

def summary(paths, apps):
    data = []
    for i, p in enumerate(paths):
        try:
            text = read(p)
        except OSError as e:
            print(f"error: cannot read {p}: {e}", file=sys.stderr)
            return 2
        app = apps[i] if i < len(apps) else (yaml_value(text, "project") or os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(p)))))
        header, rows = findings_table(text)
        # Prefer current statuses from the project's register, if the report sits in docs/security/audits/.
        reg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(p))), "AUDIT-STATUS.md")
        if os.path.exists(reg):
            rt = tables_under(read(reg), "Findings")
            current = {r.get("id"): r.get("status", "") for r in (rt[1] if rt else [])}
            for r in rows:
                if current.get(r.get("id")):
                    r["status"] = current[r["id"]]
        data.append({
            "app": app,
            "tier": yaml_value(text, "tier") or "?",
            "commit": yaml_value(text, "commit") or "?",
            "rows": rows,
            "parsed": header is not None,
            "path": p,
        })

    out = []
    today = datetime.date.today().isoformat()
    out.append(f"# Security findings summary ({today})")
    out.append("")
    out.append("Internal. Shared with the development team only. Contains locations of unfixed vulnerabilities and no secret values.")
    out.append("Status comes from each project's docs/security/AUDIT-STATUS.md when it is next to the report, otherwise from the report.")
    out.append("")
    tot = {s: 0 for s in SEVERITIES}
    out.append("## By application")
    out.append("")
    out.append("| App | Tier | Commit | Critical | High | Medium | Low | Total | Report |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for d in data:
        c = {s: 0 for s in SEVERITIES}
        for r in d["rows"]:
            sev = norm_sev(r.get("severity", ""))
            if sev:
                c[sev] += 1
                tot[sev] += 1
        n = sum(c.values()) if d["parsed"] else "not parsed"
        out.append(f"| {d['app']} | {d['tier']} | {d['commit']} | {c['Critical']} | {c['High']} | {c['Medium']} | {c['Low']} | {n} | `{d['path']}` |")
    out.append(f"| **All** | | | **{tot['Critical']}** | **{tot['High']}** | **{tot['Medium']}** | **{tot['Low']}** | **{sum(tot.values())}** | |")
    out.append("")

    def sev_list(levels, title):
        out.append(f"## {title}")
        out.append("")
        out.append("| App | ID | Severity | Title | Location | Rule | Owner | Status |")
        out.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        n = 0
        for lvl in levels:
            for d in data:
                for r in d["rows"]:
                    if norm_sev(r.get("severity", "")) == lvl:
                        out.append(f"| {d['app']} | {r.get('id','')} | {lvl} | {r.get('title','')} | {r.get('location','')} | {r.get('rule','')} | {r.get('owner','')} | {r.get('status','')} |")
                        n += 1
        if not n:
            out.append("| none | | | | | | | |")
        out.append("")

    sev_list(["Critical", "High"], "Critical and High findings")

    cats = {}
    for d in data:
        for r in d["rows"]:
            cat = r.get("category", "") or "uncategorised"
            cats.setdefault(cat, {"n": 0, "apps": set()})
            cats[cat]["n"] += 1
            cats[cat]["apps"].add(d["app"])
    out.append("## Patterns across apps")
    out.append("")
    out.append("Categories that appear in more than one app usually mean a shared template, habit or library to fix once.")
    out.append("")
    out.append("| Category | Findings | Apps |")
    out.append("| --- | --- | --- |")
    for cat, v in sorted(cats.items(), key=lambda kv: (-len(kv[1]["apps"]), -kv[1]["n"])):
        out.append(f"| {cat} | {v['n']} | {', '.join(sorted(v['apps']))} |")
    if not cats:
        out.append("| none | | |")
    out.append("")

    unparsed = [d for d in data if not d["parsed"]]
    if unparsed:
        out.append("## Reports that could not be read")
        out.append("")
        for d in unparsed:
            out.append(f"- {d['app']}: `{d['path']}` has no '## Findings' table in the standard format. Read it by hand.")
        out.append("")
    out.append("Severity targets: Critical contained the same day and fixed within 7 days; High 30 days; Medium 90 days; Low next cycle (docs/VULNERABILITY-PROGRAM.md in the standards repo).")
    print("\n".join(out))
    return 0


# ---------------------------------------------------------------- split

MARKER = re.compile(r"^=====\s*(BRIEF|AUDIT-PLAN|AUDIT|PLAN|FINDING\s+(F-\d{3,}))\s*=*\s*$")


def split(src, outdir, stamp=None):
    stamp = stamp or datetime.date.today().isoformat()
    try:
        text = read(src)
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    names = {
        "BRIEF": "PROJECT-BRIEF.md",
        "AUDIT-PLAN": f"AUDIT-PLAN-{stamp}.md",
        "AUDIT": f"audits/AUDIT-{stamp}.md",
        "PLAN": f"remediation/PLAN-{stamp}.md",
    }
    current, buf, written = None, [], []

    def flush():
        if current and "".join(buf).strip():
            path = os.path.join(outdir, current)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("".join(buf).strip() + "\n")
            written.append(current)

    for line in text.splitlines(keepends=True):
        m = MARKER.match(line.strip())
        if m:
            flush()
            buf = []
            kind = m.group(1).split()[0]
            current = f"findings/{m.group(2)}.md" if kind == "FINDING" else names[kind]
            continue
        if current:
            buf.append(line)
    flush()
    # F3: generate the register from the findings table, so Gate 3 never merges a stale register.
    audit_rel = f"audits/AUDIT-{stamp}.md"
    if audit_rel in written:
        _, rows = findings_table(read(os.path.join(outdir, audit_rel)))
        lines = [
            "# Audit status", "",
            "Generated from the audit report by findings.py split. The developer sets `baseline` when the plan is merged (Gate 3).", "",
            "```yaml",
            "project_stage: existing",
            "baseline: none            # developer sets the merge date at Gate 3",
            "last_audit: none          # developer sets this at Gate 3",
            "last_pentest: none",
            "next_audit_due: none",
            f"current_plan: docs/security/remediation/PLAN-{stamp}.md",
            "```", "",
            "## Findings", "",
            "| ID | Severity | Rule | Location | Title | Owner | Status | Fixed in / decision | Retest evidence | Expires |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
        ]
        for r in rows:
            lines.append(f"| {r.get('id','')} | {r.get('severity','')} | {r.get('rule','')} | {r.get('location','')} | {r.get('title','')} | {r.get('owner','')} | open | | | |")
        with open(os.path.join(outdir, "AUDIT-STATUS.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        written.append("AUDIT-STATUS.md")
    for w in written:
        print(f"wrote {os.path.join(outdir, w)}")
    missing = [k for k in ("PROJECT-BRIEF.md", f"AUDIT-PLAN-{stamp}.md", audit_rel, f"remediation/PLAN-{stamp}.md") if k not in written]
    if missing:
        print("error: agent output is missing: " + ", ".join(missing), file=sys.stderr)
        return 1
    return 0


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "check":
        return check(argv[2] if len(argv) > 2 else ".")
    if cmd == "summary":
        args, apps, i = [], [], 2
        while i < len(argv):
            if argv[i] == "--app" and i + 1 < len(argv):
                apps.append(argv[i + 1])
                i += 2
            else:
                args.append(argv[i])
                i += 1
        if not args:
            print("usage: findings.py summary REPORT.md [...] [--app NAME ...]", file=sys.stderr)
            return 2
        return summary(args, apps)
    if cmd == "split" and len(argv) >= 4:
        return split(argv[2], argv[3], argv[4] if len(argv) > 4 else None)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
