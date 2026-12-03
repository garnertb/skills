#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.1"]
# ///
"""Export GitHub secret scanning alerts to an Excel workbook.

Pulls open and resolved alerts for an enterprise, organization, or repository
on GitHub.com, GHE.com, or GitHub Enterprise Server, and writes a workbook with
a Summary sheet, a "Provider & custom patterns" sheet, and a "Generic patterns"
sheet. Secret values are never written: every request sets hide_secret=true and
the ``secret`` field is dropped from every alert before it is stored.

Generic (non-provider) and AI-detected types such as ``password`` are not
returned by the API unless requested explicitly by ``secret_type``, so they are
fetched in a second pass.

The API has no "exclude this secret type" filter. ``--exclude-secret-type``
drops matching alerts client-side, which still downloads them; for a
high-volume pattern use ``--secret-type`` with an include list instead.
``--max-alerts`` aborts any query that would download more than that many
alerts, so a runaway pattern cannot trigger thousands of API calls unnoticed.

Requires the ``gh`` CLI, authenticated for the target host.

Exit codes:
    0  workbook written (or --sample printed)
    2  invalid arguments
    3  a prerequisite is missing (gh, openpyxl, or authentication)
    4  an API request failed (e.g. 403/404 on the alerts endpoint)
    5  a query exceeded --max-alerts and was aborted
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from typing import Any, Callable, Iterable
from urllib.parse import urlencode

GENERIC_TYPES = [
    "password",
    "ec_private_key",
    "generic_private_key",
    "http_basic_authentication_header",
    "http_bearer_authentication_header",
    "mongodb_connection_string",
    "mysql_connection_url",
    "openssh_private_key",
    "pgp_private_key",
    "postgres_connection_string",
    "rsa_private_key",
]

TYPES_PER_REQUEST = 20
SECRET_TYPE_RE = re.compile(r"[a-z0-9][a-z0-9_]*")
PROVIDER_SHEET = "Provider & custom patterns"
GENERIC_SHEET = "Generic patterns"


class ExportError(Exception):
    def __init__(self, message: str, code: int):
        super().__init__(message)
        self.code = code


def split_csv(values: Iterable[str] | None) -> list[str]:
    out: list[str] = []
    for v in values or []:
        out.extend(t.strip() for t in v.split(",") if t.strip())
    return list(dict.fromkeys(out))


def alerts_path(args: argparse.Namespace) -> str:
    if args.enterprise:
        return f"/enterprises/{args.enterprise}/secret-scanning/alerts"
    if args.org:
        return f"/orgs/{args.org}/secret-scanning/alerts"
    return f"/repos/{args.repo}/secret-scanning/alerts"


def query_urls(base: str, state: str, secret_types: list[str] | None) -> list[str]:
    params: dict[str, str] = {"per_page": "100", "hide_secret": "true"}
    if state != "all":
        params["state"] = state
    if not secret_types:
        return [f"{base}?{urlencode(params)}"]
    return [
        f"{base}?{urlencode({**params, 'secret_type': ','.join(secret_types[i : i + TYPES_PER_REQUEST])}, safe=',')}"
        for i in range(0, len(secret_types), TYPES_PER_REQUEST)
    ]


def gh_paginate(hostname: str, url: str, limit: int, fail_over_limit: bool = True) -> list[dict[str, Any]]:
    """Stream alerts from ``gh api --paginate``; stop once ``limit`` is passed."""
    cmd = ["gh", "api", "--hostname", hostname, "--paginate", url, "--jq", ".[] | del(.secret)"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    assert proc.stdout is not None and proc.stderr is not None
    alerts: list[dict[str, Any]] = []
    for line in proc.stdout:
        if not line.strip():
            continue
        if len(alerts) >= limit:
            proc.kill()
            proc.wait()
            if not fail_over_limit:
                return alerts
            raise ExportError(
                f"Query exceeded --max-alerts={limit}: {url}\n"
                "A high-volume secret type is probably present. Run --sample to see "
                "which, then pass an include list via --secret-type (the API cannot "
                "exclude a type), or raise --max-alerts.",
                5,
            )
        alerts.append(json.loads(line))
    stderr = proc.stderr.read()
    if proc.wait() != 0:
        raise ExportError(f"gh api failed for {url}:\n{stderr.strip()}", 4)
    return alerts


def docs_provider_types(version: str) -> list[str]:
    """Provider secret types that raise user alerts, from the supported-patterns docs page."""
    docs_version = "enterprise-cloud@latest" if version in ("cloud", "ghec") else f"enterprise-server@{version}"
    if version in ("dotcom", "free-pro-team"):
        docs_version = "free-pro-team@latest"
    pathname = f"/en/{docs_version}/code-security/secret-scanning/introduction/supported-secret-scanning-patterns"
    url = f"https://docs.github.com/api/article/body?{urlencode({'pathname': pathname})}"
    try:
        with urllib.request.urlopen(url, timeout=60) as resp:
            body = resp.read().decode()
    except urllib.error.URLError as e:
        raise ExportError(
            f"Could not fetch supported patterns for '{version}' ({e}). Docs exist only for "
            "currently supported GHES versions; use the closest supported one.",
            4,
        ) from e

    header: list[str] | None = None
    types: list[str] = []
    for line in body.splitlines():
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip().replace("\\_", "_") for c in line.strip("|").split("|")]
        if "Secret type" in cells and "User alert" in cells:
            header = cells
            continue
        if header and len(cells) == len(header) and not set(cells[0]) <= set("-: "):
            row = dict(zip(header, cells))
            if row["User alert"] == "✓":
                types.extend(t for t in re.split(r"[,\s]+", row["Secret type"]) if SECRET_TYPE_RE.fullmatch(t))
    if not types:
        raise ExportError(f"No provider secret types found in the docs page for '{version}'.", 4)
    return list(dict.fromkeys(types))


def login(user: dict[str, Any] | None) -> str:
    return (user or {}).get("login") or ""


def first_location(alert: dict[str, Any]) -> str:
    d = alert.get("first_location_detected") or {}
    if d.get("path"):
        return d["path"]
    return next((v for k, v in d.items() if k.endswith("_url") and v), "")


def repo(alert: dict[str, Any]) -> dict[str, Any]:
    return alert.get("repository") or {}


Column = tuple[str, Callable[[dict[str, Any]], Any]]

COLUMNS: list[Column] = [
    ("Organization", lambda a: (repo(a).get("owner") or {}).get("login", "")),
    ("Repository", lambda a: repo(a).get("name", "")),
    ("Private repo", lambda a: repo(a).get("private")),
    ("Alert #", lambda a: a.get("number")),
    ("State", lambda a: a.get("state")),
    ("Resolution", lambda a: a.get("resolution") or ""),
    ("Resolution comment", lambda a: a.get("resolution_comment") or ""),
    ("Resolved by", lambda a: login(a.get("resolved_by"))),
    ("Resolved at", lambda a: a.get("resolved_at") or ""),
    ("Secret type", lambda a: a.get("secret_type_display_name") or a.get("secret_type")),
    ("Secret type ID", lambda a: a.get("secret_type")),
    ("Provider", lambda a: a.get("provider") or ""),
    ("Validity", lambda a: a.get("validity") or ""),
    ("Publicly leaked", lambda a: a.get("publicly_leaked")),
    ("Multi-repo", lambda a: a.get("multi_repo")),
    ("Push protection bypassed", lambda a: a.get("push_protection_bypassed")),
    ("Bypassed by", lambda a: login(a.get("push_protection_bypassed_by"))),
    ("Bypassed at", lambda a: a.get("push_protection_bypassed_at") or ""),
    ("Assigned to", lambda a: login(a.get("assigned_to"))),
    ("First location", first_location),
    ("Created at", lambda a: a.get("created_at") or ""),
    ("Updated at", lambda a: a.get("updated_at") or ""),
    ("Alert URL", lambda a: a.get("html_url") or ""),
]


def classify(
    alerts: Iterable[dict[str, Any]], generic_types: set[str], excluded: set[str]
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], collections.Counter[str]]:
    """De-duplicate on html_url, drop excluded types, and split by sheet."""
    seen: set[str] = set()
    provider: list[dict[str, Any]] = []
    generic: list[dict[str, Any]] = []
    dropped: collections.Counter[str] = collections.Counter()
    for a in alerts:
        a.pop("secret", None)
        key = a.get("html_url") or a.get("url") or json.dumps(a, sort_keys=True)
        if key in seen:
            continue
        seen.add(key)
        stype = a.get("secret_type") or ""
        if stype in excluded:
            dropped[stype] += 1
        elif stype in generic_types:
            generic.append(a)
        else:
            provider.append(a)
    return provider, generic, dropped


def write_workbook(path: str, sheets: dict[str, list[dict[str, Any]]], summary_rows: list[tuple[str, str]]) -> None:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
        from openpyxl.utils import get_column_letter
    except ImportError as e:
        raise ExportError(
            "openpyxl is required: run with `uv run scripts/export.py ...` or `pip install openpyxl`.", 3
        ) from e

    bold = Font(bold=True)
    link = Font(color="0563C1", underline="single")
    wb = Workbook()
    s = wb.active
    s.title = "Summary"
    s.append(["Secret scanning alert export"])
    s["A1"].font = bold
    for row in summary_rows:
        s.append(list(row))
    s.append([])

    s.append(["Sheet", "State", "Resolution", "Count"])
    for c in s[s.max_row]:
        c.font = bold
    for name, alerts in sheets.items():
        counts = collections.Counter((a.get("state") or "", a.get("resolution") or "") for a in alerts)
        for (state, resolution), n in sorted(counts.items()):
            s.append([name, state, resolution, n])
        s.append([name, "TOTAL", "", len(alerts)])
        s.cell(s.max_row, 2).font = bold
    s.append([])

    s.append(["Sheet", "Secret type", "Open", "Resolved", "Total"])
    for c in s[s.max_row]:
        c.font = bold
    for name, alerts in sheets.items():
        by_type: dict[str, collections.Counter[str]] = collections.defaultdict(collections.Counter)
        for a in alerts:
            by_type[a.get("secret_type_display_name") or a.get("secret_type") or ""][a.get("state") or ""] += 1
        for stype, c in sorted(by_type.items(), key=lambda kv: (-sum(kv[1].values()), kv[0])):
            s.append([name, stype, c["open"], c["resolved"], sum(c.values())])
    for col, width in zip("ABCDE", (30, 45, 20, 12, 10)):
        s.column_dimensions[col].width = width

    url_col = [h for h, _ in COLUMNS].index("Alert URL") + 1
    for name, alerts in sheets.items():
        ws = wb.create_sheet(name[:31])
        ws.append([h for h, _ in COLUMNS])
        for c in ws[1]:
            c.font = bold
        for a in sorted(alerts, key=lambda a: (repo(a).get("full_name") or "", a.get("number") or 0)):
            ws.append([f(a) for _, f in COLUMNS])
            cell = ws.cell(ws.max_row, url_col)
            if cell.value:
                cell.hyperlink = cell.value
                cell.font = link
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for i, (header, _) in enumerate(COLUMNS, 1):
            ws.column_dimensions[get_column_letter(i)].width = min(60, max(12, len(header) + 2))
    wb.save(path)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    scope = p.add_mutually_exclusive_group(required=True)
    scope.add_argument("--enterprise", help="enterprise slug")
    scope.add_argument("--org", help="organization login")
    scope.add_argument("--repo", help="OWNER/REPO")
    p.add_argument("--hostname", default="github.com", help="GitHub host, e.g. github.example.com for GHES")
    p.add_argument("--state", choices=["all", "open", "resolved"], default="all")
    p.add_argument(
        "--secret-type",
        action="append",
        metavar="TYPES",
        help="comma-separated include list for the provider/custom pass (repeatable). "
        "Default: every type the API returns without a filter.",
    )
    p.add_argument(
        "--docs-provider-types",
        metavar="VERSION",
        help="add every provider type that raises user alerts, per the supported-patterns docs for "
        "VERSION (a GHES version such as 3.19, or 'cloud'). Custom patterns are not included; add "
        "the ones you want with --secret-type.",
    )
    p.add_argument(
        "--exclude-secret-type",
        action="append",
        metavar="TYPES",
        help="comma-separated types to drop from the workbook (client-side: they are still downloaded)",
    )
    p.add_argument(
        "--generic-type",
        action="append",
        metavar="TYPES",
        help=f"override the generic/AI-detected type list (default: {','.join(GENERIC_TYPES)})",
    )
    p.add_argument("--no-generic", action="store_true", help="skip the generic/AI-detected pass")
    p.add_argument("--max-alerts", type=int, default=50000, help="abort any single query above this many alerts")
    p.add_argument(
        "--sample",
        type=int,
        nargs="?",
        const=1000,
        metavar="N",
        help="print secret_type counts for the first N alerts of the default query (default 1000) and exit",
    )
    p.add_argument("--output", "-o", help="workbook path (default: secret-scanning-alerts-<scope>-<date>.xlsx)")
    p.add_argument("--jsonl", help="also write the de-duplicated alerts (no secrets) to this JSONL file")
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if not shutil.which("gh"):
        print("gh CLI not found: https://cli.github.com", file=sys.stderr)
        return 3
    auth = subprocess.run(["gh", "auth", "token", "--hostname", args.hostname], capture_output=True, text=True)
    if auth.returncode != 0:
        print(f"gh is not authenticated for {args.hostname}: gh auth login --hostname {args.hostname}", file=sys.stderr)
        return 3

    base = alerts_path(args)
    scope = args.enterprise or args.org or args.repo
    today = dt.date.today().isoformat()
    include = split_csv(args.secret_type)
    excluded = set(split_csv(args.exclude_secret_type))
    generic_types = [] if args.no_generic else (split_csv(args.generic_type) or GENERIC_TYPES)

    try:
        if args.sample:
            alerts = gh_paginate(args.hostname, query_urls(base, args.state, None)[0], args.sample, False)
            print(f"secret_type counts in the first {len(alerts)} alerts:")
            for stype, n in collections.Counter(a.get("secret_type") for a in alerts).most_common():
                print(f"{n:7d}  {stype}")
            return 0

        if args.docs_provider_types:
            docs_types = docs_provider_types(args.docs_provider_types)
            print(f"{len(docs_types):7d} provider types from docs ({args.docs_provider_types})", file=sys.stderr)
            include = list(dict.fromkeys(include + docs_types))
        include = [t for t in include if t not in excluded]

        urls = query_urls(base, args.state, include or None)
        if generic_types:
            urls += query_urls(base, args.state, [t for t in generic_types if t not in excluded])
        fetched: list[dict[str, Any]] = []
        for url in urls:
            got = gh_paginate(args.hostname, url, args.max_alerts)
            print(f"{len(got):7d} alerts  {url}", file=sys.stderr)
            fetched.extend(got)

        provider, generic, dropped = classify(fetched, set(generic_types), excluded)
        sheets = {PROVIDER_SHEET: provider}
        if generic_types:
            sheets[GENERIC_SHEET] = generic

        summary_rows = [
            ("Host", args.hostname),
            ("Scope", f"{'enterprise' if args.enterprise else 'org' if args.org else 'repo'} {scope}"),
            ("State filter", args.state),
            ("Generated", today),
            ("Secret values", "Not included"),
        ]
        if include:
            source = f"supported-patterns docs ({args.docs_provider_types}) + --secret-type" if args.docs_provider_types else "--secret-type"
            summary_rows.append(("Provider/custom types", f"Include list of {len(include)} types from {source}"))
        if excluded:
            notes = [
                f"{t} ({dropped[t]} dropped)" if dropped.get(t) else f"{t} (not requested)"
                for t in sorted(excluded)
            ]
            summary_rows.append(("Excluded secret types", ", ".join(notes)))
        if not generic_types:
            summary_rows.append(("Generic/AI-detected types", "Not fetched (--no-generic)"))

        output = args.output or f"secret-scanning-alerts-{scope.replace('/', '-')}-{today}.xlsx"
        write_workbook(output, sheets, summary_rows)
    except ExportError as e:
        print(str(e), file=sys.stderr)
        return e.code

    if args.jsonl:
        with open(args.jsonl, "w") as fh:
            for a in provider + generic:
                fh.write(json.dumps(a) + "\n")

    counts = {}
    for name, alerts in sheets.items():
        c = collections.Counter(f"{a.get('state')}:{a.get('resolution') or ''}".rstrip(":") for a in alerts)
        counts[name] = {**dict(sorted(c.items())), "total": len(alerts)}
    print(
        json.dumps(
            {
                "output": output,
                "counts": counts,
                "dropped": dict(dropped),
                "commands": [f"gh api --hostname {args.hostname} --paginate '{u}'" for u in urls],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
