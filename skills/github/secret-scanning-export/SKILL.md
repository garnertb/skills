---
name: secret-scanning-export
description: >
  Export GitHub secret scanning alerts (open and resolved, with resolution
  reason, comment, who closed them, validity, push protection bypasses, and a
  link to each alert) to an Excel spreadsheet for an enterprise, organization,
  or repository on GitHub.com, GHE.com, or GitHub Enterprise Server. Use this
  whenever someone asks for a secret scanning report, export, spreadsheet, CSV,
  inventory, or audit of leaked secrets/credentials, including requests like
  "export all secret scanning issues", "list false positive secret alerts", or
  "secret scanning report for our GHES instance", and when a high-volume custom
  pattern must be left out. Do NOT use for fixing or rotating a specific leaked
  secret, configuring push protection, or writing custom patterns.
metadata:
  version: "1.0.0"
---

# Secret scanning export

Produces an `.xlsx` workbook of secret scanning alerts with the bundled script,
[scripts/export.py](./scripts/export.py). The script does the API calls,
de-duplication, and formatting deterministically. Do not rebuild it with ad hoc
`gh api` pipelines: the edge cases below are easy to get wrong.

## What the workbook contains

- **Summary**: host, scope, date, filters, excluded types, counts by sheet,
  state, and resolution, and counts by secret type.
- **Provider & custom patterns**: partner/provider and custom pattern alerts.
- **Generic patterns**: non-provider and AI-detected types (`password`, private
  keys, connection strings, auth headers).
- Alert sheets have one row per alert: org, repo, alert number, state,
  resolution and comment, resolved by and at, secret type, validity, publicly
  leaked, multi-repo, push protection bypass details, assignee, first location,
  dates, and a clickable alert URL. Header row bold, frozen, and filterable.

Secret values are never written. Every request sends `hide_secret=true` and the
script drops the `secret` field even if an older server ignores that parameter.
Keep it that way in anything you add: the report is shared by email.

## Workflow

1. **Pin down the target.** Host (`github.com`, a `*.ghe.com` tenant, or a GHES
   hostname), scope (enterprise slug, org, or `owner/repo`), and whether any
   secret types should be excluded. For GHES, get the version from
   `gh api --hostname <host> /meta --jq .installed_version`.
2. **Check access.** `gh auth status --hostname <host>`. The enterprise endpoint
   needs an enterprise owner or security manager, with a token that has `repo`
   or `security_events` (classic) scope. On a 403/404 for the enterprise
   endpoint, report it and ask before falling back to per-org exports: that is
   many more calls and may silently miss orgs.
3. **Size it when the volume is unknown or suspected large** (any GHES instance,
   or the user mentions a noisy pattern):

   ```bash
   uv run scripts/export.py --hostname <host> --enterprise <slug> --sample
   ```

   This prints `secret_type` counts for the first 1,000 alerts and exits.

4. **Run the export.**

   ```bash
   uv run scripts/export.py --hostname <host> --enterprise <slug> \
     -o <name>-secret-scanning-alerts-<YYYY-MM-DD>.xlsx
   ```

   `uv run` installs `openpyxl` from the script's inline metadata. Without uv,
   use a virtualenv with `pip install openpyxl` and run it with `python3`.

5. **Verify, then report.** The script prints JSON with per-sheet counts by
   `state:resolution`, any client-side drops, and the exact `gh api` commands.
   Give the user the counts table and the commands so they can re-run it.

Exit codes: `3` missing prerequisite or auth, `4` API failure, `5` a query hit
`--max-alerts`. A non-zero exit means no workbook; never report partial data as
complete.

## Two API behaviors that shape the export

**Generic and AI-detected types are opt-in.** A query without `secret_type`
returns only provider and custom pattern alerts. `password` and the other
generic types come back only when named explicitly, so the script runs a second
pass for them. In one real enterprise this was 1,292 of 1,524 alerts. Without
that pass, most alerts would silently be missing.

**There is no exclude filter.** `secret_type` can only include types. To leave a
high-volume type out (for example, a custom pattern with a million alerts), do
not page through everything and filter afterwards: that can mean 10,000+ API
calls. Build an include list instead. See
[reference/excluding-types.md](./reference/excluding-types.md) before excluding
anything. Short version:

```bash
uv run scripts/export.py --hostname <host> --enterprise <slug> \
  --docs-provider-types <ghes-version|cloud> \
  --secret-type <other custom pattern types to keep> \
  --exclude-secret-type <noisy type>
```

`--max-alerts` (default 50,000 per query) aborts a runaway query with exit 5.
Raise it deliberately, not as a reflex.

## Options

| Flag                                  | Purpose                                                                   |
| ------------------------------------- | ------------------------------------------------------------------------- |
| `--enterprise` / `--org` / `--repo`   | Scope (exactly one)                                                       |
| `--hostname`                          | Target host; default `github.com`                                         |
| `--state all\|open\|resolved`         | Alert state; default `all`                                                |
| `--secret-type a,b`                   | Include list for the provider/custom pass                                 |
| `--docs-provider-types VERSION`       | Add every provider type that raises user alerts per the docs for VERSION  |
| `--exclude-secret-type a,b`           | Drop types; not requested at all when an include list is used             |
| `--generic-type a,b` / `--no-generic` | Override or skip the generic/AI-detected pass                             |
| `--sample [N]`                        | Print type counts for the first N alerts (default 1,000) and exit         |
| `--max-alerts N`                      | Abort any single query above N alerts (default 50,000)                    |
| `-o PATH` / `--jsonl PATH`            | Workbook path; optional de-duplicated JSONL (no secrets) for reprocessing |

## When the requester cannot run it

Requesters often lack `gh` or Python (VDI, locked-down laptop). If you have
access, run it for them and deliver the workbook. If only they have access (for
example a GHES instance you cannot reach), give them the exact commands above,
filled in with their host, slug, version, and exclusions, plus the install steps
for `gh`, `uv`, and this skill.

## Tests

```bash
uv run --with openpyxl python -m unittest scripts/test_export.py
```
