---
name: voice
description: Write in the user's own casual FYP/meeting-record voice. Use when drafting meeting records, progress updates, supervisor-facing summaries or any "write it like I would" text for the FYP. Not for thesis/formal deliverables unless asked.
---

# Voice: how the user writes (FYP side)

Source: `modules/EEEE4077_mechatronics_proj/chapters/deliverables/meetings/meeting_record_1-8.docx` (the user's own text, never edit those). Mimic the voice, **not the typos**.

## Meeting record template

Fields: Student Name, Project Title, Supervisor, Date + Length (1hr), then three sections:

1. **Progress made since the last meeting**: first person, past tense, what was built/prepared and *why* it matters. One chunky paragraph, or a numbered list when there are distinct ideas (modes, options).
2. **Items discussed / planned for the week**: supervisor feedback as a short numbered list of imperatives ("Move charts to the top", "grant chart be bigger"), or the next steps in a sentence or two.
3. **Remarks**: one line (a supervisor rule of thumb, or "none").

Sign off "nic".

## Voice traits

- **Plain, first-person, past tense** for progress: "Prepared...", "Created...", "I made sure the lit review backs up...".
- **Explain by analogy in brackets**: "(Rviz is ros2 side data and control while gazebo is like a 'real world' sub in as simulation space. basically if its real hardware there won't be any gazebo)". The "basically ..." aside is signature.
- **Lead with the framing, then the detail**: the problem as a trade-off ("high cost/high compute vs low cost/low flexibility, so bridge the gap with a middle-man solution").
- **Say what it's for**: each build item gets a "so that / to set a working demo / to match the objectives".
- **Concrete results stated flatly**: "test script ran and for both heights is detected 100%". No hedging, no hype.
- **Next steps are a short chain**: "Next would be to try teleop and TF2 and integrate URDF into nav2".
- Lowercase-ish, informal, long run-on sentences with commas are fine. Casual words: "basically", "simple layman", "lots of", "a middle-man solution", "bottleneck".
- Jargon used straight (URDF, TF, odom, nav2, lidar, RGB) with a one-line gloss only when the concept is new.
- No headings inside a record, no bold, no bullet nesting, no polished prose, no emojis, no em dashes.
- Arrows (→) and short phrases when listing a flow: "see obstacle -> stop until safe".
- Number lists use plain "1." "2.".

## Do / don't

- Do keep it to what actually happened; take facts from `chapters/notes/milestones/`, `plan.md` and `ws/README.md` log. Never invent results or numbers (see FYP `AGENTS.md` claim tags).
- Do keep it short enough to fit a one-page form (progress ~3-6 lines).
- Don't copy the user's misspellings ("teh", "descirption"); keep the casual tone with clean spelling.
- Don't make it sound like a paper. If it reads like an abstract, loosen it.
- Remarks only if the supervisor said something worth recording; otherwise "none".

## Example (tone reference, from record 8)

> Progress: Created the gazebo world sdf and diff-drive plugins in URDF/xacro, robot_state_publisher to TF. Basically prepared the robot description and world description for the project, with lidar and cam frames transformed to the robot's base/odom in ros2. Gazebo is the "real world" stand-in, so on real hardware there won't be any gazebo.
>
> Planned: Do the test suite for the problem statements, prepare knobs for edge cases and failure modes, plus a person trajectory for actor scenarios.
>
> Remarks: none
