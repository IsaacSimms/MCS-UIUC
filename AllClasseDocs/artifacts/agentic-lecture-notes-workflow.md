# Agentic Lecture Notes Workflow

This document outlines how to build out a week's lecture notes directory for any MCS-UIUC course when the user provides a target week folder and a list (or screenshot) of lessons and lectures. These instructions stay course-agnostic and pair with [lecture-breakdown-style-guide.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/AllClasseDocs/artifacts/lecture-breakdown-style-guide.md).

## Expected inputs

- **Target week directory:** e.g., `<Course>/WeekN`.
- **Lesson and lecture roster:** a Coursera sidebar screenshot or pasted list showing each lesson and its constituent lecture videos.
- **Optional clarifications:** if scope, naming, or non-lesson items (interviews, readings) are ambiguous—or if the user invokes `/grill-me`—resolve those decisions before writing files.

## Step 1: Inspect the repo and lock the roster

1. Read [lecture-breakdown-style-guide.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/AllClasseDocs/artifacts/lecture-breakdown-style-guide.md).
2. Inspect the course's `Syllabus.md`, the target week's existing files (such as `Gen/`), and 1–2 adjacent completed weeks to match local directory and naming conventions.
3. Transcribe the exact lesson and lecture roster from the user's screenshot or list. If the user references an attachment that did not arrive, stop and ask for it instead of guessing the lecture split.
4. Apply these defaults unless the user specifies otherwise:
   - Create one subfolder per numbered **Lesson** (`Lesson N <Title>/`).
   - Create one Markdown file per lecture inside its lesson subfolder, restarting `Lec1` per lesson to match Coursera numbering (e.g., `1.1`, `1.2` → `Lec1<Title>.md`, `Lec2<Title>.md`).
   - Skip non-lesson items (Overviews, Interviews, Quizzes, Programming Assignments).
   - Leave `Gen/` and any existing files untouched.

## Step 2: Research and verify primary sources first

Never write lecture notes from pretraining recall based on a lecture title alone. Generic web summaries and pretraining frequently pull the wrong case study, outdated figures, or off-syllabus framing. Gather and read primary sources before drafting.

**Source priority order:**
1. **Official UIUC course slides for the current term** — check the course website or URLs in `Syllabus.md`. If the current term's slide deck is not posted yet, fall back to the most recent prior term's official UIUC deck. Download and read the PDF slides directly (including diagrams and slide numbers) rather than relying on search snippets.
2. **Course-local references** — check `Syllabus.md` (readings, textbook chapters/sections) and `<Week>/Gen/` summaries to align terminology and course cross-references.
3. **Primary sources cited on the slides or syllabus** — fetch and read the actual referenced papers, official engineering post-mortems, RFCs, or textbook sections to verify exact mechanisms, timestamps, numbers, and formulas.
4. **Targeted web search** — use search to locate official course pages or primary documents, not as a substitute for reading them.

**Aligning MOOC videos with newer on-campus slides:**
- Map exact slide ranges to each lecture file before writing.
- Keep each note anchored to its Coursera MOOC lecture boundaries (which weekly quizzes test).
- When newer UIUC on-campus decks include post-MOOC additions (e.g., a recent outage or modern extension), include them inside the relevant lecture note clearly labeled as an **On-Campus Update** (with term and slide numbers) so MOOC quiz scope and current exam scope stay cleanly distinguished.

## Step 3: Write each lecture breakdown

Write one Markdown file per lecture following [lecture-breakdown-style-guide.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/AllClasseDocs/artifacts/lecture-breakdown-style-guide.md):

1. **Header & metadata**
   - `# Lecture <L.N>: <Title> (Lesson <L>: <Lesson Title>)`
   - One-line course/week/slide-range context line.
   - `(Agent generated)` on its own line below the context line.
2. **`## TLDR`**
   - One short paragraph capturing the core idea.
   - Concise 1–2 sentence definitions of the lecture's key terms right below.
3. **`## Key sections and what to retain`**
   - Target **3–5 numbered `###` sections** (more only when the lecture genuinely demands it).
   - Open every section with a **one-sentence plain-English explanation**, then move directly into precise technical detail, definitions, and inline formulas.
   - Do **not** split explanations into separate "Everyday view" / "Technical view" sub-blocks.
   - Include examples or metaphors only when the lecture supplies them or they are high-signal for retention; keep them brief and inline.
   - Use compact numbered `A -> B: ...` step lists for multi-step protocols or failure cascades, and short Markdown tables for side-by-side contrasts when the lecture compares mechanisms.
   - Add a light `**Builds on:**` pointer only when it clarifies a link to an earlier lecture or week.
   - End every section with `**Retain:**` stating the essential takeaway.
   - Mention only failure modes emphasized by the lecture or its primary sources.
   - Add a one-line `*Next:*` pointer only when the lecture itself introduces what follows.
4. **`## Recap`**
   - Tight bullet list of core takeaways.
5. **`## Sources`**
   - Compact bullet list citing the exact UIUC slide deck (with slide numbers) and every primary source verified for that note.

## Step 4: Verify before closing

Before reporting completion, verify all generated files:
- **Tree check:** confirm every lesson subfolder and lecture file matches the roster and `Gen/` is unchanged.
- **Structure check:** verify every file includes `(Agent generated)`, `## TLDR`, `## Key sections and what to retain`, `## Recap`, and `## Sources`; has 3–5 sections (unless justified) with a 1-to-1 `**Retain:**` line per section; and contains no "everyday view / technical view" split headings.
- **Accuracy check:** spot-check dates, quantitative figures, formulas, and protocol steps against the fetched slides and primary documents.
- **Handoff summary:** reply concisely with clickable links to every created file and list the primary sources verified.
