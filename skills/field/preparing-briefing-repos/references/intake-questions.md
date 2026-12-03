# Intake questions

Ask these in one `ask_user` form before building. Preselect the default; the
user can override any of them.

| Field             | Question                                          | Options (default first)                                                                                                      |
| ----------------- | ------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Audience and tone | Who is in the room, and what tone?                | Customer-facing engineering teams, plain language; leadership; mixed                                                         |
| Session length    | How long is the session? (sets all timings)       | 45 min; 30 min; 60 min                                                                                                       |
| Topic type        | Feature list, comparison, or both?                | Feature list; comparison; mixed                                                                                              |
| Framing section   | What goes on the framing page?                    | Themes and key stats; "why now" problem statement; none                                                                      |
| Availability      | How much availability detail per topic?           | Status and date only; status plus plans and policies; none                                                                   |
| Media sources     | Where do images come from?                        | Official changelog, blog, and docs images with credit, plus fresh screenshots of public or demo content; official only; none |
| Demo placement    | Where do demos live?                              | Shared reference pages plus a separate presenter run-of-show; inline in pages; no demos                                      |
| Demo repos        | Which repos can demos run against?                | Personal fork of a public demo repo (for example `octodemo/*`); a public demo repo directly                                  |
| Repo owner/name   | Where does the repo live, and what is it called?  | Presenter's personal account, private, neutral topic slug (no internal meeting name)                                         |
| Field content     | May internal field content (Seismic) be searched? | Yes, with Confirm-before-sharing callouts; no                                                                                |

Ask only when relevant:

- Comparison briefings: which options to compare, and which dimensions matter to
  this audience (for example where it runs, models, extensibility, context,
  governance, and admin controls).
- What the audience has already seen, so it can be skipped or moved to an "also
  announced" page.
- Any topic the presenter must not cover.
