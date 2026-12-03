# Excluding a high-volume secret type

The alerts API filters `secret_type` by inclusion only. To leave a type out of
the export without downloading it, request every other type explicitly.

## Why not filter afterwards

`--exclude-secret-type` on its own still pages through every alert of that type
before dropping it. At 100 alerts per page, a pattern with 1,000,000 alerts
costs 10,000+ requests: hours of runtime, rate limits on GHES, and load on the
instance. `--max-alerts` stops that, and exits 5, before it gets far.

## Recipe

1. **Identify the noisy type's `secret_type` ID.** Custom patterns are often
   referred to by their number in the UI (for example "pattern #16"); the API
   only knows the ID.

   ```bash
   uv run scripts/export.py --hostname <host> --enterprise <slug> --sample
   uv run scripts/export.py --hostname <host> --enterprise <slug> --sample --state resolved
   ```

   The dominant type is almost always the noisy one. Show the user its ID and
   display name and confirm it is the pattern they mean before excluding it.

2. **Collect the other custom patterns to keep.** The docs list only built-in
   provider types, so custom patterns (enterprise, org, and repo level) must be
   added by hand. Look for IDs in the `--sample` output that are not provider
   types. List the custom patterns with the user from the UI (enterprise
   settings → Code security → Custom patterns, and the org equivalents). If the
   noisy pattern hides the others in the sample, run `--sample` per org with
   `--org`. Ask the user rather than guess when the list may be incomplete.

3. **Run with an include list.**

   ```bash
   uv run scripts/export.py --hostname <host> --enterprise <slug> \
     --docs-provider-types <version> \
     --secret-type <custom_type_a>,<custom_type_b> \
     --exclude-secret-type <noisy_type>
   ```

   `--docs-provider-types` reads the supported secret scanning patterns page for
   that version and keeps every type with "User alert" support. Use the GHES
   minor version (`3.19`), or `cloud` for GHEC/GHE.com. Docs exist only for
   supported GHES releases; for an older instance use the oldest supported
   version and tell the user that provider types added in later releases can be
   ignored, but types retired since may be missed.

4. **Report the caveat with the counts.** The Summary sheet records the include
   list size and the excluded type. Tell the user plainly: the export contains
   only the listed types, so any custom pattern not in `--secret-type` is
   missing, and the excluded pattern's alerts are not in the workbook at all.

## Checking the include list covers everything

On a host where a full download is affordable, compare a normal run with an
include-list run that excludes one type. The provider sheet totals should differ
by exactly that type's count. On GHEC, a full run gave 232 provider alerts, and
`--docs-provider-types cloud --exclude-secret-type databricks_access_token` gave
185, which is 232 minus 47 databricks alerts.
