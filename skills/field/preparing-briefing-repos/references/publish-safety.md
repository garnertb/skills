# Publish safety

Rules for keeping a briefing repo safe to make public, and the checks to run
before it is.

## Content rules

- NEVER include customer-internal data: internal system names, people, ticket
  IDs, internal metrics, or org and repo names the customer has not made public.
- NEVER include secrets, tokens, or `.env` content.
- Screenshots MUST come from public pages or demo or personal-fork repos only.
  Nothing from private repos, internal orgs, chat tools, or email in frame.
- Drop pricing, discounts, internal-only plan tiers, and unannounced dates
  entirely. Do not soften them into a callout.
- NEVER link Seismic or other internal field-content URLs. Cite a public source,
  or name the internal source only inside a callout.

## Confirm-before-sharing callout

Use for any claim whose public status is uncertain: internal job aids,
conversation kits, roadmap items, unpublished benchmarks, internal-only quotes.
Place it directly under the claim it covers:

```markdown
> [!WARNING] Confirm before sharing: <reason>. Source: <internal source name, no
> URL>.
```

Customer-facing deck content does not need a callout.

## Pre-publish checklist

Run from the briefing repo root and resolve every hit with the user:

```bash
grep -rn "Confirm before sharing" --include='*.md' .
grep -rniE "seismic|internal only|do not share|confidential|roadmap|pricing|discount" --include='*.md' .
grep -rniE "<meeting name>|<customer-internal terms>" .
gh repo view --json name,description,homepageUrl
```

- [ ] No `Confirm before sharing` callouts remain (each confirmed, rewritten
      from a public source, or deleted)
- [ ] No internal terms, meeting names, or customer-internal names in files,
      repo name, description, or commit messages
- [ ] Every image is credited or was captured from public or demo content
- [ ] Every link is public (no internal docs, Seismic, or private repos)
- [ ] Every command was verified, or the page says what was not verified

## Going public

Only on the user's instruction:

```bash
gh repo edit <owner>/<name> --visibility public --accept-visibility-change-consequences
```

Or transfer it to the org repo the user names. When asked to clean history,
squash to a single commit on `main` and delete working branches.
