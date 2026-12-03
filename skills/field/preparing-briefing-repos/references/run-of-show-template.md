# Run-of-show template

A sensible default for `presenter/run-of-show.md`; adapt blocks to the agenda.
Block times MUST sum to the session length and match the README agenda.

````markdown
# Presenter run-of-show (<N> minutes)

Audience: <audience>. Goal: <one sentence>. Leave them with this repo as the
reference.

| Block      | Time    | Running clock | Page to show                         |
| ---------- | ------- | ------------- | ------------------------------------ |
| 1. Framing | <n> min | 0:00–0:05     | [<framing>.md](../<framing>.md)      |
| 2. Demos   | <n> min | 0:05–0:17     | [<topic>.md](../features/<topic>.md) |
| 3. Tour    | <n> min | 0:17–0:35     | [README TL;DR](../README.md#topics)  |
| 4. Q&A     | <n> min | 0:35–0:40     | [README](../README.md)               |

## Before the session (day before)

- [ ] Fork <demo repo> to your personal account; enable Issues if needed.
- [ ] Tool versions: `<tool> --version` is <min version>+.
- [ ] Signed in to the right account (`gh auth status`).
- [ ] Reset demo state: delete branches, PRs, and issues from earlier runs.
- [ ] Fallback objects created ahead of time (for example a pre-built session).
- [ ] Notifications off; clean browser profile with no private tabs or bookmarks
      visible.
- [ ] Fallback images open in tabs.

## 1. Framing (<n> min)

Show [<framing>.md](../<framing>.md).

- **Open with:** <one sourced fact or shift>.
- **Point at:** <table or diagram>.
- **Transition:** "<one line into the demos>."

## 2. Demos (<n> min)

### Demo A: <name> (<n> min)

Page: [<topic>.md](../features/<topic>.md)

1. <setup step, exact directory>
2. Run:

   ```bash
   <exact verified command>
   ```

3. <what to open and point out>
4. Talking point: <one line>.

**If it fails:** <known error> → <exact recovery command>.

**Fallback:** [<screenshot>](../media/<topic>/<file>.png).

## 3. Tour (<n> min, about 2 minutes each, no live demo)

| Topic                             | One thing to say | Visual                                 |
| --------------------------------- | ---------------- | -------------------------------------- |
| [<topic>](../features/<topic>.md) | <one line>       | [<image>](../media/<topic>/<file>.png) |

## 4. Q&A (<n> min)

Close: share this repo's link and the self-paced exercises.

## If you're running long

Drop in this order: <least important item> → <next> → <next>.
````

For comparison briefings, replace the tour with a walk through `comparison.md`:
one row at a time, the "when to choose" line for each option, then one short
demo per option that shows the main difference.
