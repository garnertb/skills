---
name: preparing-briefing-repos
description: >
  Builds a customer-facing briefing repository for a customer meeting, demo, or
  enablement session: intake questions, approved structure, primary-source
  research, one page per topic, a timed presenter run-of-show, safe media, and a
  publish-safety review. Use when asked to create a briefing repo, demo repo,
  reference repo, run-of-show, or meeting handout for a customer briefing,
  enablement session, "what's new" walkthrough, or comparison of tools.
metadata:
  author: garnertb
  version: "1.0"
---

# Preparing Briefing Repos

Turn a user's notes and links into a GitHub repository the audience keeps as a
reference after the meeting, plus a presenter run-of-show. The repo MUST be
accurate (every claim sourced), safe to make public, and readable on github.com.

Reference files (read each when you reach the step that needs it):

- [references/intake-questions.md](references/intake-questions.md): intake
  question set and defaults
- [references/repo-templates.md](references/repo-templates.md): README, topic
  page, comparison page, and framing page templates
- [references/run-of-show-template.md](references/run-of-show-template.md):
  presenter run-of-show template
- [references/publish-safety.md](references/publish-safety.md): internal content
  rules, the Confirm-before-sharing callout, and the pre-publish checklist

## Workflow checklist

Copy this into your response and check items off:

```
- [ ] 1. Intake: read notes and links, ask clarifying questions
- [ ] 2. Propose structure; get approval
- [ ] 3. Create the repo (private)
- [ ] 4. Research every topic from primary sources
- [ ] 5. Pull field content with Confirm-before-sharing flags
- [ ] 6. Collect media safely
- [ ] 7. Write topic pages, README, framing page
- [ ] 8. Write presenter run-of-show
- [ ] 9. Verify rendering on github.com
- [ ] 10. Publish-safety pass and cleanup
- [ ] 11. Report
```

## 1. Intake

The user pastes notes and links. Before building anything, ask clarifying
questions with the `ask_user` tool (one form, not plain text), using
[references/intake-questions.md](references/intake-questions.md). NEVER start
writing files on assumptions about audience, session length, or availability
detail.

Decide the **topic type** from the intake:

- **Feature list** ("what's new", launch recap): one page per feature under
  `features/`.
- **Comparison** (for example differences between agent harnesses, tools, or
  editions): one page per option under `topics/` plus `comparison.md` with a
  side-by-side table. The comparison table is the centerpiece; option pages hold
  the detail.
- **Mixed**: use both and say so in the proposal.

## 2. Propose the structure

Present the file tree, the agenda (times MUST sum to the session length), and
the list of topic pages. Wait for approval before writing. Default layout:

```
README.md            banner, agenda, TL;DR table, Try it yourself, sources, layout
<framing>.md         themes, big picture, or "why now" page
features/ or topics/ one page per topic
comparison.md        comparison briefings only
also-announced.md    optional: items not covered in depth
presenter/           run-of-show.md
media/<topic>/       images and animations per topic
```

## 3. Create the repo

```bash
gh repo create <owner>/<name> --private --description "<neutral description>"
```

- ALWAYS create it **private**. The user decides later whether to make it public
  or move it to an org repo.
- Write everything as if it will be public from the first commit.
- Use a neutral repo name and description. The meeting name may be internal (for
  example a customer program name); keep it out of the repo name, description,
  and files unless the user approves it.
- Work on a branch and push often so pages can be checked on github.com.

## 4. Research from primary sources

- Research each topic from official sources: changelog, docs, product blog,
  release notes. Parallelize with one subagent per topic; give each the topic,
  the user's notes for it, the page template, and these rules.
- Verify **every** claim, number, date, status, and command against a source.
  Run commands when possible; NEVER publish a command you could not confirm.
- Correct the user's notes where sources disagree. Keep a running list (notes
  said → source says → link) for the report.
- Use one status format everywhere, for example `Public preview · Oct 28, 2026`
  or `Generally available · Oct 6, 2026`, at the detail level chosen in intake.
  Omit plan, policy, and enablement details unless the user asked for them.
- Add a "Last updated <date>" line to the README and note that preview features
  can change.

## 5. Field content

When the Seismic tools are available, search them for each topic
(`seismic-generative_search_for_answer_or_summary`,
`seismic-generative_search_for_retrieving_contents`).

- Customer-facing deck content MAY be used without a flag.
- Anything else of uncertain public status MUST get an inline
  Confirm-before-sharing callout.
- Drop pricing, discounts, and internal-only tiers entirely.
- NEVER put Seismic URLs in the repo; the audience cannot open them. Cite a
  public source instead.

Callout format and rules:
[references/publish-safety.md](references/publish-safety.md).

## 6. Media

- Prefer official images and animations from changelog, blog, and docs pages.
  Download them into `media/<topic>/` and credit each under the image.
- Capture fresh screenshots only from public or demo content (for example
  `octodemo/*` repos or a fork in the presenter's personal account), in a clean
  browser profile. Nothing private, customer-internal, or from internal orgs may
  be in frame.
- For animations, extract frames from official videos rather than recording
  private screens.
- If a capture is not possible, record it for the report. NEVER fabricate or
  mock a screenshot.
- Use relative image paths and descriptive alt text.

## 7. Write the pages

Use [references/repo-templates.md](references/repo-templates.md). Every topic
page uses the same layout, in this order:

1. Title and status badge (status + date)
2. **In one line:** summary
3. Lead image or animation with credit
4. **Why it matters** (3 to 4 audience-oriented bullets)
5. **How it works** (diagram, table, or media)
6. **Try it** (exact, verified command or prompt)
7. **Links** (changelog, docs, hands-on)
8. Back link to the README

The README TL;DR table MUST link every topic page and use the same status
strings as the pages. Tone: customer-facing and plain; no internal jargon; no
superlatives the sources don't support.

## 8. Presenter run-of-show

Write `presenter/run-of-show.md` from
[references/run-of-show-template.md](references/run-of-show-template.md): timed
blocks with a running clock that sums to the session length, a day-before prep
checklist, exact demo commands, failure recovery for each demo, fallback
screenshots, and a drop order for running long. Demos MUST run against demo or
personal-fork repos only.

## 9. Verify rendering

Push the branch and check each page on github.com:

- Every page renders; Mermaid diagrams and tables display.
- Every image loads (relative paths, filename case matches).
- Every internal link and anchor resolves; external links load.
- Agenda times and the run-of-show clock add up.

Fix and re-check until clean.

## 10. Publish-safety pass and cleanup

Run the checklist in
[references/publish-safety.md](references/publish-safety.md). Resolve **every**
Confirm-before-sharing callout with the user before the repo goes public:
confirm, rewrite from a public source, or delete. When the user asks, squash to
a clean `main` and delete working branches.

## 11. Report

- Repo URL and visibility; what was built (pages, media count)
- Corrections to the user's notes (notes said → source says → link)
- Every open Confirm-before-sharing item (file, claim, reason)
- Media that could not be captured, and what was used instead
- Open decisions: visibility, org move, meeting-name check
