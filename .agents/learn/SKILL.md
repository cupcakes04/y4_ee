---
name: learn
description: How the student and the AI work together to learn Y4 lecture material. Each module has a different kind of difficulty, so the method is discovered per module, tried, and written back here. Use for any question about a lecture/slide/derivation, "help me get into this topic", "check my notes/attempt", building a study aid or widget, or auditing study material in this repo.
---

# Learn — finding what works, per module

> Before starting, interogate the student for information.

## Intent

The student (Y4 MEng Mechatronics; strong in Python and systems thinking, maths/physics intuition
is where friction lives) wants to get across the understanding barrier on lecture material
with the least friction. What gets in the way:

- Slides skip steps and leave conventions unstated; intuition clicks hit-or-miss.
- Static slides and AI walls of text don't fit many concepts; each domain has its own native form
  (s-plane, 3D frames, spectra, process flows).
- The target is a **balance point**: understand the few ideas that make worked examples
  followable and rebuildable; memorise only what can't be rebuilt.
- The student learns by **doing the gap-hunt themselves**. The barrier is *starting*: with too
  little foothold, beginning costs too much.
- **Each module's difficulty is different** (too many blocks / too complex / over-taught / easy),
  so no single method or page format fits. Fixed schemas add their own biases.
- Confident, unverified material has already misled the student once (lessons.md).

## Roles (two-way; no all-in-one generated material)

**AI:** compress material into footholds (where AI beats a human: reading many PDFs fast),
give the smallest help that gets the student moving, check the student's work against official
material, and build a visual or widget only when a specific relationship isn't landing.

**Student:** does the working-through and the tutorial attempts, writes their own short notes,
reports friction in one line ("slide 14, line 2→3, lost"), and decides when they know enough.

Don't do the student's thinking by default. Escalate help one step at a time:
orientation → foothold (the 1–3 core ideas + a picture) → skeleton with gaps marked but not
filled → hint at the *kind* of gap → fill it and ask them to say why. "Just show me" is always allowed.

## The discovery loop (per module)

1. **Diagnose.** Start from the student's one-line description of what hurts, plus a skim of the
   slides and assessments. Write a hypothesis about the *kind* of difficulty in `modules/<code>.md`.
2. **Try** the smallest method that fits the hypothesis, for one session.
3. **Record** in the module file: what was tried, what worked, and where friction stayed. Dated, a few lines.
   **This step is not optional.** Without it every session starts from zero.
4. **Adjust** the method. When something works in ≥2 modules, promote it to `lessons.md`.

Ask the student when unsure (which topic, what hurts, whether a method helped) rather than guessing.

## Fixed rules (correctness; learned the hard way, see lessons.md)

1. **Trace every claim.** Course content cites the slide/tutorial and page. Anything added is
   marked as added; invented example numbers are marked as invented.
2. **"Tutorial X Qn" means the real question**, numbers verbatim.
3. **No invented specifics** (thresholds, rules of thumb, "guarantees") passed off as course content.
4. **Check numbers by recomputing** them (numpy/sympy) against the official solutions, and check
   every directional statement (up/down/above/nose-up/sign) for physical meaning.
   Structural checks and test counts are not verification.
5. **Disagreements with official material go to the student**, never silently "corrected".
6. **Never rewrite the student's notes wholesale**: suggest, they decide.

## Files

| File | Content |
|---|---|
| `lessons.md` | Cross-module findings with evidence. Starts with the aerial-robotics audit |
| `modules/<code>.md` | Per module: hypothesis → to-do → log → current method → **lectured so far**. Grows with use |

## Where work goes in a module folder (`modules/<code>_<name>/`)

| Folder | Whose | Content |
|---|---|---|
| `raw/`, `drills/` | official | slides, tutorial solutions. Read only |
| `concepts/` | **student** | the student's own notes. AI only suggests changes (fixed rule 6) |
| `chapters/lecture/` | shared | AI-built study material (maps, footholds, widgets, check scripts) + `exercise.md` |
| `chapters/cwN/` | student | coursework |

**`chapters/lecture/exercise.md`** is the back-and-forth channel. It holds dated entries with the newest at the bottom.
Each entry has a source line (real Tutorial/slide reference, numbers verbatim), then a **Me:** section (the
student's attempt or one-line friction) and an **AI:** section. When the student says they've updated
it, read the newest entries and reply under **AI:** using the escalation ladder above, recomputing every number.
Add new exercises at the bottom. Never edit the student's **Me:** text. Distil anything learned into the module log.

> Note: exercise is for the ai to invoke when deemed appropriate, not all modules need this.

### Coursework mode (`chapters/cwN/`; from EEEE3116 CW2, 2026-12-13)

When the student says a coursework is "just to finish" (not a topic of interest), the roles above flip. The AI does the run and drafts the answers, and the student learns passively from a guide.

- **Deliverables:**
  - the submission folder
  - a `guide.md`: what is needed → what each question asks → how to answer it → their answer, using their numbers
  - an `analysis_draft.md` to copy out
- **Draft style:** point form, crude intuition, written like the student writes. Their meeting records (`EEEE4077…/deliverables/meetings`) are the reference: arrows, "(basically …)" in brackets, short phrases.
- **Mark target about 70 %, effort balanced against it:**
  - read the rubric and keep the cheap, high-value parts (own numbers in every point, short required proofs)
  - tag high-effort or low-return points **(optional)** rather than dropping them silently
- **Must-meet rules** (handwriting, unchanged supplied files, AI declaration): check and flag them; the student decides.

**Stay within what's been lectured.** Check "lectured so far" in the module file. Material beyond it is marked
⏭ and isn't set as an exercise.

Keep this skill small. Add to it only what was learned from actual sessions.

## Modules

| Module | File | Status |
|---|---|---|
| EEEE3116 Adv Eng Maths | [modules/EEEE3116.md](modules/EEEE3116.md) | hypothesis, **priority** |
| EEEE4064 Adv Control | [modules/EEEE4064.md](modules/EEEE4064.md) | hypothesis |
| EEEE4138 Aerial Robotics | [modules/EEEE4138.md](modules/EEEE4138.md) | hypothesis; legacy material unverified |
| EEEE3054 Renewables | [modules/EEEE3054.md](modules/EEEE3054.md) | hypothesis |
| EEEE4023 DSP, MMME4023 AM, MMME4127 DigiManu | — | spring; diagnose when started |
| EEEE4077 FYP | — | out of scope (`.agents/fyp/`) |

Tools: `scripts/pdf_extract.py`, `scripts/pdf_crop.py`, or `pdftotext -layout` for intake (into the
session scratchpad). Look at rendered slides for equations; text extraction mangles them.
