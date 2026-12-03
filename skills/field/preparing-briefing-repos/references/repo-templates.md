# Repo templates

Sensible defaults for each file in a briefing repo; adapt wording to the
audience, but keep the topic page layout identical across pages.

## Contents

- [README.md](#readmemd)
- [Topic page](#topic-page)
- [Comparison page](#comparison-page)
- [Framing page](#framing-page)
- [Media credits](#media-credits)

## README.md

````markdown
# <Briefing title>

<p align="center">
  <img src="media/<framing>/banner.png" width="880" alt="<alt text>">
  <br><sub>Banner from <a href="<public source>"><source name></a>.</sub>
</p>

A reference for <what this covers>. Each page has a one-line summary, why it
matters, how it works, a **Try it** section, and links to official sources.

_Last updated <Month D, YYYY>. Preview features can change; check the linked
sources for the latest._

## Agenda (about <N> minutes)

| Time    | Topic                                                                 |
| ------- | --------------------------------------------------------------------- |
| <n> min | [<Framing title>](<framing>.md)                                       |
| <n> min | Demos: [<topic>](features/<topic>.md), [<topic>](features/<topic>.md) |
| <n> min | Tour of the rest of the list below                                    |
| <n> min | Q&A                                                                   |

## TL;DR

<a id="topics"></a>

| Topic                              | Status                  | What it is | Links                          |
| ---------------------------------- | ----------------------- | ---------- | ------------------------------ |
| [**<Topic>**](features/<topic>.md) | Public preview · <date> | <one line> | [Changelog](url) · [Docs](url) |

## Try it yourself

| Exercise          | Time    | Where it runs     |
| ----------------- | ------- | ----------------- |
| [<Exercise>](url) | <n> min | Codespace / local |

Exercises create a fork in your own account; publish changes only to your fork.

## Sources and media

- Official sources: <changelog>, <docs>, <blog>.
- Screenshots and animations are from those official pages (credited under each
  image) or captured from public pages on the date shown.

## Repository layout

```
README.md          this page
<framing>.md       <framing description>
features/          one page per topic
presenter/         run-of-show for the live session
media/<topic>/     images used by each page
```
````

## Topic page

ALWAYS use this layout for `features/<topic>.md` and `topics/<option>.md`:

````markdown
# <Topic name>

![<Status> · <date>](https://img.shields.io/badge/<Status_with_underscores>-<Mon_D,_YYYY>-1a7f37?style=for-the-badge)

**In one line:** <what it is, in one sentence>.

<p align="center">
  <img src="../media/<topic>/<file>.png" width="820" alt="<alt text>">
  <br><sub><Screenshot|Animation> from <a href="<url>"><source></a>.</sub>
</p>

## Why it matters

- **<Benefit>.** <One or two sentences, sourced.>
- **<Benefit>.** <...>
- **<Benefit>.** <...>

## How it works

<Short explanation. Use a Mermaid diagram, a table, or media. Keep claims
sourced.>

## Try it

<Prerequisites with minimum versions.>

```bash
<exact verified command or prompt>
```

## Links

- Changelog: [<title>](url)
- Docs: [<title>](url)
- Hands-on: [<exercise>](url) (<n> minutes)

[← Back to the briefing](../README.md)
````

Badge colors: `1a7f37` (green) for generally available, `8250df` (purple) for
preview. In shields.io, use `_` for spaces and `__` for a literal underscore.

## Comparison page

`comparison.md` for briefings that compare options (for example agent
harnesses). One column per option; rows are the dimensions agreed in intake.

```markdown
# <What is being compared>

**In one line:** <the key difference across options>.

| Dimension       | [<Option A>](topics/<a>.md) | [<Option B>](topics/<b>.md) | [<Option C>](topics/<c>.md) |
| --------------- | --------------------------- | --------------------------- | --------------------------- |
| Status          | GA · <date>                 | Public preview · <date>     | GA · <date>                 |
| Where it runs   | <...>                       | <...>                       | <...>                       |
| Who drives it   | <...>                       | <...>                       | <...>                       |
| Context it uses | <...>                       | <...>                       | <...>                       |
| Extensibility   | <...>                       | <...>                       | <...>                       |
| Admin controls  | <...>                       | <...>                       | <...>                       |
| Best for        | <...>                       | <...>                       | <...>                       |

## When to choose which

- **<Option A>** when <situation>.
- **<Option B>** when <situation>.

## Sources

- <one public source per row or option>

[← Back to the briefing](README.md)
```

Every cell MUST be backed by a source listed below the table. Use "Not
documented" rather than guessing.

## Framing page

The themes, big-picture, or "why now" page.

```markdown
# <Framing title>

<Lead image with credit.>

## The story in one paragraph

<Problem → response → what changes for the audience.>

## Themes

| Theme       | What it's about | Topics in this briefing              |
| ----------- | --------------- | ------------------------------------ |
| **<Theme>** | <one line>      | [<topic>](features/<topic>.md) · ... |

## Key numbers

| Number  | Context    |
| ------- | ---------- |
| **<n>** | <one line> |

<sub>All figures: <public source links>.</sub>

## Questions to discuss as a team

- <Open question tied to a theme>

## Sources

- <public source links>

[← Back to the briefing](README.md)
```

## Media credits

Put a credit line under every image:

- Official image: `<sub>Image from <a href="<url>"><page title></a>.</sub>`
- Fresh capture:
  `<sub>Screenshot of <a href="<url>"><page></a>, captured <Mon D, YYYY>.</sub>`
- Video frames:
  `<sub>Animation from the official <a href="<url>"><video title></a> video.</sub>`
