---
question: What does evidence-backed exam-prep research and CS 425 student experience say about the optimal structure, formatting, ProctorU legibility constraints, and prioritized Front/Back content blueprint for a 1-sheet double-sided US Letter cheat sheet for the UIUC CS 425 Final Exam?
researched: 2026-12-11
reconciled: 2026-12-11
confidence: confident
versions:
  - Local course docs: PiazzaInstructions.md (Fall 2026), Syllabus.md (Fall 2026), ProvidedPracticeQuestions.md (Fall 2026)
  - Peer-reviewed studies: Larkin & Simon (1987), Dorsel & Cundiff (1979), Skidmore & Aagaard (2004), Erbe (2007), Dickson & Bauer (2008), Funk & Dickson (2011), Gharib, Phillips & Mathew (2012), de Raadt (2012), Hamouda & Shaffer (2016)
  - Platform & typography standards: ProctorU Record+ Support Docs, Butterick's Practical Typography, Bringhurst's Elements of Typographic Style
  - Student experience: r/UIUC, r/UIUC_MCS, github.com/nwalters512/cs425-cheatsheet
---

# CS 425 Final Exam Cheat Sheet: Research & Design Blueprint

## Answer

Research across computer science education and cognitive psychology shows that a 2-sided US Letter crib sheet boosts **recall/comprehension accuracy and lowers test anxiety**, but fails on higher-order proof questions if packed with dense verbatim prose.

For the Fall 2026 CS 425 Final Exam (≥2/3 post-midterm, 210 minutes via ProctorU Record+, unmagnified legibility required), build a **3-column, 8pt high-x-height sans-serif typed sheet**, then actively hand-annotate weak spots during timed dry runs:

- **Side 1:** High-Proof Protocol Invariants & Formulas
- **Side 2:** Comparison Matrices, Conceptual Weeks 11–13, and an Algorithm-Twist Proof Checklist

---

## Findings

### 1. Official Fall 2026 Rules & ProctorU Constraints

- **Allowed format & legibility floor `[T1]`:** Students may bring **one US Letter (`8.5 × 11 in`) sheet, both sides, handwritten or printed**, with text *"large enough for an average person to read comfortably without magnification"* ([PiazzaInstructions.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/PiazzaInstructions.md#L48-L51)).
- **Exam weighting & time pressure `[T1]`:** The Coursera final runs **180 min + 30 min typing buffer (210 min total)**, is roughly **2× the length of the 75-minute midterm**, uses **MCQs + best $N-1$ of $N$ long-form questions**, and places **at least two-thirds of points on post-midterm material** (before applying $N-1/N$) ([PiazzaInstructions.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/PiazzaInstructions.md#L12-L45)).
- **Companion materials & calculator `[T1]`:** A few blank physical scratch sheets are allowed; Coursera students use ProctorU's built-in scientific calculator (no phones or external devices) ([PiazzaInstructions.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/PiazzaInstructions.md#L52-L56)).
- **ProctorU Record+ camera & behavior mechanics `[T2]`:** ProctorU enforces instructor-specified allowances (`support.proctoru.com`). During Record+ check-in, expect a 360° room/desk pan and to hold **both sides of the cheat sheet and every blank scratch page** up to the webcam; post-exam close-out may require showing scratch paper destruction (`support.proctoru.com`).
- **Avoiding automated flags `[T2]`:** Record+ flags sustained off-camera movement or repeatedly looking away to unpermitted areas; your face (chin to forehead) must stay in frame, and reading aloud/whispering is prohibited (`support.proctoru.com`).
  - **Design implication:** Keep the sheet flat directly in front of the keyboard/webcam line of sight, and make headers scannable in 1–2 seconds so you never squint, lean off-frame, or flip pages frantically.
- **Course week-numbering note `[T1]`:** `Syllabus.md` lists *Classical Distributed Algorithms* at Week 6 and the Midterm at Week 7, whereas the Coursera workspace folders place the Midterm at `Week6(midterm exam)` and *Snapshot / Multicast / Paxos* at `Week7` ([Syllabus.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Syllabus.md#L43-L57)). This blueprint uses the **workspace folder week numbers (`Weeks 7, 9–13`)** so a follow-up builder maps cleanly to local notes.

---

### 2. Cognitive & Empirical Research on Crib Sheets

| Mechanism / Finding | Primary Evidence | Practical Design Takeaway |
| --- | --- | --- |
| **Encoding vs. External Storage ("Crutch Effect")** | **Dickson & Bauer (2008)** (*Teaching of Psychology*, 35(2), 117–120) and **Funk & Dickson (2011)** (*Teaching of Psychology*) gave surprise pretests without crib cards before allowing them: students scored significantly lower without the card, proving that *passive* sheet-making creates a dependency crutch rather than deep learning `[T1]`. **Dorsel & Cundiff (1979)** (*J. Experimental Education*) found the same dependency drop `[T1]`. | Never copy-paste slides verbatim or print someone else's sheet unmodified. Force active synthesis (rewriting invariants into your own compressed tables) and test-drive the sheet on practice problems. |
| **Bloom's Taxonomy Ceiling (CS Exams)** | **Hamouda & Shaffer (2016)** (*Computer Science Education*, "Crib Sheets and Exam Performance in a Data Structures Course") found **no overall score boost** from merely bringing a sheet, a **significant boost on comprehension questions** when the exact topic was clearly mapped, and **no correlation on higher-order analysis/synthesis** `[T1]`. | Use the sheet to lock down comprehension/recall (MCQs, bounds, definitions, exact protocol rules), NOT to replace practicing proof techniques. For proofs, include **invariants + attack checklists**, not solved examples. |
| **Course-Aligned Spatial Map > Raw Density** | **de Raadt (2012)** (ACE 2012, "Student Created Cheat-Sheets in Examinations") showed higher average scores with self-created sheets (32.5 vs. 23.9 control), found **raw density alone did not predict higher marks**, and observed stronger engagement when sheets mirrored **logical course progression** with abstract blueprints rather than bulky verbatim dumps `[T1]`. | Order zones predictably by course/problem domain rather than packing random gaps; stop adding text once visual separation degrades. |
| **Anxiety Reduction & Performance Baseline** | **Gharib, Phillips & Mathew (2012)** (*Psychology Research*, 2(8); $n=396$) and **Erbe (2007)** (*College Teaching*, 55(3), 96–98; [DOI](https://doi.org/10.3200/CTCH.55.3.96-98)) found crib sheets reliably reduce test anxiety without harming retention; **Skidmore & Aagaard (2004)** (*J. Instructional Psychology*, 31(4), 304–313) reported higher mean exam scores with student-prepared aids `[T1]`. | Offload brittle rote facts (message complexities, quorum inequalities, timer parameters) onto the sheet to free working memory for multi-step reasoning. |
| **Tables & Diagrams Beat Prose for Lookup** | **Larkin & Simon (1987)** (*Cognitive Science*, "Why a Diagram is (Sometimes) Worth Ten Thousand Words") proved that 2D spatially indexed representations drastically reduce **search** time and speed up **recognition** compared to linear sentential prose `[T1]`. | Replace paragraphs with **comparison matrices, 3-line state-transition pseudocode, inequalities, and micro-diagrams** (e.g., 2PC/Paxos/CL message arcs). |
| **Worked Examples Tradeoff** | Cognitive Load Theory meta-analyses ($g \approx 0.48$ for worked examples during *skill acquisition*) show worked templates help novices learn patterns, while crib-sheet studies caution that copying full worked solutions verbatim onto an exam sheet wastes space and fails on novel twists `[T1]`. | Practice with worked examples *before* the exam; put only **1-line micro-traces** (e.g., Lamport tie-break rule or vector-clock merge formula) on the sheet itself. |

---

### 3. Layout, Typography & Visual Hierarchy Specs (8.5×11 Double-Sided)

Balancing UIUC's **"comfortable without magnification"** rule `[T1]` against CS 425's cumulative breadth requires print-grade typographic discipline:

- **Font size floor (`8pt` body / `7pt` minimum for tight table cells):** Print typography guidelines establish **8pt** as the practical floor for sustained unmagnified reading at 10–14 inches without squinting. Reserve **7pt** strictly for brief labels or compact matrix cells, and avoid **≤6pt** fine print that induces fatigue and risks failing an "average person comfortable reading" check `[T2]` (print legibility benchmarks; Butterick's *Practical Typography* recommends 10–12pt for standard prose at `practicaltypography.com` `[T2]`).
- **Typeface selection (high x-height sans-serif):** Choose a clean sans-serif with large x-height and open counters (e.g., **Inter, Helvetica, Arial, Source Sans 3, or Roboto**) `[T2]`. At 7.5–8.5pt, traditional serifs (Times New Roman, Garamond) have smaller x-heights and thin strokes that blur or clog under home printer ink spread. If serif math is used (LaTeX), pair sans-serif headings/tables or bump body size by +1pt `[T2]`.
- **Column architecture (3 columns on US Letter):** Bringhurst (*The Elements of Typographic Style*) and Butterick (*Practical Typography*) target **45–75 characters per line** for fast eye tracking (`practicaltypography.com`) `[T2]`. On an `8.5 × 11 in` sheet with `0.30–0.35 in` margins and `0.15–0.18 in` column gutters, **3 portrait columns** (~2.5 in each) yield ~50–60 CPL at 8pt sans-serif—fast vertical scanning with minimal horizontal eye travel. Butterick explicitly cautions against 4 columns on standard letter pages `[T2]`.
- **Leading & whitespace budget:** Pair large-x-height 8pt type with **115%–125% line height** (`9.2–10pt` leading), clear `0.15 in` gutters (or thin `0.5pt` vertical rules), and boxed/shaded section headers so columns never bleed horizontally `[T2]`.
- **Visual hierarchy & color discipline:** University learning centers (Harvard Bok Center, UNC Learning Center, UBC Academic Success) recommend strict chunking, boxed modules, bold/uppercase headers, and **2–3 semantic colors max** (e.g., dark header bars for topics, muted tint for matrices, red/amber callout tags for *"Trap / Breaks if..."* failure modes) `[T2]`.
- **Production method comparison:**
  - *Pure Typed (HTML/CSS-to-PDF or LaTeX):* Maximizes alignment, crispness on camera, dense comparison tables, and clean math; **risk:** passive copy-paste weakens encoding `[T1]`.
  - *Pure Handwritten:* Strongest natural encoding and spatial recall `[T1]`, zero copy-paste temptation; **risk:** slower to edit, harder to keep comparison matrices legible at 8pt equivalent.
  - *Hybrid (Recommended):* Author and compress the content yourself in a **3-column typed layout (HTML/CSS or LaTeX)** for maximum scan speed and camera legibility, then **hand-highlight and ink-annotate personal traps/mnemonics** after a timed practice dry run `[T1][T2]`.

---

### 4. CS 425-Specific High-Lookup Items vs. Low-ROI Space Wasters

Combining `PiazzaInstructions.md` (`[T1]`), `ProvidedPracticeQuestions.md` (`[T1]` (corrected 2026-12-11: was `[T3]`; source T1, PiazzaInstructions.md `@531` & ProvidedPracticeQuestions.md, `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed Systems - CS425/Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md`)), `Syllabus.md` (`[T1]`), and UIUC student reports (`r/UIUC`, `r/UIUC_MCS`, `github.com/nwalters512/cs425-cheatsheet` `[Secondary / Student Testimony]`):

- **What CS 425 exams actually test `[T1][Secondary / Student Testimony]`:** (corrected 2026-12-11: was `[T3][Secondary / Student Testimony]`; source T1, ProvidedPracticeQuestions.md, `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed Systems - CS425/Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md`)
  1. **"Algorithm Twist" Proofs / Counter-Examples (Long-Form Core):** Every single question in [ProvidedPracticeQuestions.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/ProvidedPracticeQuestions.md#L5-L60) mutates a canonical protocol (*Ricart-Agrawala using current clock $T_i$*, *limited-greedy 2PL re-acquiring a released lock*, *quorum 2PC vs. Raft/Paxos*, *Lazy-Forwarding Chandy-Lamport*) and asks you to prove or give a counter-example for **safety, liveness, serial equivalence, deadlock, or causal ordering**.
  2. **Rapid-Fire Quantitative & Conceptual MCQs** (`r/UIUC_MCS`, `r/UIUC` `[Secondary / Student Testimony]`):
     - *Message/time complexity bounds:* Ricart-Agrawala, Maekawa, Bully, Ring, Gossip, Chord.
     - *Exact protocol state & rules:* Paxos Phase 1/2, Raft term/log matching, ISIS total order, 2PL vs. OCC vs. Timestamp Ordering, Storm/Pregel/DRF, NFS/AFS/HDFS, DSM consistency models, Kerberos/TLS.
     - *Trade-off comparisons* across mechanisms and workloads.
  3. **Post-Midterm Dominance with Cumulative Ties:** ≥2/3 of points come from Weeks 7, 9–13, while pre-midterm concepts (Lamport/Vector clocks, quorums $R+W>N$, CAP/eventual consistency, Chord/Gossip formulas) frequently reappear as building blocks inside post-midterm proofs and MCQs `[T1][Secondary / Student Testimony]`.
- **High-Lookup Winners (Earn Prime Space):**
  - Exact protocol **invariants, preconditions, and 4-line state transitions** (so you immediately spot what breaks under a twist).
  - **Complexity & property comparison tables** (Mutual Exclusion, Leader Election, Multicast, Concurrency Control, Replication, DFS, DSM consistency).
  - **Formulas & thresholds** that are easy to flip under pressure (quorum rules, Maekawa $\sqrt{N}$, Paxos/Raft majority $\lfloor N/2 \rfloor + 1$, power-law exponent, DRF dominant share, Gossip $O(\log N)$ / SWIM $T_{fail}$, Chord $O(\log N)$ finger formula $(n + 2^{i-1}) \bmod 2^m$).
- **Low-ROI Space Wasters (Cut First):**
  - Verbatim lecture slide paragraphs or storytelling/background history (e.g., cloud pricing anecdotes, interview guest quotes, full outage timelines beyond the 3–4 headline root-cause lessons) `[Secondary / Student Testimony]`.
  - Concepts you already know cold (basic MapReduce map/shuffle/reduce definitions, basic CIA triad acronyms, obvious terminology) `[T2]`.
  - Full worked-out homework solutions—exam questions mutate the assumptions, so copied solutions waste space and invite wrong pattern-matching `[T1]` (corrected 2026-12-11: was `[T1][T3]`; source T1, ProvidedPracticeQuestions.md, `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed Systems - CS425/Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md`).

---

## Recommendation: Front/Back Zone-by-Zone Blueprint

### Production Method & Formatting Spec

- **Method:** **Hybrid Typed + Hand-Annotated.** Generate a clean 2-page PDF via **HTML/CSS (`@page { size: letter; }`) or LaTeX (`multicol` + `geometry`)** that *you* condense from scratch (never raw-printed from a third-party repo). Print it, take a timed dry run against [ProvidedPracticeQuestions.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/ProvidedPracticeQuestions.md) + HW3/HW4, then hand-highlight hot spots and add 3–5 colored ink callouts for personal blind spots.
- **Exact Page Geometry (US Letter `8.5 × 11 in`, Portrait, 2-Sided):**
  - **Margins:** `0.30 in` all sides (printable width `7.90 in`, height `10.40 in` — safe for standard printers and clean camera borders).
  - **Columns:** **3 equal columns** (`2.53 in` wide) with **`0.15 in` gutters** and a subtle `0.5pt` `#CBD5E1` vertical divider rule.
  - **Typography:**
    - *Typeface:* High-x-height sans-serif (**Inter, Helvetica, or Source Sans 3**)
    - *Body:* **`8pt`** (`9.5pt` leading / `1.19` line-height)
    - *Compact table cells:* **`7.2–7.5pt`**
    - *Section headers:* **`8.5–9pt` Bold** with dark/tinted full-width column bar
    - *Inline math/formulas:* Clear monospace or clean math glyphs at `8pt`
  - **Visual Anchors (3-Color Ceiling):** Slate/Navy (`#1E293B`) for topic headers, Soft Tint (`#F1F5F9`) for alternating table rows, Crimson/Amber (`#B91C1C`) exclusively for **`TRAP:` / `BREAKS IF:`** one-liners.
  - **Core Tradeoff Managed:** **Density vs. Lookup Speed.** Target ~75–85% ink coverage with crisp whitespace between boxes—never shrink below `7pt` to squeeze marginal trivia. Every second saved scanning buys time for the $N-1$ long-form proofs.

---

### Side 1 (Front): High-Proof Protocol Invariants & Formula Core

*Purpose: Fast lookup for the highest-weight post-midterm algorithms (Weeks 7, 9, 10) plus essential pre-midterm mathematical primitives (Weeks 2–5).*

#### Col 1: Week 7 — Global State, Multicast & Consensus

- **Must-Have:**
  - **Chandy-Lamport Snapshot:** Marker receipt rules (1st vs. subsequent), channel recording interval, **FIFO assumption**, consistent cut definition ($e' \in C \land e \to e' \implies e \in C$).
  - **Multicast Ordering:** FIFO, Causal (vector-clock delivery condition: $V_j[j] = V_i[j]+1$ and $\forall k \neq j, V_j[k] \le V_i[k]$), Total (**ISIS** 3-step proposed/agreed priority + delivery queue), R-multicast.
  - **FLP & Paxos:** FLP impossibility exact assumptions (async, 1 crash, deterministic); Paxos Phase 1 (Prepare/Promise) & Phase 2 (Accept/Accepted) safety invariant (adopt highest-numbered accepted value), majority quorum overlap, livelock risk.
- **High-ROI:**
  - Reliable vs. Basic multicast failure difference; livelock-avoidance note in Paxos (randomized backoff / stable leader).
- **Cut-First:**
  - Full Paxos multi-round message walkthroughs; history of FLP proof mechanics (bivalent/univalent configurations unless personally weak).

#### Col 2: Week 9 — Leader Election, Raft & Mutual Exclusion

- **Must-Have:**
  - **Leader Election:** Ring vs. Bully steps, message complexities (best/worst $O(N)$ vs. $O(N^2)$), failure behavior; ZooKeeper/Chubby high-level roles (ephemeral sequential znodes, herd effect fix).
  - **Raft:** Leader election (terms, randomized timeouts, up-to-date log rule: higher last term or equal term & longer log), log replication (`prevLogIndex`/`prevLogTerm`), **Commitment Rule** (only commit entries from *current* term once replicated on majority; older entries committed indirectly).
  - **Mutual Exclusion:** Central, Ring, **Ricart-Agrawala** (exact request-timestamp deferral rule `(T_req, i) < (T_j, j)`, $2(N-1)$ msgs, sync delay 1), **Maekawa** ($K = \sqrt{N}$ voting sets, pairwise intersection, deadlock possibility!).
- **High-ROI:**
  - Micro-table comparing all 4 Mutex protocols across *Bandwidth (enter/exit)*, *Client Delay*, *Sync Delay*, and *Deadlock/Failure Tolerance*.
- **Cut-First:**
  - Raft figure-8 narrative prose (compress to 1-line rule above); Chubby API method names.

#### Col 3: Week 10 (Concurrency & Replication) + Pre-Midterm Primitives

- **Must-Have:**
  - **Concurrency Control:** Serial equivalence (conflicting ops: R-W, W-R, W-W); **2PL vs. Strict 2PL** (growing/shrinking phases, cascading aborts, deadlock); **Timestamp Ordering** (read/write TS rules, abort conditions); **OCC** (3 phases + backward/forward validation rules); Deadlock wait-for graph & phantom deadlock.
  - **Replication & 2PC:** **2PC** (Phase 1 Vote, Phase 2 Commit/Abort, **unanimous** requirement, blocking window when coordinator crashes after YES votes); Active vs. Passive replication; **Why Quorum works in Raft/Paxos (identical replicas) vs. fails in 2PC (independent sharded partitions)**.
  - **Pre-Midterm Formula Core (Weeks 2–5):** Lamport & Vector clock update/comparison rules; Cassandra/Dynamo quorums ($W+R>N$, $W>N/2$, CAP); Chord finger $(n+2^{i-1}) \bmod 2^m$ & $O(\log N)$ hops; Gossip/SWIM $O(\log N)$ dissemination, false-positive/detection-time bounds; MapReduce combiner/shuffle basics.
- **High-ROI:**
  - Strict 2PL vs. 2PL vs. TSO vs. OCC 4-row mini-matrix (deadlock? cascading abort? starvation?).
- **Cut-First:**
  - Cassandra SSTable/memtable compaction prose; Gnutella message-type trivia; basic cloud CAPEX/OPEX definitions.

---

### Side 2 (Back): Comparison Matrices, Conceptual Weeks (11–13) & Proof Attack Checklist

*Purpose: High-speed MCQ lookup for the broad conceptual tail (Weeks 11–13) plus a dedicated structured scaffold for the long-form "Algorithm Twist" questions.*

#### Col 1: Week 11 — Stream, Graph, Networks & Scheduling

- **Must-Have:**
  - **Stream Processing (Storm):** Spouts, Bolts, Tuples, Stream Groupings (Shuffle, Fields, All, Global), Acking/XOR-tree at-least-once guarantee, Nimbus/Supervisor.
  - **Graph Processing (Pregel):** BSP model (Supersteps, barriers, vertex-centric `Compute()`, `VoteToHalt()`, combiners/aggregators), PageRank & SSSP patterns.
  - **Structure of Networks:** Power-law degree distribution ($P(k) \propto k^{-\alpha}$), Preferential Attachment, Small-World (Watts-Strogatz: high clustering + short path length), attack vs. random-failure resilience.
  - **Scheduling:** Hadoop **Fair** vs. **Capacity** schedulers; **Dominant Resource Fairness (DRF)** formula (compute dominant share $\max_r (u_{i,r}/C_r)$, always allocate to user with lowest dominant share; Sharing Incentive, Strategy-Proofness, Envy-Freeness, Pareto Efficiency).
- **High-ROI:**
  - 2-line worked DRF micro-calculation (e.g., 2 users, CPU/RAM demands) so you never invert numerator/denominator under pressure.
- **Cut-First:**
  - Storm demo UI/CLI syntax; Spark Streaming optional-reading internals; historical social-network anecdotes.

#### Col 2: Week 12 & Week 13 — DFS, DSM, Sensors, Security & Outages

- **Must-Have:**
  - **DFS Comparison Matrix (Week 12):** **NFS** (stateless v3, client caching/attribute timeout, close-to-open) vs. **AFS** (stateful callbacks, whole-file caching, session semantics) vs. **HDFS/GFS** (write-once-read-many, large 64/128MB blocks, NameNode + DataNodes, 3× rack-aware replication, lease/heartbeat).
  - **DSM & Memory Consistency (Week 12):** **IVY** invalidate/write-update protocol & dynamic distributed manager; Consistency hierarchy (**Strict > Linearizable > Sequential > Causal > Eventual / Release / Entry** — 1-line distinguishing rule for each).
  - **Sensor Networks (Week 12):** Energy bottleneck (radio tx >> CPU), Directed Diffusion, TAG/in-network aggregation, duty cycling.
  - **Security & Outages (Week 13):** Symmetric vs. Asymmetric crypto, MAC/Hash/Digital Signature (who signs/encrypts with which key!), **TLS/SSL handshake**, **Kerberos** (AS/TGS/Ticket flow), replay/MITM/DDoS defenses; **Datacenter Outage Studies** (top failure causes: misconfiguration, network/DNS/power, retry storms, correlated failures, MTTR/MTTF availability $= \text{MTTF}/(\text{MTTF}+\text{MTTR})$).
- **High-ROI:**
  - Micro-table: *Which key encrypts/signs for Confidentiality vs. Authentication/Integrity?* (high-frequency MCQ trap).
- **Cut-First:**
  - Individual company outage dates/narratives; deep hardware radio specs in sensor networks; interview guest bios.

#### Col 3: Master Comparison Matrices + "Algorithm Twist" Proof Checklist

- **Must-Have:**
  - **"Algorithm Twist" Proof & Counter-Example Playbook** (directly targeting `ProvidedPracticeQuestions.md` Q1–Q4):
    1. *Identify the mutated invariant* (e.g., timestamp source, lock re-acquisition, quorum vs. unanimity, deferred marker).
    2. *Test **Safety** first:* Try a minimal 2–3 process / 2-transaction counter-example (can two processes enter CS? create a cycle in serialization graph? commit on one shard while another aborts? record `recv(m)` without `send(m)`?).
    3. *Test **Liveness** next:* Can processes starve, deadlock (circular wait), or block forever waiting for a message/marker that never fires?
    4. *Check **Ordering / Assumptions**:* Does the twist break FIFO, causal delivery, or tolerate crashes/network partitions?
    5. *State assumptions explicitly* (no failures, reliable FIFO channels, async vs. sync).
  - **Cross-Course Protocol Failure/Guarantee Quick-Lookup Matrix:** One compact table summarizing *Assumption (Sync/Async)*, *Fault Model (Crash/Byzantine)*, *Quorum/Threshold*, and *Blocking?* across CL, ISIS, Paxos, Raft, RA, Maekawa, 2PL, 2PC.
- **High-ROI:**
  - Top 5 "Classic Exam Traps" box in red ink (e.g., *Maekawa can deadlock; 2PC is blocking & needs ALL votes; Raft cannot directly commit old-term entries by counting replicas; Chandy-Lamport requires FIFO channels; Strict 2PL prevents cascading aborts but NOT deadlocks*).
- **Cut-First:**
  - Any redundant definitions already covered on Side 1; decorative spacing that pushes Side 2 onto a 3rd page.

---

## Ruled out

- **Micro-typography (`4pt–6pt`) or 4-column cramming:** Violates the explicit Fall 2026 *"comfortable without magnification"* policy `[T1]`, triggers print legibility failure `[T2]`, and increases visual search friction under a 210-minute clock `[T1]`.
- **Single-column or prose-heavy narrative sheets:** Exceeds the 45–75 CPL tracking range `[T2]` and forfeits the spatial-indexing search advantage of tables/diagrams over prose (Larkin & Simon 1987 `[T1]`).
- **Printing a third-party GitHub sheet (`nwalters512/cs425-cheatsheet`) verbatim:** Bypassing synthesis triggers the Dickson & Bauer (2008) / Funk & Dickson (2011) dependency crutch `[T1]`, leaves you unfamiliar with zone locations, and often mismatches Fall 2026 post-midterm emphases (e.g., Raft/DRF/outage studies) `[Secondary / Student Testimony]`.
- **Copying full worked homework/practice solutions:** Consumes huge real estate and fails when the exam twists one assumption (Hamouda & Shaffer 2016 `[T1]`; `ProvidedPracticeQuestions.md` `[T1]` (corrected 2026-12-11: was `[T3]`; source T1, ProvidedPracticeQuestions.md, `/Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed Systems - CS425/Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md`)).
- **Sources checked that added no actionable value:** Generic commercial AI cheat-sheet builder landing pages (`cheat-sheet-ai.com`, `trycramd.com`) and broad `site:` search summaries that merely restated basic syllabus policies without empirical or CS 425-specific data.

---

## Open questions

1. **Toolchain preference:** Do you want the follow-up build generated as **HTML/CSS-to-PDF** (fastest exact 3-column grid, pixel-accurate 8pt Inter/Helvetica, clean CSS tables) or **LaTeX** (native math typesetting if you prefer editing `.tex`), or do you want a **structured outline to handwrite**?
2. **Personal weak spots to promote:** Which specific subtopics (e.g., Paxos Phase 1/2 edge cases, OCC validation inequalities, DRF math, Kerberos ticket hops, or pre-midterm Chord/Vector Clocks) trip you up most and should be promoted from *High-ROI* into enlarged boxes with a 2-line micro-trace?
3. **Color printer vs. B&W + highlighters:** If printing monochrome, replace crimson/slate color accents with bold border styles (`solid` vs. `dashed`), grayscale header fills, and 2 physical highlighters during your dry run.
4. **Midterm cheat sheet reuse:** If you already built a strong Weeks 1–5 Midterm sheet, you can cannibalize only its top ~10% formulas into Side 1 Column 3 rather than re-deriving pre-midterm primitives from scratch.
