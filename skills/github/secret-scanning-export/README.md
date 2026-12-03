# Secret scanning export

Exports GitHub secret scanning alerts (open and resolved, with resolution
reasons) to an Excel workbook for an enterprise, organization, or repository on
GitHub.com, GHE.com, or GitHub Enterprise Server.

## Usage

```bash
uv run scripts/export.py --enterprise my-enterprise
uv run scripts/export.py --hostname github.example.com --org my-org --state open
uv run scripts/export.py --hostname github.example.com --enterprise my-enterprise \
  --docs-provider-types 3.19 --exclude-secret-type my_noisy_custom_pattern
```

Run `uv run scripts/export.py --help` for every option and the exit codes.

## Highlights

- Fetches generic and AI-detected types (`password`, private keys, connection
  strings), which the API omits unless they are requested by name.
- Excludes a high-volume type without downloading it, using an include list
  built from the supported-patterns docs for your version.
- Never writes secret values.
- Aborts any query above `--max-alerts` instead of paging indefinitely.

Requires the `gh` CLI, authenticated for the target host, plus `openpyxl`
(installed automatically by `uv run`).
