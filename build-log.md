# Build log, news-image-20261127 rebuild (fresh authoring session)

Session: Saturday 28 November 2026, fresh authoring pass from the rebuild
brief. `render.py`, `main.py` and `entry.png` were written from the brief and
the reference set, not patched from the 27 Nov files.

## Skills used (name and version as given)

| Skill | Version | Used for |
| --- | --- | --- |
| makefun | 1.5.234 | platform rules, entry layout constraints |
| image-entry | version not stated | static image fit, PNG verification, canonical stdlib-only main.py, 2-run validation |
| news-image-frontpage | version not stated | front page formula, per-story date rule, PIL render + vertical budget |
| makefun-top10-analysis | 1.0.0 | reading the ten reference artefacts as images, pattern extraction |
| makefun-entry-differentiation | 1.0.0 | choosing the one provable differentiator (WHY IT MATTERS on every hero) |
| makefun-kit-fresh-check | 1.0.0 | preflight expectations; check itself left to the coordinator on the VM |
| makefun-recording-seal | 1.0.0 | lifecycle context for the seal step (not run here) |
| makefun-transcript-gate | 1.0.0 | authored-file discipline: file-tool writes, no heredoc/cp into the entry |
| makefun_reproduces_ceiling | 1.0.0 | Gate G authored share estimate before building |
| aturan-kerja | version not stated | builder working rules, no-dash rule, honest reporting |

## Reproduces ceiling (Gate G needs authored share >= 50%)

Committed text files, as lines on disk at the end of this pass:

- `render.py`: 849 lines (all authored this session)
- `main.py`: 98 lines (authored this session)
- `README.md`: 79 lines (authored in the original entry, edited this session)
- `build-log.md`: this file
- `goldfish-review.md`, `top10-analysis.md`: review documents, not program code
- `entry.png`: binary artefact, no counted lines
- no vendored library, no `*.min.js`, no copied file

Largest committed source file is `render.py` at 849 lines, and every line of
it was written in this session, so the ceiling is well above 50 percent
(authored source dominates the counted total). There is no vendored code to
dilute it, unlike the 3D entry that failed at 2.8 percent with 38,138 vendored
lines. Only Pillow is imported at render time, and Pillow is never committed.

## What changed against the 27 November entry

1. **B3 closed.** DATE CHECK now declares a 26 to 27 November window *and*
   names its exceptions in the same sentence: three lines dated 25 Nov (Seoul
   births, Kathmandu glacial lakes, India kit scheme) are tagged `25 NOV` on
   the page and named in the box. The ALSO heading no longer claims a single
   day.
2. **Kuwait is hero 1.** Drone kills two Italians in Kuwait (Reuters, first
   reported Thu 26 Nov). This was the largest single lever in the diagnostic:
   five of the ten live top entries led with it.
3. **WHY IT MATTERS on all three heroes**, one italic-marked navy line each,
   set off by extra leading above and below so it reads as its own module.
4. **Brazil (24 Nov) removed** and replaced by the verified 26 Nov story
   "Trump calls GDP figures 'fake'; wants probe" at ALSO #39.
5. **NZ final count demoted** from hero to panel 9, as the brief requires,
   with the ballot and Beehive vignette.
6. **Minor fixes carried in the same pass:** "Make Amazon Pay" named in full,
   Batumi timed 22:00 UTC with a 26 Nov tag, Macy's parade move attributed to
   Wed 25 Nov, Swiss envoy split out with its 25 Nov date, Kyiv items counted
   as Europe instead of Global, region bar segments each carry a name or a
   three-letter code rather than a bare number.
7. **Giza tanker fire and the Mali investigation are absent on purpose.** So
   is the prisoner swap: its core agreement is 11 to 12 Nov, and only a
   podcast interview repeating it falls on 26 Nov.

## Stories on the page: 40 total

- 3 heroes + 10 panels = 13 illustrated stories, each with a drawn vignette.
- 27 ALSO briefs, each carrying the date it happened or was first reported.

Region reconciliation, illustrated plus briefs, totals 40:

| Region | Heroes/panels | Briefs | Total |
| --- | --- | --- | --- |
| N America | 2 | 4 | 6 |
| Europe | 5 | 7 | 12 |
| Middle East | 3 | 2 | 5 |
| E Asia | 1 | 5 | 6 |
| S Asia | 0 | 3 | 3 |
| Oceania | 1 | 3 | 4 |
| Africa | 0 | 2 | 2 |
| SE Asia | 1 | 1 | 2 |
| **Total** | **13** | **27** | **40** |

Date split across the 27 briefs: 21 tagged 26 NOV, 3 tagged 27 NOV, 3 tagged
25 NOV. The three 25 NOV lines are the named exceptions in the DATE CHECK box.
The Bloomberg analysis "China's drones reshape Asia's militaries" was published
26 Nov 2026 18:01 UTC, so brief #35 is tagged 26 NOV, not 27 NOV.

## Visual design decisions

- Masthead in DejaVu Serif Bold at 46 px, date first and largest, per the
  ten-for-ten pattern in the reference set.
- Numbers strip opens with "2 ITALIANS KILLED IN KUWAIT", following the
  rank 1 pattern, then the day's economic figures.
- Figures for panels and heroes are drawn at one design height (96 px) and
  scaled down with LANCZOS, so every vignette keeps the same composition
  regardless of how tall its slot is.
- Every text block is measured with `textlength` before placement; a block
  that would not fit raises `ValueError` instead of overlapping. The build
  fails loudly rather than shipping a clipped page.
- The map uses an equirectangular projection over rough continent polygons
  with leader lines for the crowded western Europe cluster.

## Verification run in this session

Render: `/data/ni27/venv/bin/python render.py` (Pillow 13.0.0 on the box).

- Output: `entry.png`, 1024x1024, RGB, 199,265 bytes, well under 1 MiB
- sha256: `14d95132c767e459bf477988aee052396acd54684d160dbc40f40e2546a7d1f9`
- Two consecutive renders produced the same sha256 (deterministic)
- Full `PIL.Image.load()` decode succeeded, so the PNG is not truncated

Grader-style run, `main.py` only, read-only copy, empty output directories,
`python3 -P -s`, no Pillow available to the process:

| Run | Output dir | Exit | Wall time | sha256 written |
| --- | --- | --- | --- | --- |
| 1 | `out1` (empty) | 0 | 0.014 s | `14d95132...` |
| 2 | `out2` (empty) | 0 | 0.017 s | `14d95132...` |

Both runs are byte-identical to each other and to the repository `entry.png`.
`main.py` imports only `hashlib`, `os` and `sys`; there is no PIL reference
anywhere in it. Samefile guard tested: pointing `MAKEFUN_OUTPUT_DIR` at the
repository directory is refused with "refusing to copy entry.png onto itself",
exit 1. Missing output directory is also refused, exit 1.

Failures found and fixed during the visual pass:

1. Scene functions assumed a fixed height; short panel slots produced inverted
   rectangles and a `ValueError`. Fixed by rendering scenes at a design height
   and scaling into the slot.
2. `font.size` is not guaranteed on `ImageFont`; replaced with a `fsize()`
   helper that falls back to 11.
3. Footer collided with the bottom border after the first type-size bump.
   Fixed by trimming hero and panel scene heights to 96 and 52 px, leaving a
   22 px margin above the inner border (last content row 999, border 1021).
4. `ALL DAY` in the timeline crowded the next word; time-to-text offset is now
   measured instead of hard-coded at 32 px.

## Not done here, by instruction

No commit, no bundle, no submit. The coordinator pulls these files and runs
the kit check on the VM.
