---
question: "What is the exact official shape, logistics, grading structure, topic weighting, question anatomy, and ProctorU time-budgeting strategy for the UIUC CS 425 (Fall 2026) Final Exam for a Coursera (ProctorU Record+) MCS-DS student?"
researched: 2026-12-11
confidence: confident
versions:
  - "Fall 2026 Syllabus (Syllabus.md)"
  - "Fall 2026 Final Exam Piazza Instructions (Week15/Final Exam/PiazzaInstructions.md)"
  - "Fall 2026 Provided Final Exam Practice Questions / @531 (Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md)"
  - "CS 425 Practice Midterm & Solutions (Week15/Final Exam/MidtermPractice/: Page1PM–Page6PM.png, MultipleChoiceQuestionsFromPracticeExam.md, ChordRoutingQ.md, MapReduceQ.md, WhatIfQs.md, LamportVectorTimestamps/TypedAnswers.md)"
  - "Fall 2026 Homework 4 (Week12/Homework4/Instructions.md)"
  - "Coursera Part 2 Final Quiz Notes (Week13/Gen/FinalQuizNotes.md)"
---

# CS 425 (Fall 2026) Final Exam Shape & Execution Guide — Coursera (ProctorU Record+)

## Exam Snapshot

The CS 425 Fall 2026 Final Exam is a **required, cumulative, closed-book written exam** (one cheat sheet allowed) proctored via **ProctorU Record+** for Coursera MCS-DS students `[T1: PiazzaInstructions.md, Syllabus.md]`.

It is designed to be **~2× the length of the 75-minute midterm** and is graded as **MCQ score + best $(N - 1)/N$ long-form questions**, with **at least two-thirds ($\ge 66.7\%$) of exam points drawn from post-midterm material** before applying the $(N-1)/N$ drop rule `[T1: PiazzaInstructions.md]`.

### Quick-Reference Logistics & Policies (Coursera / ProctorU Record+)

| Dimension | Official Policy / Detail | Source |
| --- | --- | --- |
| **Exam Window** | **Dec 11, 9:00 AM – Dec 13, 11:59 PM US Central Time** (weekend only) | `[T1: PiazzaInstructions.md]` |
| **Latest Start Time** | **No later than 8:29 PM CT on Dec 13** to receive the full 210 min (must finish by 11:59 PM CT; allow extra lead time for ProctorU check-in) | `[T1: PiazzaInstructions.md]` |
| **Platform** | **ProctorU Record+** (same setup and FAQs as midterm; refresh Piazza `@239` & `@338`) | `[T1: PiazzaInstructions.md]` |
| **Time Limit** | **210 minutes total** = 180 min base exam + 30 min typing buffer (starts when you begin) | `[T1: PiazzaInstructions.md]` |
| **Cheat Sheet** | **1 US letter-size sheet, both sides**, handwritten or printed; text must be comfortably readable by an average person without magnification | `[T1: PiazzaInstructions.md]` |
| **Scratch Paper** | A few sheets of **physical blank paper** allowed; expect ProctorU to ask you to show both cheat sheet and blank scratch sheets to the camera at check-in | `[T1: PiazzaInstructions.md]` |
| **Calculator & Devices** | **ProctorU built-in scientific calculator** provided; **no cellphones or other devices** | `[T1: PiazzaInstructions.md]` |
| **Separate Coursera Quizzes** | Written Final Exam is **separate** from the Coursera Part 1 and Part 2 Final Quizzes (30 Qs each, 2 attempts each), which are **also required** | `[T1: PiazzaInstructions.md, Syllabus.md]` |
| **Piazza During Window** | Set to **private** Dec 11–13; only private posts allowed (staff prioritizes urgent exam issues) | `[T1: PiazzaInstructions.md]` |
| **Grading Rule (`@495`)** | **MCQ score + best $(N - 1)$ out of $N$ long-form questions** (sufficient time provided to attempt MCQs and all $N$ long-form questions) | `[T1: PiazzaInstructions.md]` |
| **Practice Final** | **No practice final released**; format mirrors the midterm; in-class practice questions from the last two lectures are in `@531` (`ProvidedPracticeQuestions.md`) | `[T1: PiazzaInstructions.md]` |
| **Post-Exam Policy** | **No exam discussion** allowed; **no final exam grades, no solutions, and no regrades** released (staff double-checks totals); official course grade posted on Enterprise; MCS-DS curved separately from on-campus | `[T1: PiazzaInstructions.md, Syllabus.md]` |

---

## Structure, Grading & Coverage Breakdown

### 1. Internal Exam Shape & Scaling from Midterm

- **Length & Pacing Ratio:** The base exam runs **180 minutes** (2.4× the 75-minute midterm) while exam length is explicitly **about 2× the midterm** `[T1: PiazzaInstructions.md]`. Coursera students also get a **30-minute typing buffer** (210 minutes total) `[T1: PiazzaInstructions.md]`.
- **Midterm Structural Baseline (from Official Practice Midterm):**
  - **Section 1 — Short Multiple Choice:** `10 × 2 pts = 20 pts` (single best answer, no justification, no partial credit) `[T1: MidtermPractice/MultipleChoicePracticeExam/Page1PM.png]`.
  - **Sections 2–5 — Long-Form:** `4 questions × 20 pts = 80 pts` (Timestamps `10+10`, Chord Routing `4+8+8`, MapReduce `20`, What-Ifs `5×4`) `[T1: Page3PM.png–Page6PM.png]`.
  - **Implied Final Exam Scale (~2× baseline, unconfirmed exact counts):** Expect roughly **~20 MCQs** and **$N \approx 6\text{–}8$ long-form questions**, where your lowest long-form question is dropped under the best $(N-1)/N$ rule `[T1: PiazzaInstructions.md, Page1PM.png–Page6PM.png]`.
- **Cumulative Coverage Weighting:**
  - **Post-Midterm:** **$\ge 2/3$ ($\ge 66.7\%$)** of total exam points *before* applying the $(N-1)/N$ drop rule `[T1: PiazzaInstructions.md]`.
  - **Pre-Midterm:** **$\le 1/3$ ($\le 33.3\%$)** of total exam points *before* applying the $(N-1)/N$ drop rule `[T1: PiazzaInstructions.md]`.

### 2. Course Grade Weight (DS4 vs. DS3)

The Final Exam is worth **50 points** (twice the 25-point Midterm) and is the single largest graded assessment in the course for both tracks `[T1: Syllabus.md]`.

| Course Component | DS3 Points (3 cr, no MPs) | DS3 % of Grade | DS4 Points (4 cr, with MPs) | DS4 % of Grade |
| --- | --- | --- | --- | --- |
| **Final Exam** | **50 pts** | **32.95%** | **50 pts** | **25.41%** |
| Midterm Exam | 25 pts | 16.47% | 25 pts | 12.71% |
| *Exams Subtotal* | *75 pts* | *49.42%* | *75 pts* | *38.12%* |
| Programming Assignments (2 MPs) | n/a | n/a | 45 pts (`2 × 22.5`) | 22.87% |
| Weekly Quizzes (127 Qs, pass/fail ≥70%) | 31.75 pts (`0.25/Q`) | 20.92% | 31.75 pts (`0.25/Q`) | 16.14% |
| Homework (best 3 of 4 × 10 pts) | 30 pts | 19.77% | 30 pts | 15.25% |
| Coursera Final Quizzes (Part 1 + Part 2, 60 Qs) | 15 pts (`0.25/Q`) | 9.89% | 15 pts (`0.25/Q`) | 7.62% |
| **Total** | **151.75 pts** | **100%** | **196.75 pts** | **100%** |

> **Grading notes `[T1: Syllabus.md]`:** Coursera displays raw unscaled points (e.g., 90 pts/MP) that are scaled down to the table above. Final grades are curved **separately for MCS-DS students** (not against on-campus students) and posted officially in Enterprise (`apps.uillinois.edu/selfservice/`).

### 3. Pre-Midterm vs. Post-Midterm Topic Map (Syllabus vs. Repo Folder Nuance)

> **Critical Numbering Nuance:** In `Syllabus.md`, **Week 6** is *Classical Distributed Algorithms* (Global Snapshots, Multicast, FLP Impossibility, Paxos) and **Week 7** is the Midterm, which explicitly **"covers syllabus weeks 1-5"** `[T1: Syllabus.md]`. In this repo's folder tree, however, the midterm sits in `Week6(midterm exam)/` while Snapshots, Multicast, and Paxos sit in `Week7/`.
>
> **Do not misclassify Snapshots, Multicast, FLP, or Paxos as pre-midterm.** They belong to **MOOC Part 1's final week**, were **excluded from the midterm**, and are **high-yield post-midterm material** (confirmed by Chandy-Lamport appearing in `ProvidedPracticeQuestions.md` Q4) `[T1: Syllabus.md, ProvidedPracticeQuestions.md]`.

#### Pre-Midterm Coverage ($\le 1/3$ of points — Syllabus Weeks 1–5 / Repo `Week1`–`Week5`)

| Syllabus Week | Repo Folder | Topics & Core Concepts | Source |
| --- | --- | --- | --- |
| **Week 1** | `Week1/` | Course Orientation, Basic CS Fundamentals | `[T1: Syllabus.md]` |
| **Week 2** | `Week2/` | Intro to Clouds, Clouds Are Distributed Systems (PUE, synchronous vs. asynchronous models), MapReduce / Hadoop / YARN (AM/RM/NM, HDFS vs. local disk, locality scheduling) | `[T1: Syllabus.md, MultipleChoiceQuestionsFromPracticeExam.md, MapReduceQ.md]` |
| **Week 3** | `Week3/` | Gossip (push vs. pull, dissemination, heartbeating, $T_{gossip}/T_{fail}/T_{cleanup}$), Membership & Failure Detectors (SWIM, completeness/accuracy), Grids | `[T1: Syllabus.md, WhatIfQs.md, MultipleChoiceQuestionsFromPracticeExam.md]` |
| **Week 4** | `Week4/` | P2P Systems: Gnutella, BitTorrent (local rarest-first), Chord DHT (ring, successors, finger tables, $O(\log N)$ routing), Kelips (affinity groups, $O(1)$ lookup vs. memory) | `[T1: Syllabus.md, ChordRoutingQ.md, WhatIfQs.md, MultipleChoiceQuestionsFromPracticeExam.md]` |
| **Week 5** | `Week5/` | Key-Value / NoSQL Stores (Cassandra, Dynamo, HBase, CAP theorem, QUORUM $R+W>N$, Bloom filters/SSTables), Time & Ordering (Lamport timestamps, Vector timestamps, happens-before/concurrency) | `[T1: Syllabus.md, LamportVectorTimestamps/TypedAnswers.md, MultipleChoiceQuestionsFromPracticeExam.md, WhatIfQs.md]` |

#### Post-Midterm Coverage ($\ge 2/3$ of points — Syllabus Week 6 & Weeks 9–13 / Repo `Week7`, `Week9`–`Week13`)

| Syllabus Week | Repo Folder | Topics & Core Concepts | Source |
| --- | --- | --- | --- |
| **Week 6** *(Part 1 finale)* | `Week7/` | **Classical Distributed Algorithms I:** Global Snapshots (Chandy-Lamport, consistent cuts), Multicast (FIFO/Causal/Total, ISIS), Consensus & FLP Impossibility, Paxos | `[T1: Syllabus.md, ProvidedPracticeQuestions.md]` |
| *(Week 8)* | `Week8/` | *HW 3 week (no new lecture unit)* | `[T1: Syllabus.md]` |
| **Week 9** *(Part 2 begins)* | `Week9/` | **Classical Distributed Algorithms II:** Leader Election (Ring / Chang–Roberts, Bully, Chubby master leases, ZooKeeper / ZAB), **Raft** (`Week9/Lesson 2/RaftNotes.md`, referenced in Q3), Mutual Exclusion (Ricart-Agrawala, Maekawa voting sets) | `[T1: Syllabus.md, ProvidedPracticeQuestions.md, HW4/Instructions.md, FinalQuizNotes.md]` |
| **Week 10** | `Week10/` | **Concurrency Control & Replication Control:**<br>• *Transactions & Locks:* ACID, serial equivalence / conflict serializability, 2PL & strict 2PL, read-write locks & lock promotion, deadlocks & wait-for graphs, OCC with Timestamp Ordering<br>• *RPC:* RPC/marshalling/endianness (Ch. 4.3, Ch. 5)<br>• *Replication & Commit:* Two-Phase Commit (2PC), linearizability vs. sequential consistency, Riak vector-clock siblings vs. Cassandra LWW, replica availability ($N$-nines) | `[T1: Syllabus.md, ProvidedPracticeQuestions.md, HW4/Instructions.md, FinalQuizNotes.md]` |
| **Week 11** | `Week11/` | **Big Data Processing, Networks & Scheduling:**<br>• Stream Processing (Apache Storm DAGs)<br>• Distributed Graph Processing (Pregel, Gather-Apply-Scatter)<br>• Structure of Networks (Watts–Strogatz small-world, power-law / scale-free log-log plots)<br>• Scheduling (Dominant Resource Fairness [DRF]; HW4 P9 also touches distributed ML/pipeline parallelism) | `[T1: Syllabus.md, HW4/Instructions.md, FinalQuizNotes.md]` |
| **Week 12** | `Week12/` | **Storage, Memory & IoT:**<br>• Distributed File Systems (NFSv3 client/server caching, freshness TTL & write-through vs. delayed writes, AFS whole-file caching, hard links & inode ref counts)<br>• Distributed Shared Memory (DSM invalidate vs. update, ownership, thrashing)<br>• Sensor Networks (spanning-tree in-network aggregation: `sum` & `count`) | `[T1: Syllabus.md, HW4/Instructions.md, FinalQuizNotes.md]` |
| **Week 13** | `Week13/` | **Security & Operations:** CIA triad (policies vs. mechanisms; leakage, tampering, DDoS), digital signatures (hash + sender's private key), public-private key layering, Datacenter Outage Studies | `[T1: Syllabus.md, FinalQuizNotes.md]` |

---

## Question Anatomy (Inferred from MidtermPractice, HW4 & ProvidedPracticeQuestions)

### 1. Multiple-Choice Question (MCQ) Patterns

On the official Practice Midterm, MCQs carried **2 points each**, used **single-best-answer** format (*"select the ONE BEST answer... No justification required. No partial credit"*), and tested rapid precision rather than long algebra `[T1: Page1PM.png]`.

> *Note:* Coursera Final Quizzes also include explicit `(MULTIPLE ANSWERS)` items `[T1: FinalQuizNotes.md Q6, Q22, Q26, Q28, Q29]`. Check each Final Exam stem carefully, though written exams historically default to single-best-answer.

| MCQ Archetype | Recurring Mechanics & Traps | Concrete T1 Examples |
| --- | --- | --- |
| **1. Definitions, Policies & Taxonomy** | Crisp distinctions between models, roles, or guarantees. Watch for `"None of the above"`, `"Both above statements are true"`, and **`"NOT true"`** inversions. | • Async vs. sync assumptions (`Page1PM Q1`)<br>• Hadoop AM/RM/NM & HDFS I/O (`Page2PM Q6, Q8`)<br>• CAP AP vs. CP (`Page2PM Q9`)<br>• CIA policy vs. mechanism (`FinalQuizNotes Q7–Q8`)<br>• ZooKeeper + FLP `"NOT true"` trap (`FinalQuizNotes Q10`) |
| **2. Quick Formula / Quantitative Calculation** | 1–3 step math meant for the built-in calculator. Easy traps: flipping numerator/denominator, forgetting `N - 2` vs. `N - 1`, or misreading lowest-ID vs. highest-ID priority. | • PUE = Total / IT (`Page1PM Q3`)<br>• 5-nines replicas $1-(1-p)^k \ge 0.99999$ (`FinalQuizNotes Q17`)<br>• Bully best-case $N-2$ with lowest-ID leader (`Q11`)<br>• Chang–Roberts Ring $2N + d$ (`Q12`)<br>• Hard-link ref count `1 + 2 - 1 = 2` (`Q5`)<br>• NFS freshness $(T - T_c) < t$ & $T_{m,\text{client}} = T_{m,\text{server}}$ (`Q24`) |
| **3. Short Scenario / Trace Classification** | Apply an algorithm's rule to a tiny 3–5 node instance without writing a full trace. | • MapReduce rack-local vs. off-rack (`Page1PM Q2`)<br>• BitTorrent local rarest-first (`Q4`)<br>• Vector clock concurrency (`Page2PM Q5`, `FinalQuizNotes Q18`) vs. LWW (`Q19`)<br>• Ricart-Agrawala lowest `(TS, PID)` (`Q14`) & Maekawa overlap safety vs. deadlock (`Q13`)<br>• Serial equivalence of 2–3 txns (`Q15–Q16`) & 2PC crash-after-Yes (`Q20`)<br>• Big/little-endian RPC (`Q23`) & DSM read request (`Q25`) |
| **4. Design Tradeoffs & Scaling Behavior** | Compare two mechanisms under a specific workload or regime. | • Gossip push vs. pull after 50% infected (`Page2PM Q10`)<br>• Cassandra QUORUM read-after-write for same vs. any client (`Q7`)<br>• Watts–Strogatz path length vs. clustering drop rates (`FinalQuizNotes Q6`) & power-law log-log vs. semi-log (`Q28`)<br>• DSM update vs. invalidate (`Q26`) & AFS whole-file vs. NFS block (`Q29`)<br>• Sensor tree `(sum, count)` (`Q27`) & public/private key order (`Q9, Q30`) |

### 2. Long-Form Question Patterns

#### Pattern A — The Post-Midterm Signature: *"Modified / AI-Generated Protocol → Prove or Counter-Example"*

**Every single one (4/4)** of the official final-lecture practice questions (`ProvidedPracticeQuestions.md`) and **4 of 10** problems in Homework 4 (`HW4/Instructions.md` P1, P3, P4, P5) share an unmistakable signature `[T1: ProvidedPracticeQuestions.md, HW4/Instructions.md]`:

1. **Setup:** Take a canonical distributed protocol and alter **one seemingly small rule** (often framed as *"AI-generated code"* or a named variant like *"limited-greedy 2PL"* or *"Lazy-Forwarding CL"*).
2. **Sub-Questions:** Ask 1–3 binary property questions across:
   - **Safety:** mutual exclusion, consistent cut, serial equivalence, linearizability
   - **Liveness:** termination, deadlock-freedom, starvation-freedom
   - **Ordering:** causal ordering
   - **Cross-Protocol Comparison:** e.g., *why quorum commit works in Raft/Paxos but fails in 2PC*
3. **Deliverable:** *"Provide a proof or counter-example for each. State any assumptions that you make."*

| Source | Canonical Protocol | Subtle Modification Tested | Properties Demanded |
| --- | --- | --- | --- |
| `ProvidedPracticeQuestions Q1` | Ricart-Agrawala | Compare current Lamport clock $T_i$ instead of request timestamp | Safety, Liveness, Causal Ordering |
| `ProvidedPracticeQuestions Q2` | Two-Phase Locking (2PL) | "Limited-greedy" 2PL: may re-acquire at most 1 already-released lock in shrinking phase | Serial Equivalence, Deadlock |
| `ProvidedPracticeQuestions Q3` | Two-Phase Commit (2PC) | Coordinator commits on **quorum** of "Yes" votes instead of unanimous "Yes" | Correctness + counter-example + contrast vs. **Raft/Paxos** |
| `ProvidedPracticeQuestions Q4` | Chandy-Lamport Snapshot | "Lazy-Forwarding" CL: delay outgoing `Marker` until next application message | Safety (consistent cut if terminates), Liveness (termination) |
| `HW4 P1` | Maekawa Mutual Exclusion | Request voting-set members sequentially in lexicographical ID order | Safety, Deadlock-freedom, Starvation-freedom |
| `HW4 P3` | Strict 2PL (lock all at start) | Acquire locks in increasing order of: (a) txn access order, (b) unique object ID, (c) creation UTC + unique nonce | Deadlock proof or counter-example for each |
| `HW4 P4` | Locking ("greed-is-good") | Acquire lock just before first access, release immediately after last access | Serial Equivalence, Deadlock-freedom |
| `HW4 P5` | Linearizable single server | Client retransmits unacked `W(x=2)` assuming idempotence | Counter-example violating Linearizability; Sequential Consistency check |

#### Pattern B — Deterministic Protocol Traces, State Machines & Calculations

High partial-credit questions where following the mechanical rules cleanly yields near-full credit:
- **Transaction Interleavings & Serial Equivalence (`HW4 P2`):** Evaluate a specific schedule, build a counter-example interleaving, or enumerate all valid vs. invalid interleavings `[T1: HW4/Instructions.md]`.
- **OCC with Timestamp Ordering Validation (`HW4 P6`):** Given a timeline table of `Read`/`Write`/`Enter Validation`/`Commit`, determine whether $T_2, T_3$ pass or fail validation against committed transactions `[T1: HW4/Instructions.md]`.
- **DRF Allocation Calculation (`HW4 P7`):** Compute tasks, CPUs, and RAM per job under capacity and integrality constraints `[T1: HW4/Instructions.md]`.
- **DSM Invalidate State Transitions & Error Spotting (`HW4 P8`):** List exact operations for a write, and **flag ALL impossible/illegal initial states** (e.g., two simultaneous writers, or concurrent reader + writer) `[T1: HW4/Instructions.md]`.
- **NFSv3 Caching & Crash-Recovery Timeline (`HW4 P10`):** Trace read results across client TTL expiration, write-through vs. delayed-write server cache, and power failure/reboot `[T1: HW4/Instructions.md]`.
- **Pre-Midterm Traces (`MidtermPractice`):** Lamport & Vector timestamps on a space-time diagram (`Page3PM.png`, `TypedAnswers.md`) and Chord successor / finger table / routing hops (`Page4PM.png`, `ChordRoutingQ.md`) `[T1: Page3PM.png–Page4PM.png]`.

#### Pattern C — Multi-Part "What-If" Perturbation & Coarse-Grained Design

- **4-Part "What-If" Analysis (`Page6PM.png`, `WhatIfQs.md`):** Four concise sub-questions (e.g., 5 pts each) asking how a parameter or architectural swap changes latency, bandwidth, false positives, memory, or correctness (e.g., decreasing $T_{gossip}$, dropping Chord finger tables, fixing Kelips groups to 10, replacing Cassandra Bloom filter with a key list) `[T1: Page6PM.png, WhatIfQs.md]`.
- **Coarse-Grained Algorithm Design (`Page5PM.png`, `MapReduceQ.md`):** Write multi-stage MapReduce pseudocode satisfying parallelism, statelessness, and edge cases (missing keys, ties, no duplicates); *"coarse-grained"* pseudocode is explicitly encouraged `[T1: Page5PM.png]`.

---

## ProctorU Execution & Time-Budgeting Playbook

### 1. Pre-Exam Check-In Protocol (Start 20–30 Min Before Desired Exam Start)

- **Hard deadline math:** Start check-in no later than **8:00 PM CT on Dec 13** so the exam timer starts by **8:29 PM CT** (full 210 minutes before the **11:59 PM CT** hard close) `[T1: PiazzaInstructions.md]`.
- **Desk audit:** Keep **only** your photo ID, **1 US letter double-sided cheat sheet** (legible without magnification), **a few sheets of completely blank scratch paper**, and pens/pencils `[T1: PiazzaInstructions.md]`. Remove cellphones, tablets, and external calculators; verify ProctorU's built-in scientific calculator works `[T1: PiazzaInstructions.md]`.

### 2. 210-Minute Pacing Plan (Exploiting the Best $(N-1)/N$ Rule)

| Phase | Clock Window | Duration | Objective & Decision Rules |
| --- | --- | --- | --- |
| **1. Triage Scan** | `0:00 – 0:05` | 5 min | • Count total MCQs and exact $N$ long-form questions.<br>• Identify the fastest deterministic trace questions (do first) and the hardest modified-protocol proof (candidate backup drop). |
| **2. MCQ Pass** | `0:05 – 0:45` | 40 min | • Target **~1.5–2 min/MCQ** (assuming ~20 MCQs).<br>• Use the built-in calculator for PUE, $N$-nines, Bully/Ring counts, and NFS TTLs.<br>• On any tricky negation or scenario MCQ, pick a tentative answer, jot its number on scratch paper, and move on — **never burn 8 minutes on a 2-point MCQ**. |
| **3. Long-Form Pass (All $N$)** | `0:45 – 2:55` | 130 min | • Target **~16–20 min per long-form question** (for $N \approx 6\text{–}8$).<br>• **Attempt all $N$ questions:** staff explicitly allocates time for all $N$ `[T1: PiazzaInstructions.md]`, and a 75% answer on question $N$ insures against an unseen error on another question.<br>• Attack deterministic traces/tables first, then modified-protocol proofs.<br>• If stuck on one brutal question past ~15 min, write down your partial verdict, assumptions, and sketch, finish the remaining questions cleanly, and return in Phase 4. |
| **4. Buffer, Flagged MCQs & Polish** | `2:55 – 3:30` | 35 min *(30-min typing buffer + 5 min)* | • Re-check flagged MCQs (watch for `NOT`, `strictly <`, lowest vs. highest ID).<br>• Complete any half-finished proof or sub-part `(a)/(b)/(c)`.<br>• Verify arithmetic on traces/tables (timestamps, finger tables, OCC read/write sets, NFS TTLs) and confirm every proof states its verdict and assumptions explicitly. |

### 3. Fast Typing & Scratch-Paper Tactics for ProctorU's Text Interface

- **Sketch on paper, type structured text:** Draw timelines, Chord rings, conflict graphs, and 2PC/RA message flows on blank scratch paper first to verify correctness; never waste time drawing ASCII art in the browser box.
- **Standardize trace output (matches official Coursera prompt in `Page3PM.png`):** Group by process and label `Send(Mxx)` / `Recv(Mxx)` / `Exx` explicitly `[T1: Page3PM.png, TypedAnswers.md]`:
  ```text
  P0: Send(M01)=(1,0,0,0), Send(M02)=(2,0,0,0), Recv(M21)=(3,0,2,0)
  P1: E11=(0,1,0,0), Send(M11)=(0,2,0,0), Recv(M02)=(2,3,0,0)
  ```
- **Use a 4-line Counter-Example Template** (for every "No" in modified-protocol questions):
  1. **Verdict:** `NO — violates [Safety / Liveness / Serial Equivalence / Linearizability].`
  2. **Assumptions & Setup:** `2 processes P1, P2 (or T1, T2); initial state ...; reliable FIFO channels; no failures.`
  3. **Minimal Concrete Trace:** Numbered steps (`Step 1:`, `Step 2:`, ...) with explicit timestamps, lock states, or values.
  4. **Explicit Contradiction:** State the exact violated condition (`Both P1 and P2 enter CS simultaneously` or `Conflict cycle T1 -> T2 on x, T2 -> T1 on y`).
- **Use a 3-Part Proof Template** (for every "Yes" in modified-protocol questions):
  1. **Verdict + Assumptions:** `YES — satisfies [property] (assuming no failures, FIFO channels, ...).`
  2. **Key Invariant / Contradiction Setup:** `Suppose for contradiction that both Pi and Pj are in CS simultaneously...` (or `Consider any wait-for cycle T1 -> T2 -> ... -> T1...`).
  3. **3–5 Numbered Steps:** Chain definitions directly to the contradiction (e.g., strict total order $id(O_1) < \dots < id(O_1)$, or overlapping voting sets $V_i \cap V_j \neq \emptyset$).
- **ASCII Math & Shorthand:** Use `->` (happens-before / conflict edge), `||` (concurrent), `<=`, `!=`, `R(x)`, `W(x=2)`, `VC(e)`, `CS`, `TS`. Skip LaTeX formatting overhead.
- **Coarse-Grained Pseudocode:** For MapReduce or algorithm-design prompts, structure as `Job 1 Map / Reduce`, `Job 2 Map / Reduce` with `Input`, `Emit(k, v)`, and explicit handling of edge cases (empty buckets, ties/deduplication) `[T1: Page5PM.png, MapReduceQ.md]`.
- **Check for Impossible-State Traps:** On state-machine questions (e.g., DSM invalidate like `HW4 P8`), check **validity of the given premise first** (single-writer/multiple-reader invariant, owner consistency) before listing transition steps `[T1: HW4/Instructions.md]`.

---

## Open Questions

The following details are **not disclosed** in the local Fall 2026 primary course documents:

1. **Exact MCQ count and point value per MCQ** on the Final Exam are not officially announced (inferred ~20 MCQs from `"~2× midterm"` and Practice Midterm's `10 × 2 pts`) `[T1: PiazzaInstructions.md, Page1PM.png]`.
2. **Exact value of $N$ for long-form questions** and the exact MCQ vs. long-form point split remain undisclosed. The Practice Midterm used a 20/80 split across 4 long-form questions; equal weight across all $N$ long-form questions is implied by the best $(N-1)/N$ rule but not explicitly stated `[T1: PiazzaInstructions.md, Page1PM.png–Page6PM.png]`.
3. **Single-select vs. multi-select MCQs:** Practice Midterm MCQs were strictly single-best-answer (`Page1PM.png`), whereas Coursera Final Quizzes include multi-select items (`FinalQuizNotes.md`); confirm instructions at the top of the Final Exam MCQ section.
4. **ProctorU Record+ FAQ specifics and final curve cutoffs:** Piazza `@239` and `@338` are referenced by post number in `PiazzaInstructions.md` but are not archived locally in this repo, and MCS-DS final curve cutoffs are determined after all coursework is graded `[T1: PiazzaInstructions.md, Syllabus.md]`.
