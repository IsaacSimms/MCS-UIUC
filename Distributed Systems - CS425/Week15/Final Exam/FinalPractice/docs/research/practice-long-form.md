---
topic: "CS 425 Final Exam Long-Form Practice Workbook (Indy-Style Proofs, Traces & Official Solutions)"
fresh_questions: 7
official_questions_solved: 4
researched: 2026-12-11
reconciled: 2026-12-11
confidence: confident
sources:
  - "ProvidedPracticeQuestions.md (CS 425 Fall 2026 Final Lecture Practice Questions, @531)"
  - "docs/research/exam-shape.md (CS 425 Fall 2026 Final Exam Shape & Execution Guide)"
  - "MidtermPractice/ChordRoutingQ.md, MapReduceQ.md, WhatIfQs.md"
  - "docs/research/02-content-snapshots-multicast-paxos.md"
  - "docs/research/03-content-election-raft-mutex.md"
  - "docs/research/04-content-concurrency-replication-2pc.md"
  - "docs/research/05-content-streams-graphs-networks-scheduling.md"
  - "docs/research/06-content-dfs-dsm-sensor-networks.md"
  - "docs/research/01-content-pre-midterm-review.md"
---

# CS 425 Final Exam — Long-Form Practice Workbook

> **How to use this workbook:** Attempt **Part A (Q1–Q7)** and **Part B (Official Q1–Q4)** cold on blank scratch paper first, timing yourself at **~18 minutes per problem** (matching ProctorU's 210-minute budget for $N \approx 6\text{–}8$ long-form questions). All 11 problem statements appear above the spoiler barrier with **no inline answers**; complete worked solutions, ASCII traces, explicit assumptions, and grading rubrics appear below the barrier.
>
> **Coverage Mix (Part A):** 6/7 post-midterm (**85.7%**, exceeding the exam's $\ge 66.7\%$ post-midterm floor) + 1/7 cumulative pre-midterm (Chord, Cassandra quorums, Vector Clocks).

---

## Part A — 7 Fresh Indy-Style Long-Form Problems

### Q1. Paxos Phase 2a Modification & Asymmetric Quorums *(Week 7 — Consensus & Paxos)*

Consider single-decree (Synod) Paxos over an asynchronous network with crash-recovery acceptors that persist `(n_promised, n_accepted, v_accepted)` to stable storage before replying, and globally unique, totally ordered ballot numbers.

**(a) AI-Generated Phase 2a Rule:**
An AI coding assistant modifies Phase 2a ("Bill") of the Paxos proposer so that, after collecting `Promise(n, n_prev, v_prev)` replies from a majority quorum $Q_1$ containing at least one non-null `v_prev`, the proposer selects the value `v_prev` associated with the **lowest** non-null `n_prev` among the replies in $Q_1$ (instead of the **highest** `n_prev`).

- Does this modified Paxos protocol still guarantee **Safety (Agreement)**?
- Provide a proof or a concrete **3-acceptor, 2-proposer** counter-example trace showing the exact acceptor states `(n_promised, n_accepted, v_accepted)` at each step.
- *(Brief follow-up)* What if the proposer instead selects the **most frequent** non-null `v_prev` among the replies in $Q_1$? Does Safety hold? Explain with a minimal counter-example (you may use 5 acceptors).

**(b) Asymmetric Non-Majority Quorums:**
Now restore the standard (unmodified) Paxos Phase 2a rule (adopt the value with the **highest** `n_prev`). Suppose a system has $N = 5$ acceptors, and configures **asymmetric** quorum sizes:

- Phase 1 ("Election" / `Prepare`) quorum size: $|Q_1| = 4$
- Phase 2 ("Bill" / `Accept`) quorum size: $|Q_2| = 2$

1. Does this asymmetric quorum configuration preserve **Safety (Agreement)**? Prove your answer carefully (do not hand-wave; address whether $Q_1$s or $Q_2$s need to intersect each other).
2. What concrete tradeoff does $|Q_1| = 4, |Q_2| = 2$ create for **Liveness / fault tolerance** and **steady-state latency** (especially in Multi-Paxos) compared to symmetric majority quorums ($|Q_1| = |Q_2| = 3$)?

---

### Q2. Multicast Ordering — Causal Buffering & ISIS Total Order Twist *(Week 7 — Multicast)*

**(a) Causal Multicast Delivery Trace:**
Three processes $P_1, P_2, P_3$ run the Birman–Schiper–Stephenson **Causal Multicast** protocol. Every process initializes its causal multicast vector $V_i = [0, 0, 0]$ (indexed as `[P1, P2, P3]`) and self-delivers its own multicasts immediately.

The following multicast sends and deliveries occur:
1. $P_1$ multicasts $m_1$.
2. $P_2$ receives and delivers $m_1$, then multicasts $m_2$, and immediately thereafter multicasts $m_3$.
3. Before receiving any of $m_1, m_2, m_3$, $P_3$ multicasts $m_4$.

Now suppose the network delivers the three remote messages to $P_3$ in the **out-of-order arrival sequence**: **$m_3$ arrives first, then $m_2$, then $m_1$**.

- State the exact vector timestamp attached to each of $m_1, m_2, m_3, m_4$.
- Trace $P_3$'s state step-by-step upon each arrival: show both Causal Multicast delivery checks, $P_3$'s hold-back buffer contents, $P_3$'s vector $V_3$ after each event, and the final delivery order at $P_3$.
- Explain in 1–2 sentences why $P_3$ delivering $m_4$ before $m_1$ does **not** violate Causal Ordering.

**(b) Modified ISIS Decentralized Total Order:**
In the standard ISIS Total Order algorithm (Skeen / Birman–Joseph), each receiver maintains a hold-back priority queue sorted ascending by `(priority, pid)` where each entry has status `undeliverable` or `deliverable`, and delivers the queue head **only when** its status is `deliverable`.

Suppose a developer modifies Step 4 to reduce latency: a receiver delivers the message at the head of its hold-back queue **as soon as** its *proposed* priority is strictly the smallest in the queue (without waiting for its `agreed` priority or `deliverable` status).

- Assuming no failures and reliable channels, does this modified ISIS algorithm still guarantee **Total Order**?
- Provide a proof or a minimal **2-process** counter-example trace showing each process's proposals, hold-back queue, agreed priorities, and final delivery order.

---

### Q3. Raft Commit Rule & Modified Election Predicate *(Week 9 — Raft Consensus)*

Consider a Raft cluster running over an asynchronous network where servers may crash and restart (preserving durable state `currentTerm`, `votedFor`, and `log[]` on disk).

**(a) Dropping the Current-Term Commit Rule:**
In standard Raft (Ongaro & Ousterhout §5.4.2), a leader may only commit log entries from its **current term** by counting replicas on a majority of servers (earlier-term entries are then committed indirectly via the Log Matching Property).

Suppose an engineer removes this restriction and allows a leader to immediately commit **any** log entry in its log (including entries from a **previous term**) as soon as that entry is replicated on a majority of servers.

- Does Raft still guarantee **Leader Completeness** and **State Machine Safety**?
- Construct a concrete **5-server ($S_1, \dots, S_5$)** counter-example trace (across Terms 1–5) demonstrating a "committed" entry being permanently overwritten, and explain briefly how Raft's current-term commit rule prevents this failure.

**(b) Dropping `lastLogTerm` from `RequestVote`:**
Restore the standard Raft current-term commit rule, but now modify the voter's up-to-date log check in `RequestVote(term, candidateId, lastLogIndex, lastLogTerm)` so that a voter checks **only** log length:
```text
grant vote if (term >= currentTerm)
          and (votedFor == null or votedFor == candidateId)
          and (candidate.lastLogIndex >= voter.lastLogIndex)   // ignores lastLogTerm!
```

- Does Raft still guarantee **Leader Completeness**?
- Provide a proof or a minimal **3-server ($S_1, S_2, S_3$)** counter-example trace.

---

### Q4. Maekawa Mutual Exclusion & Bully Election Under Asynchrony *(Week 9 — Election & Mutex)*

**(a) Basic Maekawa Mutual Exclusion on 4 Processes:**
Four processes $P_1, P_2, P_3, P_4$ run **basic Maekawa's Mutual Exclusion algorithm** (without the `FAILED`/`INQUIRE`/`RELINQUISH` deadlock-avoidance extension), using the following voting sets:
$$V_1 = \{P_1, P_2, P_3\}, \quad V_2 = \{P_2, P_3, P_4\}, \quad V_3 = \{P_3, P_4, P_1\}, \quad V_4 = \{P_4, P_1, P_2\}$$

Assume no process failures and reliable FIFO channels.
1. Does this configuration guarantee **Safety (ME1: at most one process in CS at a time)**? Prove your answer.
2. Does this configuration guarantee **Liveness (ME2: deadlock-freedom and starvation-freedom)**? Provide a proof or a **minimal** counter-example trace (state the exact votes granted, queues, and wait-for cycle).

**(b) Bully Leader Election in an Asynchronous Network:**
Consider the standard **Bully Leader Election** algorithm (Garcia-Molina, 1982) deployed over an **asynchronous network** where message delivery delays are unbounded and processes use fixed local timeouts $T$ to suspect failures (unreliable failure detection).

- Does Bully Election still guarantee **Safety** (at most one non-failed process acts as coordinator at any time / all non-failed processes agree on at most one leader)?
- Provide a proof or a minimal counter-example trace, and explain the exact assumption from Garcia-Molina's model that breaks.

---

### Q5. Transaction Schedule Analysis & Modified Timestamp Ordering *(Week 10 — Concurrency Control)*

**(a) Comparing Serial Equivalence, Strict 2PL, and Backward-Validation OCC:**
Consider three transactions operating on database objects $A, B, C$:
- $T_1$: `R(A); W(B); Commit`
- $T_2$: `R(B); W(C); Commit`
- $T_3$: `R(A); R(C); W(A); Commit`

Suppose they execute in the following interleaved timeline (one operation per time step):

| Time | `t=1` | `t=2` | `t=3` | `t=4` | `t=5` | `t=6` | `t=7` | `t=8` | `t=9` | `t=10` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Op** | $T_3$: `R(A)` | $T_1$: `R(A)` | $T_1$: `W(B)` | $T_1$: `Commit` | $T_2$: `R(B)` | $T_2$: `W(C)` | $T_2$: `Commit` | $T_3$: `R(C)` | $T_3$: `W(A)` | $T_3$: `Commit` |

Answer all three parts with full justification:
1. **Serial Equivalence:** Is this schedule serially equivalent? List **all** conflicting operation pairs per object, draw the Serialization Graph (SG), and give an equivalent serial order (or identify a cycle).
2. **Strict 2PL:** Assuming standard Strict 2PL with shared Read locks (`RL`), exclusive Write locks (`WL`), lock promotion (`RL` $\to$ `WL`), and all locks held until commit, would Strict 2PL allow this exact interleaving without blocking or aborting any transaction? Trace the lock table step-by-step.
3. **Backward-Validation OCC:** Assuming standard Kung–Robinson **backward-validation OCC** (each transaction runs a Read/Working phase with private writes, then validates at commit time against every transaction $T_i$ that committed *after* it started using $RS(T_v) \cap WS(T_i) = \emptyset$), would all three transactions commit? Trace the validation check for each transaction.

**(b) Modified Timestamp Ordering (TO):**
In basic Timestamp Ordering concurrency control, each object $O$ tracks `read-TS(O)` and `write-TS(O)`. Suppose a buggy implementation changes the `Write(O)` rule for transaction $T$ to check **only**:
```text
if TS(T) >= write-TS(O):
    perform Write(O)
    write-TS(O) := TS(T)
else:
    abort T
```
(ignoring `read-TS(O)` completely, while keeping the standard `Read(O)` rule `TS(T) >= write-TS(O)` unchanged).

- Does this modified Timestamp Ordering protocol still guarantee **serial equivalence**?
- Provide a proof or a minimal counter-example (you only need **1 object** and **2 transactions**).

---

### Q6. Apache Storm XOR Acking & AFS vs. NFSv3 Crash Consistency *(Weeks 11–12 — Streams & DFS)*

**(a) Apache Storm 64-Bit XOR Tuple-Tree Acking:**
In an Apache Storm topology, a Spout emits a root tuple `R` (`ID = 0x1A`) which generates the following anchored tuple tree:
- **Bolt A** receives `R` (`0x1A`), emits two anchored children `T1` (`0x2B`) and `T2` (`0x3C`), and calls `ack(R)`.
- **Bolt B** receives `T1` (`0x2B`), emits one anchored child `T3` (`0x4D`), and calls `ack(T1)`.
- **Bolt C** (leaf) receives `T2` (`0x3C`) and calls `ack(T2)`.
- **Bolt D** (leaf) receives `T3` (`0x4D`) and calls `ack(T3)`.

1. Show the Acker's exact `ack_val` (both symbolically in terms of `R, T1, T2, T3` **and** in hexadecimal) after each step in normal execution: (i) Spout emits `R`, (ii) Bolt A acks `R`, (iii) Bolt B acks `T1`, (iv) Bolt C acks `T2`, (v) Bolt D acks `T3`.
2. Now suppose a bug in **Bolt C** causes it to call `ack(T2)` **twice** before Bolt D finishes processing `T3`. Trace the Acker's exact `ack_val` through both `ack(T2)` calls and Bolt D's subsequent `ack(T3)`. What happens to the root tuple `R`, and why?

**(b) Concurrent Clients & Mid-Run Server Crash — AFS vs. NFSv3:**
A server `S` stores a single-block file `F` initially containing `"V0"` on disk (`Tm_server = 0`). Two clients `C1` and `C2` start with empty caches and execute the following timeline:

| Time | Operation |
| :--- | :--- |
| `t = 0s` | `C1` and `C2` both `open(F)` and `read(F)`. |
| `t = 5s` | `C1` writes `"V1"` to `F` and calls `close(F)`. |
| `t = 10s` | `C2` (using its already-open file handle, without reopening) seeks to offset 0 and calls `read(F)`. |
| `t = 12s` | `C2` writes `"V2"` to `F` and calls `close(F)`. |
| `t = 20s` | `C1` calls `open(F)` and `read(F)`. |
| `t = 25s` | **Server `S` crashes** and reboots cleanly at `t = 26s` (before any periodic 30s server disk flush). |
| `t = 60s` | `C1` calls `read(F)` (and also performs a fresh `open(F)` + `read(F)`). |

Trace what each `read(F)` returns, what happens on the server crash/reboot, and what final content of `F` resides on server `S` at `t = 60s` under:

1. **AFS (`Vice` / `Venus`):**
   - Whole-file caching on client local disk and close-to-open consistency.
   - Callback promises stored in `Vice` RAM; `Vice` persists uploaded files to disk on `close()`.
2. **NFSv3 (CS 425 lecture model):**
   - Stateless server; client block caching with freshness interval `t = 30s` checked via `(T - Tc < t) OR (Tm_client == Tm_server)` on every read (no forced `getattr` on `open()`).
   - Client flushes dirty writes on `close()`.
   - **Server delayed-write caching** (periodic disk flush every 30s, so RAM writes at `t=5s` and `t=12s` are **not** yet on disk at `t=25s`).
   - *Follow-up:* Briefly note how the `t = 60s` result would change if NFS used **server write-through** instead.

---

### Q7. Cumulative Pre-Midterm — Chord DHT, Cassandra Quorums & Vector Clocks *(Weeks 4–5)*

**(a) Chord Ring Finger Table, Routing & Silent Failure:**
Consider a **4-bit Chord ring** ($m = 4$, ring IDs $0 \dots 15$) with 5 active peers at IDs $\{1, 4, 9, 12, 14\}$.
1. Compute the exact **finger table** of peer `1` (show `i`, `start(i) = (1 + 2^i) mod 16`, and `finger[i]` for $i = 0, 1, 2, 3$).
2. Trace `find_successor(13)` starting from peer `1` hop-by-hop (explicitly show the successor check and finger selection at each hop, plus any finger tables you use).
3. Suppose peer `12` **crashes silently** just before `find_successor(13)` begins and before periodic stabilization has run. Explain precisely what happens at the affected hop (i) if each peer stores only a single successor pointer, versus (ii) in standard Chord with a successor list of size $r = 2\log N$.

**(b) Cassandra Quorums & Vector Clock Conflict Resolution:**
Consider a distributed key-value store with replication factor **$N = 5$** replicas $\{S_1, S_2, S_3, S_4, S_5\}$.
1. Compare quorum configurations **$(W = 2, R = 3)$** vs. **$(W = 3, R = 3)$** for:
   - (i) **Read-your-writes / strong consistency** (assuming no failures), and
   - (ii) **Concurrent write conflict overlap**.
2. Explain—using a concrete counter-example on $N = 5$ with **$(W = 2, R = 4)$**—why satisfying $W + R > N$ alone is **not** sufficient for strong consistency without also enforcing $2W > N$.
3. Suppose two coordinators $C_1$ and $C_2$ concurrently read key `K` with state `(val="init", VC=[1, 0, 0])` and independently update `K`: $C_1$ writes `("foo", VC=[2, 0, 0])` while $C_2$ writes `("bar", VC=[1, 1, 0])`. Prove formally using vector comparison that these writes are **concurrent**, and contrast how **Cassandra (LWW)** vs. **Dynamo/Riak (Vector Clocks)** resolve this conflict.

---

## Part B — The 4 Official `ProvidedPracticeQuestions.md` Problems

> *Reproduced cleanly from `ProvidedPracticeQuestions.md` (CS 425 Fall 2026 Final Lecture Practice Questions, Piazza `@531`) for unified cold practice.*

### Official Q1. Mutual Exclusion *(Modified Ricart–Agrawala)*

Your favourite AI tool generates code for the Ricart–Agrawala (RA) algorithm for mutual exclusion, but with one small difference. When process $P_i$ receives a request $\langle T_j, j \rangle$ from $P_j$, the RA algorithm does the following:

```text
if (state = Held) or (state = Wanted and (Ti, i) < (Tj, j))
    add request to local queue
else
    send Reply to Pj
```

The AI-generated code uses $T_i$, the **current** Lamport timestamp of $P_i$, instead of the Lamport timestamp of $P_i$'s multicast request.

Assuming no failures in the system, does this modified algorithm:
1. Guarantee **safety**?
2. Guarantee **liveness**?
3. Satisfy **causal ordering**?

Provide a proof or counter-example for each. State any assumptions that you make.

---

### Official Q2. Concurrency *(Limited-Greedy Two-Phase Locking)*

In traditional two-phase locking, a transaction cannot acquire or promote a lock after it has started releasing locks. A variant called **"limited-greedy" two-phase locking** is very similar in that there is a growing phase followed by a shrinking phase, but once the shrinking phase starts for a transaction, it may acquire at most one new lock, but it has to be a lock that it has already released.

- **(a)** Does this variant still satisfy **serial equivalence**?
- **(b)** Can it **deadlock**?

Give a proof or a counter-example for each.

---

### Official Q3. Transactions *(Quorum-Modified Two-Phase Commit vs. Raft/Paxos)*

In a modified version of the two-phase commit (2PC) protocol, the coordinator waits only for a **quorum** of servers to respond "Yes" in the first phase, after which it immediately sends a `Commit` message to all servers.

- Is this modified version correct?
  - If **yes**, prove it.
  - If **no**, give a counter-example and explain why it is correct for **Raft/Paxos** to commit with a quorum, but incorrect for **2PC**.

---

### Official Q4. Snapshots *(Lazy-Forwarding Chandy–Lamport — LFCL)*

We propose a modified version of the Chandy–Lamport (CL) Snapshot algorithm; we call it the **"Lazy-Forwarding" Chandy–Lamport algorithm (LFCL)**.

In this version, when a process $P_1$ receives its first marker, it immediately records its local state and starts recording incoming channels (just like in the traditional CL algorithm), but then delays sending outgoing `Marker` messages to other processes until the next time $P_1$ needs to send an application message to any of these processes. In other words, it piggybacks the `Marker` message right before that application message to another process.

Assuming no failures and reliable FIFO channels:
1. **Safety/Correctness:** If the LFCL algorithm terminates, is the recorded global state guaranteed to be a consistent cut?
2. **Liveness:** Is the LFCL algorithm guaranteed to terminate?

Provide a proof or counter-example for each question.

---
---

# ⛔ SPOILER BARRIER — DO NOT SCROLL UNTIL YOU HAVE ATTEMPTED THE PROBLEMS ⛔

---
---

## Complete Worked Solutions & Grading Rubrics

---

## Part A Solutions (Q1–Q7)

### Solution — Q1: Paxos Phase 2a Modification & Asymmetric Quorums

#### Part (a): Modified Phase 2a (Lowest `n_prev` & Most-Frequent Value)

- **Verdict (Lowest `n_prev`):** **NO — Safety (Agreement) is VIOLATED.**
- **Assumptions:** 3 acceptors $\{A_1, A_2, A_3\}$ (majority quorum $= 2$), 2 proposers $P_1$ (wants `"A"`, uses odd ballots `1, 3, ...`) and $P_2$ (wants `"B"`, uses even ballots `2, 4, ...`). Acceptors start at `(n_prom=0, n_acc=0, v_acc=-)`.

**Concrete 3-Acceptor, 2-Proposer Counter-Example Trace:**

| Step | Event / Messages | $A_1$ `(prom, acc, val)` | $A_2$ `(prom, acc, val)` | $A_3$ `(prom, acc, val)` | Key Consequence |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **1** | $P_1$ runs `Prepare(1)` to $\{A_1, A_2\}$ | `(1, 0, -)` | `(1, 0, -)` | `(0, 0, -)` | Both return `(0, -)`. $P_1$ picks own value `"A"`. |
| **2** | $P_1$ sends `Accept(1, "A")`; arrives at **$A_1$ only** (msg to $A_2$ delayed) | `(1, 1, "A")` | `(1, 0, -)` | `(0, 0, -)` | `"A"` is **NOT chosen** (only 1 of 3 acceptors). |
| **3** | $P_2$ runs `Prepare(2)` to $\{A_2, A_3\}$ | `(1, 1, "A")` | `(2, 0, -)` | `(2, 0, -)` | Both return `(0, -)`! $P_2$ picks own value `"B"`. |
| **4** | $P_2$ sends `Accept(2, "B")` to $\{A_2, A_3\}$ | `(1, 1, "A")` | `(2, 2, "B")` | `(2, 2, "B")` | **POINT OF NO RETURN:** `"B"` is **CHOSEN** on majority $\{A_2, A_3\}$! Learner $L_1$ learns `Decide("B")`. |
| **5** | $P_1$'s delayed `Accept(1, "A")` hits $A_2$ $\to$ rejected ($1 < 2$). $P_1$ retries with `Prepare(3)` to $\{A_1, A_2\}$ | `(3, 1, "A")` | `(3, 2, "B")` | `(2, 2, "B")` | $P_1$ receives `Promise(3, 1, "A")` from $A_1$ and `Promise(3, 2, "B")` from $A_2$. |
| **6** | **Buggy Phase 2a:** $P_1$ picks **lowest** non-null `n_prev` ($\min(1, 2) = 1 \implies$ `"A"`) and sends `Accept(3, "A")` to $\{A_1, A_2\}$ | `(3, 3, "A")` | `(3, 3, "A")` | `(2, 2, "B")` | Both accept ($3 \ge 3$)! `"A"` is **ALSO CHOSEN** on majority $\{A_1, A_2\}$! Learner $L_2$ learns `Decide("A")`. |

- **Contradiction:** Learner $L_1$ decided `"B"` while Learner $L_2$ decided `"A"` $\implies$ **Agreement (Safety) VIOLATED!**
- **Follow-up (Most-Frequent Value):** **NO — Safety is STILL VIOLATED!**
  - *Minimal 5-acceptor counter-example (majority quorum = 3):*
    1. Ballot `1`: `Accept(1, "A")` succeeds on $\{A_1, A_2\}$ only (2/5 acceptors $\implies$ **not** chosen).
    2. Ballot `2`: `Prepare(2)` hits $\{A_3, A_4, A_5\}$ (all empty) $\to$ `Accept(2, "B")` succeeds on $\{A_3, A_4, A_5\}$ (3/5 $\implies$ **`"B"` IS CHOSEN!**).
    3. Ballot `3`: `Prepare(3)` hits $\{A_1, A_2, A_3\}$ and receives `(1, "A")`, `(1, "A")`, `(2, "B")`.
    4. Most-frequent rule picks `"A"` (frequency 2 vs. 1), runs `Accept(3, "A")` on $\{A_1, A_2, A_3\}$ $\implies$ **`"A"` IS ALSO CHOSEN!** Safety violated.

#### Part (b): Asymmetric Quorums ($N = 5, |Q_1| = 4, |Q_2| = 2$)

1. **Safety:** **YES — Safety (Agreement) is PRESERVED.**
   - **Key Intersection Property:** Because $|Q_1| + |Q_2| = 4 + 2 = 6 > 5 = N$, by the Pigeonhole Principle every Phase-1 quorum $Q_1$ intersects every Phase-2 quorum $Q_2$ in at least one acceptor ($Q_1 \cap Q_2 \ne \emptyset$).
   - **Proof (Strong Induction on Ballot Number $n > m$):**
     Suppose value $v$ is chosen at ballot $m$ (accepted by some Phase-2 quorum $Q_2$ with $|Q_2| = 2$). We prove every `Accept(n, v')` issued for any ballot $n > m$ must have $v' = v$:
     1. *Base Case & Strong IH:* Assume every proposal issued with ballot $k$ satisfying $m \le k < n$ has value $v$. (Base $k = m$: unique ballot numbers ensure only $(m, v)$ has ballot $m$.)
     2. *Quorum Overlap:* Before issuing `Accept(n, v')`, the proposer must receive `Promise(n, ...)` from some Phase-1 quorum $Q_1$ ($|Q_1| = 4$). Since $Q_1 \cap Q_2 \ne \emptyset$, some acceptor $a \in Q_1 \cap Q_2$ both accepted $(m, v)$ and promised $n$.
     3. *Ordering at $a$:* Acceptor $a$ must have accepted $(m, v)$ **before** promising $n$ (otherwise `n_promised` $\ge n > m$ would have caused Phase 2b to reject `Accept(m, v)`).
     4. *Bounding $n_{\max}$:* Because `n_accepted` at $a$ is monotonically non-decreasing and $a$ accepts no ballot $\ge n$ before replying to `Prepare(n)`, $a$'s `Promise` reports `(n_a, v_a)` with $m \le n_a < n$.
     5. *Conclusion:* The maximum reported accepted ballot $n_{\max}$ across $Q_1$ satisfies $m \le n_{\max} < n$. By the Strong IH, ballot $n_{\max}$ carried value $v$, so standard Phase 2a forces the proposer of ballot $n$ to set $v' = v$. Thus no value other than $v$ can ever be proposed or chosen at any ballot $> m$. $\blacksquare$
   - **Why $Q_1 \cap Q_1'$ and $Q_2 \cap Q_2'$ are NOT required:**
     - Two Phase-1 quorums need not intersect because unique ballot numbers already prevent two proposers from sharing a ballot.
     - Two Phase-2 quorums need not intersect because any higher ballot $n > m$ must first pass through Phase 1 ($Q_1 \cap Q_2 \ne \emptyset$), forcing it to adopt $v$ before Phase 2 even begins.

2. **Liveness / Fault-Tolerance & Latency Tradeoff (vs. Symmetric $|Q_1| = |Q_2| = 3$):**
   - **Fault Tolerance Loss (Phase 1):** Symmetric majority tolerates $5 - 3 = \mathbf{2}$ acceptor crashes in both phases. With $|Q_1| = 4$, Phase 1 (leader election / view change) tolerates only $5 - 4 = \mathbf{1}$ crash failure; if 2 acceptors crash, no new proposer can complete `Prepare` (**liveness lost during leader failover**).
   - **Steady-State Latency Gain (Phase 2 / Multi-Paxos):** In Multi-Paxos, a stable leader runs Phase 1 **once** and commits every subsequent log entry using Phase 2 (`Accept`/`Accepted`) only. Because $|Q_2| = 2$, steady-state commits wait only for the **2 fastest acceptors** (1 RTT to 2 nodes instead of 3, lowering tail latency), and Phase 2 keeps making progress even while up to 3 non-leader acceptors are slow or down so long as the leader stays alive.

> **Rubric Check (Q1):** (a) Explicitly state Safety = NO; show an uncommitted ballot 1 on $A_1$, a committed ballot 2 on $\{A_2, A_3\}$, and ballot 3 querying $\{A_1, A_2\}$ and picking `1` over `2`; include 5-acceptor most-frequent counter-example. (b) Invoke $|Q_1|+|Q_2| > N$ + strong induction (not just a 1-line "they overlap"); explicitly explain why $Q_2 \cap Q_2' = \emptyset$ is safe; quantify fault tolerance (1 crash vs 2) vs Multi-Paxos Phase-2 latency gain.

---

### Solution — Q2: Multicast Ordering — Causal Buffering & ISIS Total Order Twist

#### Part (a): Causal Multicast Delivery Trace

**1. Exact Vector Timestamps Attached to Messages** (order `[P1, P2, P3]`):
- $m_1$ (sent by $P_1$): $V_1$ increments slot 1 $\to$ **`[1, 0, 0]`**.
- $P_2$ receives & delivers $m_1$: updates ONLY $V_2[1] \leftarrow 1 \implies V_2 = [1, 0, 0]$.
- $m_2$ (sent by $P_2$): $V_2$ increments slot 2 $\to$ **`[1, 1, 0]`**.
- $m_3$ (sent by $P_2$): $V_2$ increments slot 2 $\to$ **`[1, 2, 0]`**.
- $m_4$ (sent by $P_3$, before receiving $m_1, m_2, m_3$): $V_3$ increments slot 3 $\to$ **`[0, 0, 1]`** (self-delivered immediately; so $P_3$ starts remote arrivals with $V_3 = [0, 0, 1]$).

**2. Step-by-Step Trace at $P_3$** *(Recall delivery rules for $(m, V_m)$ from $P_j$ at $P_i$: **Cond 1:** $V_m[j] = V_i[j] + 1$; **Cond 2:** $\forall k \ne j, V_m[k] \le V_i[k]$; on delivery update **ONLY** $V_i[j] \leftarrow V_m[j]$, do NOT increment $V_i[i]$!)*

| Step | Event at $P_3$ | Cond 1 ($V_m[j] = V_3[j]+1$) | Cond 2 ($\forall k \ne j, V_m[k] \le V_3[k]$) | Action | $P_3$ Buffer After | $V_3$ After |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| **0** | $P_3$ sends $m_4$ | Self-delivery | Self-delivery | **Deliver $m_4$** | `{}` | `[0, 0, 1]` |
| **1** | Recv `(m3, [1,2,0])` from $P_2$ | $V_{m_3}[2]=2 \stackrel{?}{=} 0+1=1$ (**FAIL**) | $k=1: 1 \le 0$ (**FAIL**); $k=3: 0 \le 1$ (PASS) | **Buffer $m_3$** | `{m3}` | `[0, 0, 1]` |
| **2** | Recv `(m2, [1,1,0])` from $P_2$ | $V_{m_2}[2]=1 = 0+1$ (**PASS**) | $k=1: 1 \le 0$ (**FAIL**); $k=3: 0 \le 1$ (PASS) | **Buffer $m_2$** | `{m3, m2}` | `[0, 0, 1]` |
| **3** | Recv `(m1, [1,0,0])` from $P_1$ | $V_{m_1}[1]=1 = 0+1$ (**PASS**) | $k=2: 0 \le 0$ (PASS); $k=3: 0 \le 1$ (PASS) | **Deliver $m_1$** ($V_3[1] \leftarrow 1$) | `{m3, m2}` | `[1, 0, 1]` |
| **3a** | Re-check buffered `m2` (`[1,1,0]`, $P_2$) | $V_{m_2}[2]=1 = 0+1$ (**PASS**) | $k=1: 1 \le 1$ (PASS); $k=3: 0 \le 1$ (PASS) | **Deliver $m_2$** ($V_3[2] \leftarrow 1$) | `{m3}` | `[1, 1, 1]` |
| **3b** | Re-check buffered `m3` (`[1,2,0]`, $P_2$) | $V_{m_3}[2]=2 = 1+1$ (**PASS**) | $k=1: 1 \le 1$ (PASS); $k=3: 0 \le 1$ (PASS) | **Deliver $m_3$** ($V_3[2] \leftarrow 2$) | `{}` | `[1, 2, 1]` |

- **Final delivery order at $P_3$:** **`m4`, `m1`, `m2`, `m3`**.
- **Why delivering $m_4$ before $m_1$ does not violate Causal Ordering:** Because $P_3$ sent $m_4$ before receiving $m_1$ (and $P_1$ sent $m_1$ before receiving $m_4$), $\text{send}(m_1) \parallel \text{send}(m_4)$ — they are **concurrent** (`[1,0,0]` and `[0,0,1]` are incomparable). Causal Multicast only constrains messages related by happens-before ($m_1 \to m_2 \to m_3$); concurrent messages may be delivered in different orders at different processes.

#### Part (b): Modified ISIS Total Order (Delivering `undeliverable` Head)

- **Verdict:** **NO — Total Order is VIOLATED.**
- **Assumptions:** 2 processes $P_1, P_2$; both start with $P_g^q = 0, A_g^q = 0$; ties broken by `(seq, pid)` ascending; reliable channels, no failures.

**Minimal 2-Process Counter-Example Trace:**

| Step | Event at $P_1$ | $P_1$ Hold-Back Queue | Event at $P_2$ | $P_2$ Hold-Back Queue |
| :--- | :--- | :--- | :--- | :--- |
| **1** | $P_1$ multicasts $m_1$, receives own $m_1$: proposes **`(1, 1)`** | `[(m1, (1,1), U)]` | $P_2$ concurrently multicasts $m_2$, receives own $m_2$: proposes **`(1, 2)`** | `[(m2, (1,2), U)]` |
| **2** | $P_1$ receives $m_2$: proposes **`(2, 1)`** | `[(m1, (1,1), U), (m2, (2,1), U)]` | $P_2$ receives $m_1$: proposes **`(2, 2)`** | `[(m2, (1,2), U), (m1, (2,2), U)]` |
| **3** | **Modified rule fires at $P_1$:** `m1`'s proposed priority `(1,1)` is strictly smallest $\implies$ **$P_1$ DELIVERS `m1`!** | `[(m2, (2,1), U)]` | **Modified rule fires at $P_2$:** `m2`'s proposed priority `(1,2)` is strictly smallest $\implies$ **$P_2$ DELIVERS `m2`!** | `[(m1, (2,2), U)]` |
| **4** | Agreed priorities arrive: $a(m_2) = \max((1,2),(2,1)) = (2,1)$, $a(m_1) = \max((1,1),(2,2)) = (2,2)$. $P_1$ delivers **`m2`**. | `[]` | Agreed priorities arrive. $P_2$ delivers **`m1`**. | `[]` |

- **Contradiction:** $P_1$ delivered **`m1`, then `m2`**, whereas $P_2$ delivered **`m2`, then `m1`** $\implies$ **Total Order VIOLATED!** *(Even if only $P_1$ fired the modified rule early while $P_2$ waited for agreed priorities, $P_2$ still delivers `m2` `(2,1)` before `m1` `(2,2)`, contradicting $P_1$!)*
- **Root Cause:** Because a message's agreed priority is the **maximum** of all proposals, an `undeliverable` message's priority can **jump upward** past other queued messages (here `m1` jumped from `(1,1)` to `(2,2)`, leapfrogging `m2`'s `(2,1)`). Waiting for `deliverable` ensures the head's priority is finalized and no other message can ever settle below it.

> **Rubric Check (Q2):** (a) Must NOT increment $V_3[3]$ on remote delivery (common vector-clock trap!); must show both Cond 1 & Cond 2 failing/passing and cascading unblock of `m2` then `m3`; explain concurrency of `m4 || m1`. (b) Show both processes' proposed priorities, queues, agreed maxes `(2,1)` vs `(2,2)`, and opposite delivery orders.

---

### Solution — Q3: Raft Commit Rule & Modified Election Predicate

#### Part (a): Removing Raft's Current-Term Commit Rule

- **Verdict:** **NO — Leader Completeness and State Machine Safety are VIOLATED.**
- **Assumptions:** 5-server Raft cluster $\{S_1, S_2, S_3, S_4, S_5\}$ (majority = 3). Notation `(idx: Term, cmd)`.

**Concrete 5-Server Counter-Example Trace (Raft Figure 8 Scenario):**

```text
Index:     1             2
--------------------------------------------------------------------------------
Init (T1): All 5 servers have committed (1: T1, "x=1").

(1) Term 2: S1 is leader, appends (2: T2, "x=2"), replicates to S2 only, CRASHES.
  S1:    [(1: T1)]   [(2: T2, "x=2")]    (crashed)
  S2:    [(1: T1)]   [(2: T2, "x=2")]
  S3:    [(1: T1)]
  S4:    [(1: T1)]
  S5:    [(1: T1)]

(2) Term 3: S5 wins election with votes {S3, S4, S5} (all last=(1: T1)).
    S5 appends (2: T3, "x=3") locally, then CRASHES before replicating.
  S1:    [(1: T1)]   [(2: T2, "x=2")]    (crashed)
  S2:    [(1: T1)]   [(2: T2, "x=2")]
  S3:    [(1: T1)]
  S4:    [(1: T1)]
  S5:    [(1: T1)]   [(2: T3, "x=3")]    (crashed)

(3) Term 4: S1 restarts, wins election with votes {S1, S2, S3} (T2 > T1 at S3).
    S1 replicates its OLD entry (2: T2, "x=2") to S3 -> now on MAJORITY {S1, S2, S3}!
    *** MODIFIED RULE: S1 naively COMMITS (2: T2, "x=2") and applies "x=2"! ***
    S1 then CRASHES before appending/replicating any Term 4 entry.
  S1:    [(1: T1)]   [(2: T2, "x=2")]*   (*COMMITTED under buggy rule; crashes!)
  S2:    [(1: T1)]   [(2: T2, "x=2")]
  S3:    [(1: T1)]   [(2: T2, "x=2")]
  S4:    [(1: T1)]
  S5:    [(1: T1)]   [(2: T3, "x=3")]

(4) Term 5: S5 restarts and sends RequestVote(term=5, lastIdx=2, lastTerm=3)
    to {S2, S3, S4, S5}.
    - S2 & S3 have last=(2: T2): T3 > T2 => S5 is MORE up-to-date -> GRANT VOTE!
    - S4 has last=(1: T1): T3 > T1 => GRANT VOTE!
    S5 wins Term 5 leader and sends AppendEntries forcing S2, S3, S4 (and recovered S1)
    to OVERWRITE index 2 with (2: T3, "x=3")!
```

- **Contradiction:** Entry `(2: T2, "x=2")` was committed and applied by $S_1$, yet Term 5 leader $S_5$ does not have it (**Leader Completeness VIOLATED**) and overwrites index 2 with `"x=3"` (**State Machine Safety VIOLATED**)!
- **How Standard Raft Prevents This:**
  - In Step (3), $S_1$ is forbidden from committing `(2: T2)` by counting replicas. Instead, $S_1$ must append a **Term 4** entry `(3: T4, cmd/no-op)` and replicate it to a majority $\{S_1, S_2, S_3\}$.
  - Once `(3: T4)` is committed, `(2: T2)` is committed **indirectly** by Log Matching — and $S_5$ can **never** win Term 5 because any majority overlaps $\{S_1, S_2, S_3\}$, where every server now has `lastLogTerm = T4 > T3` and rejects $S_5$'s `RequestVote`!

#### Part (b): Modified `RequestVote` Checking Only `lastLogIndex >= voter.lastLogIndex`

- **Verdict:** **NO — Leader Completeness (and State Machine Safety) is VIOLATED.**
- **Assumptions:** 3-server Raft cluster $\{S_1, S_2, S_3\}$ (majority = 2), standard current-term commit rule intact.

**Minimal 3-Server Counter-Example Trace:**
1. **Term 1:** $S_1$ is elected leader (all logs empty). $S_1$ appends **two** client commands `(1: T1, "A")` and `(2: T1, "B")` to its local log, then is partitioned from $\{S_2, S_3\}$ before replicating either entry.
   - Logs: $S_1$: `[(1: T1, "A"), (2: T1, "B")]` (`lastIdx=2, lastTerm=1`); $S_2$: `[]`; $S_3$: `[]`.
2. **Term 2:** $S_2$ times out, wins election with votes from $\{S_2, S_3\}$ (`0 >= 0`), appends **one** command `(1: T2, "C")`, replicates it to $S_3$ (majority $\{S_2, S_3\}$), **commits `(1: T2, "C")`** (current term = T2!), and applies `"C"` to its state machine.
   - Logs: $S_1$: `[(1: T1, "A"), (2: T1, "B")]` (`lastIdx=2, lastTerm=1`); $S_2, S_3$: `[(1: T2, "C")]` (`lastIdx=1, lastTerm=2`, **committed**).
3. **Term 3:** Partition heals (and $S_2$ crashes or is slow). $S_1$ increments `currentTerm = 3`, votes for itself, and sends `RequestVote(term=3, cand=S1, lastLogIndex=2, lastLogTerm=1)` to $S_3$.
4. **Modified Vote Check at $S_3$:** $S_3$ checks ONLY `cand.lastLogIndex (2) >= voter.lastLogIndex (1)` $\implies$ **TRUE!** *(Standard Raft would reject because `lastLogTerm: 1 < 2`!)* $S_3$ grants its vote to $S_1$.
5. **Violation:** $S_1$ wins majority $\{S_1, S_3\}$ and becomes Term 3 leader **without committed entry `(1: T2, "C")`** (**Leader Completeness VIOLATED!**). $S_1$ then overwrites $S_3$'s committed `(1: T2, "C")` with `(1: T1, "A"), (2: T1, "B")` (**State Machine Safety VIOLATED!**).

> **Rubric Check (Q3):** (a) Must use 5 nodes (3 nodes cannot construct Figure 8 because $S_5$ couldn't get a majority without $S_1$/$S_2$!), show `(2: T2)` on majority `{S1, S2, S3}` before `S5` with `(2: T3)` wins Term 5, and explain the Term-4 entry fix. (b) Minimal 3-node trace showing a longer *older-term* uncommitted log (`lastIdx=2, T1`) beating a shorter *newer-term* committed log (`lastIdx=1, T2`).

---

### Solution — Q4: Maekawa Mutual Exclusion & Bully Election Under Asynchrony

#### Part (a): Basic Maekawa on 4 Processes

First verify the voting set structure: $V_1=\{P_1,P_2,P_3\}$, $V_2=\{P_2,P_3,P_4\}$, $V_3=\{P_3,P_4,P_1\}$, $V_4=\{P_4,P_1,P_2\}$.
Every $P_i \in V_i$, $|V_i| = 3$, and for every distinct pair $i \ne j$, $|V_i \cap V_j| = 2 \ge 1$ (by Pigeonhole Principle: $3 + 3 - 4 = 2$).

1. **Safety (ME1): YES — GUARANTEED.**
   - **Proof (by Contradiction):** Suppose two distinct processes $P_i$ and $P_j$ are simultaneously in the critical section (CS).
   - To enter CS, $P_i$ must currently hold `Reply` votes from all $P_k \in V_i$, and $P_j$ must currently hold `Reply` votes from all $P_k \in V_j$.
   - Because $V_i \cap V_j \ne \emptyset$ (in fact $|V_i \cap V_j| = 2$), let $P_m \in V_i \cap V_j$ be any shared voter.
   - In basic Maekawa, when $P_m$ sends a `Reply`, it immediately sets `voted = true` and queues all subsequent requests until it receives a `Release` from the process it voted for (which happens only on `exit()`).
   - Therefore, $P_m$ cannot simultaneously have active granted votes to both $P_i$ and $P_j$ before one of them exits CS — **contradiction!** Hence at most one process can be in CS at any instant. $\blacksquare$

2. **Liveness (ME2): NO — VIOLATED (DEADLOCK)!**
   - **Minimal Counter-Example (only 2 processes needed: $P_2$ and $P_3$!):**
     Notice $V_2 = \{P_2, P_3, P_4\}$ and $V_3 = \{P_3, P_4, P_1\}$ share **two** voters: $V_2 \cap V_3 = \{P_3, P_4\}$.
     1. $P_2$ and $P_3$ call `enter()` concurrently:
        - $P_2$ multicasts `<Request, 2>` to $\{P_2, P_3, P_4\}$.
        - $P_3$ multicasts `<Request, 3>` to $\{P_3, P_4, P_1\}$.
     2. Non-shared voters grant immediately:
        - $P_2$ receives `<Request, 2>` $\implies$ votes for **$P_2$** (`voted_2 = true`).
        - $P_1$ receives `<Request, 3>` $\implies$ votes for **$P_3$** (`voted_1 = true`).
     3. Shared voters receive requests in opposite orders:
        - At **$P_3$**: `<Request, 3>` arrives *before* `<Request, 2>` $\implies$ $P_3$ votes for **$P_3$** (`voted_3 = true`) and **enqueues $P_2$**.
        - At **$P_4$**: `<Request, 2>` arrives *before* `<Request, 3>` $\implies$ $P_4$ votes for **$P_2$** (`voted_4 = true`) and **enqueues $P_3$**.
     4. **Deadlock State:**
        - $P_2$ holds 2 of 3 votes ($\{P_2, P_4\}$), blocked waiting for $P_3$ (held by $P_3$).
        - $P_3$ holds 2 of 3 votes ($\{P_1, P_3\}$), blocked waiting for $P_4$ (held by $P_2$).
        - **Wait-for cycle:** $P_2 \xrightarrow{\text{voter } P_3} P_3 \xrightarrow{\text{voter } P_4} P_2$. Neither can enter CS or send `Release` $\implies$ **Deadlock (Liveness VIOLATED)!**
     *(Note: A 4-process cycle where all 4 processes call `enter()` and each votes for itself first — holding 1/3 votes and waiting on 2 others — is also a valid deadlock trace! Fixing deadlock requires Maekawa/Sanders' Lamport-timestamp + `FAILED`/`INQUIRE`/`RELINQUISH` vote-revocation protocol.)*

#### Part (b): Bully Election Over an Asynchronous Network

- **Verdict:** **NO — Safety is VIOLATED.**
- **Minimal Counter-Example (3 processes $P_1, P_2, P_3$, timeout $T$):**
  1. Initially $P_3$ (highest ID) is alive and acting as coordinator (`elected_3 = P_3`).
  2. Due to asynchrony, network latency to/from $P_3$ spikes above $T$ (without $P_3$ crashing).
  3. $P_2$ falsely suspects $P_3$ has crashed, starts an election, and sends `Election(2)` to $P_3$.
  4. Either `Election(2)` or $P_3$'s `OK` reply is delayed longer than $T$.
  5. $P_2$'s timer expires with no `OK` received $\implies$ $P_2$ sets `elected_2 = P_2` and sends `Coordinator(2)` to $P_1$ (`elected_1 = P_2`).
  6. **Contradiction:** Simultaneously, $P_1$ and $P_2$ treat **$P_2$** as coordinator while live $P_3$ still treats **$P_3$** as coordinator (**two active coordinators / split-brain $\implies$ Safety VIOLATED!**).
- **Which Model Assumption Breaks:** Garcia-Molina's Bully safety proof strictly assumes a **synchronous system** with known bounded message transmission time $T_{\text{trans}}$ and processing time $T_{\text{proc}}$ (so timeout $T = 2T_{\text{trans}} + T_{\text{proc}}$ guarantees an **accurate failure detector**: silence for $T$ implies true crash). In an asynchronous network, no finite timeout can distinguish a slow live process from a crashed process.

> **Rubric Check (Q4):** (a) Explicitly verify $V_i \cap V_j \ne \emptyset$ and cite single-vote `voted = true` invariant for Safety; give a concrete deadlock trace showing exact votes held, queues, and circular wait-for cycle (2-process or 4-process both earn full credit). (b) Show live delayed $P_3$ + timeout at $P_2$ yielding two simultaneous coordinators; name synchrony / accurate FD assumption.

---

### Solution — Q5: Transaction Schedule Analysis & Modified Timestamp Ordering

#### Part (a): Schedule Analysis (`T1`, `T2`, `T3` over `A, B, C`)

**Schedule:**
`t=1: T3:R(A)` | `t=2: T1:R(A)` | `t=3: T1:W(B)` | `t=4: T1:Commit` | `t=5: T2:R(B)` | `t=6: T2:W(C)` | `t=7: T2:Commit` | `t=8: T3:R(C)` | `t=9: T3:W(A)` | `t=10: T3:Commit`

**1. Serial Equivalence: YES — Serially Equivalent to `(T1; T2; T3)`.**
- **Conflicting Operation Pairs (same object, different txns, at least one Write):**
  - **Object `A`:**
    - `T3:R(A)` (`t=1`) vs. `T1:R(A)` (`t=2`): Read–Read $\implies$ **no conflict**.
    - `T1:R(A)` (`t=2`) before `T3:W(A)` (`t=9`): Read–Write $\implies$ **$T_1 \to T_3$**.
  - **Object `B`:**
    - `T1:W(B)` (`t=3`) before `T2:R(B)` (`t=5`): Write–Read $\implies$ **$T_1 \to T_2$**.
  - **Object `C`:**
    - `T2:W(C)` (`t=6`) before `T3:R(C)` (`t=8`): Write–Read $\implies$ **$T_2 \to T_3$**.
- **Serialization Graph (SG):**
  ```text
  T1 ----> T2 ----> T3
   \                ^
    \______________/
  ```
- The SG is **acyclic (a DAG)** with unique topological sort **`T1 -> T2 -> T3`** $\implies$ **Serially equivalent to $(T_1;\; T_2;\; T_3)$!**

**2. Strict 2PL: YES — Strict 2PL ALLOWS this exact interleaving (zero blocking/aborts).**

| Time | Operation | Lock Action (Strict 2PL, all locks held to Commit) | Lock Table After Step |
| :--- | :--- | :--- | :--- |
| `t=1` | $T_3$: `R(A)` | Acquire `RL(A)` (free $\to$ OK) | `A: RL(T3)` |
| `t=2` | $T_1$: `R(A)` | Acquire `RL(A)` (shared read $\to$ OK) | `A: RL(T3, T1)` |
| `t=3` | $T_1$: `W(B)` | Acquire `WL(B)` (free $\to$ OK) | `A: RL(T3, T1)`, `B: WL(T1)` |
| `t=4` | $T_1$: `Commit` | Release `RL(A)`, `WL(B)` | `A: RL(T3)` |
| `t=5` | $T_2$: `R(B)` | Acquire `RL(B)` (free $\to$ OK) | `A: RL(T3)`, `B: RL(T2)` |
| `t=6` | $T_2$: `W(C)` | Acquire `WL(C)` (free $\to$ OK) | `A: RL(T3)`, `B: RL(T2)`, `C: WL(T2)` |
| `t=7` | $T_2$: `Commit` | Release `RL(B)`, `WL(C)` | `A: RL(T3)` |
| `t=8` | $T_3$: `R(C)` | Acquire `RL(C)` (free $\to$ OK) | `A: RL(T3)`, `C: RL(T3)` |
| `t=9` | $T_3$: `W(A)` | **Promote `RL(A) -> WL(A)`** ($T_3$ is in growing phase AND sole holder of `RL(A)` $\to$ OK!) | `A: WL(T3)`, `C: RL(T3)` |
| `t=10`| $T_3$: `Commit` | Release `WL(A)`, `RL(C)` | *(empty)* |

- Every lock acquisition and promotion obeys Strict 2PL (both Rigorous 2PL and BHG write-only Strict 2PL) with zero conflicts!

**3. Backward-Validation OCC: NO — $T_1$ and $T_2$ commit, but $T_3$ FAILS VALIDATION and ABORTS!**
- Read/Write sets & intervals:
  - $T_1$: active `[t=2..4]`, $RS(T_1) = \{A\}$, $WS(T_1) = \{B\}$.
  - $T_2$: active `[t=5..7]`, $RS(T_2) = \{B\}$, $WS(T_2) = \{C\}$.
  - $T_3$: active `[t=1..10]`, $RS(T_3) = \{A, C\}$, $WS(T_3) = \{A\}$.
- **Validation Trace:**
  1. **$T_1$ validates at `t=4`:** No transaction committed during `[2..4]` $\implies$ **$T_1$ COMMITS**.
  2. **$T_2$ validates at `t=7`:** $T_1$ committed at `t=4`, *before* $T_2$ started at `t=5` (non-overlapping, Condition 1 holds) $\implies$ **$T_2$ COMMITS**.
  3. **$T_3$ validates at `t=10`:** Transactions committed *after* $T_3$ started (`t=1`) are **$T_1$** (`t=4`) and **$T_2$** (`t=7`):
     - Against $T_1$: $RS(T_3) \cap WS(T_1) = \{A, C\} \cap \{B\} = \emptyset$ $\implies$ PASS.
     - Against $T_2$: $RS(T_3) \cap WS(T_2) = \{A, C\} \cap \{C\} = \{C\} \neq \emptyset$ $\implies$ **FAIL!**
     - **$T_3$ ABORTS** (must discard private write to $A$ and restart)!
- **Key Insight:** Even though $T_3$ happened to read `C` at `t=8` *after* $T_2$ committed at `t=7` (making the schedule genuinely serializable!), standard Kung–Robinson backward validation only tracks the *set* $RS(T_3)$ (not per-read timestamps), so it conservatively rejects $T_3$ — illustrating why OCC can suffer **false aborts** on long-running transactions!

#### Part (b): Modified Timestamp Ordering (Ignoring `read-TS(O)` on Writes)

- **Verdict:** **NO — Serial Equivalence is VIOLATED.**
- **Minimal Counter-Example (1 object $X$, 2 transactions $T_1, T_2$):**
  - Initial state: $X = 5$, `read-TS(X) = 0`, `write-TS(X) = 0`.
  - $T_1$ ($TS = 1$): `W(X, 99)` $\qquad$ $T_2$ ($TS = 2$): `R(X); R(X)`

| Step | Op | Protocol Check (Buggy TO) | Result & Object State |
| :--- | :--- | :--- | :--- |
| **1** | $T_2$ (`TS=2`): `R(X)` | `TS(T2)=2 >= W-TS(X)=0` $\to$ **PASS** | Returns **`5`**; `R-TS(X) := 2`, `W-TS(X) = 0`. |
| **2** | $T_1$ (`TS=1`): `W(X, 99)` | Buggy check ONLY `TS(T1)=1 >= W-TS(X)=0` $\to$ **PASS** *(ignores `R-TS(X)=2 > 1`!)* | Writes $X = 99$; `W-TS(X) := 1`, `R-TS(X) = 2`. |
| **3** | $T_2$ (`TS=2`): `R(X)` | `TS(T2)=2 >= W-TS(X)=1` $\to$ **PASS** | Returns **`99`**! |

- **Contradiction:** Conflict pairs on $X$ give $T_2$'s first `R(X)` $\to$ $T_1$'s `W(X)` ($T_2 \to T_1$) AND $T_1$'s `W(X)` $\to$ $T_2$'s second `R(X)` ($T_1 \to T_2$) — cycle **$T_2 \to T_1 \to T_2$**! $T_2$ observed a non-repeatable read (`5`, then `99`), which is impossible in both $(T_1; T_2)$ (reads `99, 99`) and $(T_2; T_1)$ (reads `5, 5`). **NOT serially equivalent!**

> **Rubric Check (Q5):** (a) Correctly identify R–R on `A` as non-conflicting and find `T1 -> T2 -> T3`; show `RL(A) -> WL(A)` promotion succeeds at `t=9` in Strict 2PL; catch $RS(T_3) \cap WS(T_2) = \{C\} \ne \emptyset$ causing $T_3$ to abort in backward-validation OCC. (b) Any valid 1-object or 2-object trace where older $T_1$ overwrites an object already read by younger $T_2$, forming cycle $T_2 \to T_1 \to T_2$.

---

### Solution — Q6: Apache Storm XOR Acking & AFS vs. NFSv3 Crash Consistency

#### Part (a): Apache Storm 64-Bit XOR Tuple-Tree Acking

Binary helper:
- `R  = 0x1A = 0001 1010`
- `T1 = 0x2B = 0010 1011`
- `T2 = 0x3C = 0011 1100`
- `T3 = 0x4D = 0100 1101`

**1. Normal Execution Trace:**

| Step | Action | Value Sent to Acker | New `ack_val` (Symbolic) | New `ack_val` (Hex) |
| :--- | :--- | :--- | :--- | :---: |
| **(i)** | Spout emits `R` (`0x1A`) | `R` (`0x1A`) | `0 XOR R = R` | **`0x1A`** |
| **(ii)** | Bolt A emits `T1, T2` & acks `R` | `R XOR T1 XOR T2` (`0x0D`) | `R XOR (R XOR T1 XOR T2) = T1 XOR T2` | **`0x17`** |
| **(iii)** | Bolt B emits `T3` & acks `T1` | `T1 XOR T3` (`0x66`) | `(T1 XOR T2) XOR (T1 XOR T3) = T2 XOR T3` | **`0x71`** |
| **(iv)** | Bolt C (leaf) acks `T2` | `T2` (`0x3C`) | `(T2 XOR T3) XOR T2 = T3` | **`0x4D`** |
| **(v)** | Bolt D (leaf) acks `T3` | `T3` (`0x4D`) | `T3 XOR T3 = 0` | **`0x00`** (**DONE!**) |

*(At Step (v), `ack_val == 0x00` $\implies$ Acker deletes the entry and sends a completion message to the Spout!)*

**2. Bug Analysis — Bolt C Acks `T2` Twice Before Bolt D Finishes `T3`:**
Continuing from Step (iii) where `ack_val = T2 XOR T3 = 0x71`:
- **1st `ack(T2)` (`0x3C`):** `ack_val = (T2 XOR T3) XOR T2 = T3` = **`0x4D`**.
- **2nd (duplicate) `ack(T2)` (`0x3C`):** `ack_val = T3 XOR T2 = 0x4D XOR 0x3C` = **`0x71`**. *(Because XOR is self-inverse, the duplicate ack **re-inserts `T2`** into `ack_val`!)*
- **Bolt D finishes & calls `ack(T3)` (`0x4D`):** `ack_val = (T3 XOR T2) XOR T3 = T2` = **`0x3C` ($\neq 0$!)**.

**Consequence:**
- Even though every tuple in the tree actually succeeded, `ack_val` is permanently stuck at `0x3C` (`T2 != 0`) because no third ack of `T2` will ever arrive.
- The Acker **never** notifies the Spout of completion; the root tuple's entry sits in Acker memory until `TOPOLOGY_MESSAGE_TIMEOUT_SECS` (default **30 s**) expires.
- On timeout, Storm declares `R` **failed** and the Spout **replays `R`** from scratch — causing unnecessary duplicate processing (under Storm's at-least-once semantics) and temporary memory overhead!

#### Part (b): Concurrent Clients & Server Crash — AFS vs. NFSv3

| Time | Event | **(1) AFS (`Vice` / `Venus`)** | **(2) NFSv3 (`t = 30s`, server delayed-write)** |
| :--- | :--- | :--- | :--- |
| `t=0s` | `C1, C2` `open(F)` + `read(F)` | Both fetch whole `"V0"` to local disk; `Vice` grants **callbacks** to `C1` & `C2`. Both read **`"V0"`**. | Both fetch block `"V0"` (`Tc=0, Tm_c=0`; `Tm_s=0`). Both read **`"V0"`**. |
| `t=5s` | `C1` writes `"V1"`, `close(F)` | `C1` uploads whole `"V1"` to `Vice` (persisted to disk). **`Vice` breaks `C2`'s callback.** (`C1` keeps valid callback for `"V1"`.) | `C1` flushes `"V1"` to server **RAM** (`Tm_s=5`, NOT yet on disk). `C1` cache: `"V1"`, `Tc=5, Tm_c=5`. |
| `t=10s` | `C2` seeks 0, `read(F)` *(still open)* | Callback break does **not** disturb `C2`'s already-open local file copy (close-to-open!). `C2` reads **`"V0"`** (0 RPCs). | Freshness check: `T - Tc = 10 - 0 = 10s < 30s` $\implies$ cache hit (0 RPCs). `C2` reads stale **`"V0"`**. |
| `t=12s` | `C2` writes `"V2"`, `close(F)` | `C2` uploads whole `"V2"` to `Vice` (persisted to disk). **`Vice` breaks `C1`'s callback.** **Last-closer-wins:** `Vice` holds **`"V2"`**. | `C2` flushes `"V2"` to server **RAM** (`Tm_s=12`, NOT yet on disk). Server RAM holds `"V2"`; disk still holds `"V0"`! |
| `t=20s` | `C1` `open(F)` + `read(F)` | `C1`'s callback was **broken** at `t=12s` $\implies$ `Venus` fetches fresh **`"V2"`** + new callback. `C1` reads **`"V2"`**. | Pure freshness check: `T - Tc = 20 - 5 = 15s < 30s` $\implies$ cache hit! `C1` reads stale **`"V1"`**. *(Note: real-world Linux NFSv3 with forced `getattr` on `open()` would fetch `"V2"` with `Tc=20, Tm_c=12`.)* |
| `t=25s` | **Server `S` crashes & reboots (`t=26s`)** | **`Vice` loses its volatile RAM callback table** (heavy stateful recovery: clients detect reboot via probes and must revalidate cached files & re-establish callbacks). Disk file **`"V2"` survives**. | **Trivial stateless recovery** (no callback table to rebuild; clients retry RPCs). **HOWEVER, unflushed server RAM writes (`"V1"`, `"V2"`) are LOST!** Disk reverts `S` to **`"V0"` (`Tm_s = 0`)**! |
| `t=60s` | `C1` `read(F)` (+ fresh `open`+`read`) | Open handle reads local **`"V2"`**; fresh `open(F)` revalidates with `Vice`, confirms `"V2"` matches, renews callback, reads **`"V2"`**. | Freshness check: `T - Tc = 60 - 5 = 55s >= 30s` $\implies$ `C1` sends `getattr`, gets `Tm_s = 0 != Tm_c (5)` $\implies$ invalidates cache, fetches **`"V0"`**! *(Time moves backward!)* |
| **Final `S`** | **File on server at `t=60s`** | **`"V2"`** | **`"V0"`** *(under delayed-write)* |

- **Server Write-Through Note (NFS):** If the NFS server used **write-through** caching (flushing to disk before replying to writes, as required by strict NFSv2), `"V2"` (`Tm_s = 12`) would survive the `t=25s` crash, so at `t=60s` `C1`'s `getattr` would see `Tm_s (12) != Tm_c (5)` and fetch **`"V2"`** (final server state = `"V2"`).

> **Rubric Check (Q6):** (a) Verify exact hex arithmetic (`0x1A -> 0x17 -> 0x71 -> 0x4D -> 0x00`), show double-ack re-introducing `T2` so final `ack_val = 0x3C != 0`, and state timeout + Spout replay. (b) Show exact values at `t=0, 10, 20, 60s` for both AFS and NFSv3; contrast Vice's lost volatile callback table (with persisted `"V2"`) against NFS's trivial stateless recovery (with lost delayed-write RAM data reverting to `"V0"`).

---

### Solution — Q7: Cumulative Pre-Midterm — Chord DHT, Cassandra Quorums & Vector Clocks

#### Part (a): 4-Bit Chord Ring ($m = 4$, Active Peers $\{1, 4, 9, 12, 14\}$)

Ring successors: `1 -> 4 -> 9 -> 12 -> 14 -> 1`.

**1. Finger Table of Peer `1`** ($\text{start}(i) = (1 + 2^i) \bmod 16$):

| Row `i` | `start(i) = (1 + 2^i) mod 16` | `finger[i] = successor(start(i))` |
| :---: | :---: | :---: |
| `0` | `(1 + 1) mod 16 = 2` | **`4`** |
| `1` | `(1 + 2) mod 16 = 3` | **`4`** |
| `2` | `(1 + 4) mod 16 = 5` | **`9`** |
| `3` | `(1 + 8) mod 16 = 9` | **`9`** |

Finger table of `1`: **`[4, 4, 9, 9]`**.

**2. Hop-by-Hop Trace of `find_successor(13)` from Peer `1`:**
*(Helper finger table of `9`: starts `10, 11, 13, 1` $\implies$ `[12, 12, 14, 1]`.)*
- **At Peer `1`:**
  1. *Successor check:* Is `13` $\in (1, 4]$? **No.**
  2. *Finger jump:* Distinct fingers of `1` are `{4, 9}`. Both strictly precede `13` clockwise from `1`; farthest without overshooting `13` is **`9`** $\implies$ forward to **`9`**.
- **At Peer `9`:**
  1. *Successor check:* Is `13` $\in (9, 12]$? **No.**
  2. *Finger jump:* Distinct fingers of `9` are `{12, 14, 1}`. `14` and `1` overshoot `13` clockwise from `9`; farthest strictly preceding `13` is **`12`** $\implies$ forward to **`12`**.
- **At Peer `12`:**
  1. *Successor check:* Is `13` $\in (12, 14]$? **YES!** Forward via successor pointer to **`14`** (owner of key `13`).
- **Final Routing Path:** **`1 -> 9 -> 12 -> 14`** (3 hops).

**3. Silent Crash of Peer `12` Before Stabilization:**
- The lookup still reaches peer `9`, whose `successor` pointer (`finger[0]`) and `finger[1]` both point to dead peer `12`.
- **(i) Single successor pointer only:** `9` tries to forward to `12` and times out. Because `9`'s remaining fingers (`14`, `1`) overshoot `13`, `9` cannot route around `12` $\implies$ **lookup FAILS / stalls** (and keys `(9, 12]` stored only on `12` are lost).
- **(ii) Standard Chord with successor list ($r = 2\log N$):** `9` stores successor list `[12, 14, 1, ...]`. Detecting `12` is unresponsive, `9` falls back to its next live successor **`14`**. Now `9`'s successor check tests `13` $\in (9, 14]$ $\implies$ **YES**, forwarding directly to **`14`** (lookup succeeds in 2 hops: `1 -> 9 -> 14`!). Periodic `stabilize()` repairs `9`'s successor pointer to `14`, `fix_fingers()` refreshes stale fingers, and key replication on successors preserves keys `(9, 12]`.

#### Part (b): Cassandra Quorums ($N = 5$) & Vector Clocks

**1. Comparing $(W = 2, R = 3)$ vs. $(W = 3, R = 3)$ for $N = 5$:**
- **$(W = 2, R = 3)$:**
  - *(i) Read-your-writes / strong consistency:* **NOT guaranteed!** $W + R = 2 + 3 = 5 \not> 5$. A client writing `x = 1` to $\{S_1, S_2\}$ and immediately reading from disjoint $\{S_3, S_4, S_5\}$ reads stale `x = 0`.
  - *(ii) Concurrent write overlap:* **NOT guaranteed!** $2W = 4 \not> 5$; two concurrent writes can hit disjoint pairs $\{S_1, S_2\}$ and $\{S_3, S_4\}$.
- **$(W = 3, R = 3)$ (`QUORUM` / `QUORUM`):**
  - *(i) Read-your-writes / strong consistency:* **GUARANTEED** (assuming no failures / no clock-skew inversion), because $W + R = 6 > 5 \implies$ every read quorum intersects every write quorum in $\ge 1$ replica carrying the latest write.
  - *(ii) Concurrent write overlap:* **GUARANTEED**, because $2W = 6 > 5 \implies$ every two write quorums intersect in $\ge 1$ replica, totally ordering versioned writes.

**2. Why $W + R > N$ Alone Is NOT Enough Without $2W > N$ (Counter-Example with $N = 5, W = 2, R = 4$):**
- Here $W + R = 2 + 4 = 6 > 5$ ✓ (so a read *after* a single write always sees that write), **but** $2W = 4 \not> 5$ ✗!
- **Counter-example:** Initially all 5 replicas hold `(val=0, ver=0)`.
  1. Writer 1 contacts write quorum $\{S_1, S_2\}$, sees max version `0`, and writes `(val="A", ver=1)` to $\{S_1, S_2\}$.
  2. Concurrently, Writer 2 contacts disjoint write quorum $\{S_3, S_4\}$, also sees max version `0`, and writes `(val="B", ver=1)` to $\{S_3, S_4\}$.
  3. Now a subsequent reader contacting $R = 4$ replicas (e.g., $\{S_1, S_2, S_3, S_4\}$) observes **two distinct committed values (`"A"` and `"B"`) with the exact same highest version `ver = 1`** — no total order exists between them, breaking linearizable/strong consistency and losing an update!

**3. Vector Clock Concurrency Proof & Cassandra (LWW) vs. Dynamo/Riak:**
- **Concurrency Proof:** Compare $V_1 = [2, 0, 0]$ and $V_2 = [1, 1, 0]$ component-wise:
  - Slot 1: $V_1[1] = 2 > 1 = V_2[1] \implies V_1 \not\le V_2$.
  - Slot 2: $V_1[2] = 0 < 1 = V_2[2] \implies V_2 \not\le V_1$.
  - Since neither $V_1 \le V_2$ nor $V_2 \le V_1$, by vector clock isomorphism the two writes are **concurrent ($W_1 \parallel W_2$)**!
- **Conflict Resolution Contrast:**
  - **Cassandra (Last-Write-Wins, LWW):** Does **not** use vector clocks; attaches a physical wall-clock timestamp to each write and keeps only the write with the **highest physical timestamp**, silently discarding the other write (risks silent data loss and inverting causality if clocks are skewed).
  - **Dynamo / Riak (Vector Clocks):** Detects the incomparable vectors `[2, 0, 0]` and `[1, 1, 0]`, **preserves both values as siblings**, and returns both `"foo"` and `"bar"` to the client/application on the next read so the application can semantically merge them (e.g., shopping-cart union) and write back the reconciled value with merged vector `[2, 1, 0]`.

> **Rubric Check (Q7):** (a) Exact finger table `[4, 4, 9, 9]`, exact path `1 -> 9 -> 12 -> 14` with successor-check-first rule, contrast single-successor stall vs successor-list fallback to `14`. (b) Show both inequalities ($W+R>N$ and $2W>N$); give concrete disjoint-write counter-example for $(W=2, R=4)$ on $N=5$; prove $V_1 \parallel V_2$ via opposing slots; contrast Cassandra LWW vs Riak/Dynamo siblings.

---

## Part B Solutions — Official `ProvidedPracticeQuestions.md` (Official Q1–Q4)

### Solution — Official Q1: Modified Ricart–Agrawala (Using Current Clock $T_i$)

**Explicit Assumptions:**
- No process or link failures; reliable **FIFO** point-to-point message channels; every process entering CS executes for a finite duration and eventually calls `exit()` (sending `Reply` to all queued requests).
- Lamport clocks start at `0` and follow standard monotonicity: $+1$ on local/send events, and $T_i \leftarrow \max(T_i, T_j) + 1$ on message receipt.
- **Crucial Ambiguity to Address Explicitly:** The pseudocode does not specify whether $P_i$ applies Lamport's receive-clock update `T_i := max(T_i, T_j) + 1` **before** evaluating the `if` condition (**Sub-case A: update-before-compare**) or **after** evaluating the `if` condition (**Sub-case B: compare-before-update**). We analyze **both** sub-cases — the final verdicts (**Safety: NO, Liveness: YES, Causal Ordering: NO**) are identical in both!

#### 1. Safety (ME1): **NO — VIOLATED (in BOTH Sub-cases A and B!)**

- **Sub-case A (Update-before-compare):**
  Upon receiving `Req(T_j, j)`, $P_i$ first sets $T_i \leftarrow \max(T_i, T_j) + 1$, which strictly forces $T_i > T_j$. Therefore `(T_i, i) < (T_j, j)` is **always FALSE**!
  - *Minimal Counter-Example (2 processes $P_1, P_2$, init $T_1 = T_2 = 0$):*
    1. $P_1$ calls `enter()`: `state = Wanted`, $T_1 \leftarrow 1$, sends `Req(1, 1)` to $P_2$.
    2. Concurrently, $P_2$ calls `enter()`: `state = Wanted`, $T_2 \leftarrow 1$, sends `Req(1, 2)` to $P_1$.
    3. $P_1$ receives `Req(1, 2)`, updates $T_1 = \max(1,1)+1 = 2$. Checks `(2, 1) < (1, 2)` $\implies$ **FALSE** $\implies$ sends `Reply` to $P_2$.
    4. $P_2$ receives `Req(1, 1)`, updates $T_2 = \max(1,1)+1 = 2$. Checks `(2, 2) < (1, 1)` $\implies$ **FALSE** $\implies$ sends `Reply` to $P_1$.
    5. Both collect all $N-1 = 1$ replies and **enter the CS simultaneously** $\implies$ **Safety VIOLATED!**

- **Sub-case B (Compare-before-update):**
  Even if $P_i$ compares using its pre-receipt current clock $T_i$ before applying `max(T_i, T_j) + 1`, local events (or other incoming messages) while `Wanted` advance $T_i$ past $T_{\text{req},j}$!
  - *Minimal Counter-Example (2 processes $P_1, P_2$, init $T_1 = T_2 = 0$):*
    1. $P_1$ calls `enter()`: `state = Wanted`, $T_1 \leftarrow 1$, sends `Req(1, 1)` to $P_2$.
    2. $P_2$ executes 1 local event ($T_2 = 1$), then calls `enter()`: `state = Wanted`, $T_2 \leftarrow 2$, sends `Req(2, 2)` to $P_1$.
    3. While `Req(2, 2)` is in transit to $P_1$, $P_1$ executes **2 local events**, advancing its current clock to **$T_1 = 3$**!
    4. $P_2$ receives `Req(1, 1)` while $T_2 = 2$: compares `(2, 2) < (1, 1)` $\implies$ **FALSE** $\implies$ $P_2$ sends `Reply` to $P_1$.
    5. $P_1$ receives `Req(2, 2)` while $T_1 = 3$: compares `(3, 1) < (2, 2)` $\implies$ **FALSE** $\implies$ $P_1$ sends `Reply` to $P_2$.
    6. Both receive their `Reply` and **enter the CS simultaneously** $\implies$ **Safety VIOLATED!**

#### 2. Liveness (ME2): **YES — GUARANTEED (in BOTH Sub-cases A and B!)**

We prove both **deadlock-freedom** and **starvation-freedom** under the stated assumptions (no failures, reliable delivery, finite CS execution):

- **Under Sub-case A (Update-before-compare):**
  Since `(T_i, i) < (T_j, j)` is always false after the clock update, a `Wanted` process **never** defers any request. A request is deferred *only* by a `Held` process, which does not wait for any reply and exits CS in finite time, immediately replying to every queued request. Thus no wait-for cycle can form and every request completes in finite time.

- **Under Sub-case B (Compare-before-update):**
  1. **No Deadlock (Proof by Contradiction):**
     Suppose for contradiction there is a wait-for cycle of `Wanted` processes $P_{i_1} \to P_{i_2} \to \dots \to P_{i_k} \to P_{i_1}$, where $P_a \to P_b$ means $P_a$ is blocked waiting for a reply that $P_b$ (while `Wanted`) deferred. *(A `Held` process cannot belong to a wait-for cycle because it waits on no one and exits in finite time.)*
     - For $P_b$ to defer $P_a$'s request `Req(T_req_a, a)` while `Wanted`, $P_b$'s current clock $T_b^{\text{cur}}$ at receipt time must have satisfied:
       $$(T_b^{\text{cur}}, b) < (T_{\text{req},a}, a)$$
     - Because Lamport clocks are **monotonically non-decreasing**, $P_b$'s current clock at any moment *after* sending its own request `Req(T_req_b, b)` satisfies $T_{\text{req},b} \le T_b^{\text{cur}}$, hence:
       $$(T_{\text{req},b}, b) \le (T_b^{\text{cur}}, b) < (T_{\text{req},a}, a)$$
     - Chaining this strict inequality around the entire cycle gives:
       $$(T_{\text{req},i_1}, i_1) < (T_{\text{req},i_k}, i_k) < \dots < (T_{\text{req},i_2}, i_2) < (T_{\text{req},i_1}, i_1)$$
     - **Contradiction!** Because `<` on `(timestamp, pid)` is a strict total order, no deadlock cycle can ever form!
  2. **No Starvation:**
     Consider any process $P_i$ that enters `Wanted` with fixed request timestamp $T_{\text{req},i}$ and multicasts `Req(T_req_i, i)`:
     - *Finite receipt:* By reliable delivery, every other process $P_j$ receives `Req(T_req_i, i)` in finite time and updates its clock $T_j \leftarrow \max(T_j, T_{\text{req},i}) + 1 > T_{\text{req},i}$.
     - *No future deferrals:* Once all $N - 1$ peers have received `Req(T_req_i, i)`, **every** new request created anywhere thereafter has $T_{\text{req,new}} > T_{\text{req},i}$ (and hence $T^{\text{cur}} \ge T_{\text{req,new}} > T_{\text{req},i}$), so **no future request can ever defer $P_i$**.
     - *Finite blocker set $S$:* Only the finite set $S$ of requests already active before that time (at most $N - 1$ requests, each with fixed timestamp $\le T_{\text{req},i}$ or currently `Held`) can hold up $P_i$.
     - *Induction on $|S|$:* By the deadlock-freedom inequality above, the active request in $S$ with the smallest `(T_req, pid)` cannot be deferred by any `Wanted` process — only by currently `Held` processes, which exit in finite time. Repeating by induction on $|S|$, every blocker in $S$ enters and exits CS in finite time, flushing its deferred queue and sending `Reply` to $P_i$. Thus $P_i$ is **guaranteed** to enter CS in finite time! $\blacksquare$

#### 3. Causal Ordering (ME3): **NO — VIOLATED (in BOTH Sub-cases A and B, even with FIFO channels!)**

- **Minimal FIFO-Preserving Counter-Example (3 processes $P_1, P_2, P_3$, init all clocks `0`):**
  1. $P_1$ calls `enter()` (request event $R_1$): `state = Wanted`, $T_1 \leftarrow 1$, multicasts `Req(1, 1)` to $P_2$ and $P_3$.
     - `Req(1, 1)` reaches $P_3$ quickly ($P_3$ is `Released`: updates $T_3 = 2$, sends `Reply` to $P_1$).
     - `Req(1, 1)` on channel $P_1 \to P_2$ is slow (still in flight).
  2. After receiving `Req(1, 1)`, $P_3$ sends an application message $m$ to $P_2$ ($T_3 \leftarrow 3$, carries `3`).
  3. $P_2$ receives $m$ *before* $P_1$'s slow `Req(1, 1)` arrives (all pairwise channels remain strictly FIFO!), updating $T_2 = \max(0, 3) + 1 = 4$.
  4. $P_2$ calls `enter()` (request event $R_2$): note that **$R_1 \to \text{recv}_{P_3}(\text{Req}) \to \text{send}_{P_3}(m) \to \text{recv}_{P_2}(m) \to R_2$**, so **$R_1 \to R_2$**! $P_2$ sets $T_2 \leftarrow 5$ and multicasts `Req(5, 2)` to $P_1$ and $P_3$.
  5. $P_3$ is `Released` and immediately sends `Reply` to $P_2$.
  6. Meanwhile, while waiting for $P_2$, $P_1$ executes 5 local events advancing its current clock to **$T_1 = 6$**.
  7. `Req(5, 2)` arrives at $P_1$ (still `Wanted`):
     - Under Sub-case A: $T_1 \leftarrow 7$, `(7, 1) < (5, 2)` is **FALSE**.
     - Under Sub-case B: current `(6, 1) < (5, 2)` is **FALSE**.
     - In **both** sub-cases, $P_1$ immediately sends `Reply` to $P_2$ (queued behind `Req(1, 1)` on FIFO channel $P_1 \to P_2$).
  8. **FIFO-Preserving Arrival at $P_2$:** Because channel $P_1 \to P_2$ is FIFO:
     - $P_1$'s `Req(1, 1)` arrives at $P_2$ *first* (while $P_2$ is `Wanted` with $T_2 = 5$). In both Sub-case A ($T_2 \leftarrow 6$, `(6, 2) < (1, 1)` is FALSE) and Sub-case B (`(5, 2) < (1, 1)` is FALSE), $P_2$ sends `Reply` to $P_1$ on $P_2 \to P_1$.
     - Immediately afterward, $P_1$'s `Reply` arrives at $P_2$ (strictly obeying FIFO on $P_1 \to P_2$!). *(corrected 2026-12-11: was having $P_1$'s `Reply` overtake $P_1$'s `Req(1, 1)` on $P_1 \to P_2$, which violated the stated FIFO channel assumption; source T2, `03-content-election-raft-mutex.md` §3.1 & §3.3)*
  9. $P_2$ now holds replies from both $P_1$ and $P_3$, sets `state = Held`, and **enters (and can even finish) the CS while $P_2$'s `Reply` to $P_1$ is still in flight on $P_2 \to P_1$** — strictly BEFORE $P_1$ receives $P_2$'s `Reply` and enters CS!
  10. **Contradiction:** $R_1 \to R_2$, yet $P_2$ enters and finishes CS strictly before $P_1$ enters CS $\implies$ **Causal Ordering VIOLATED!** (All 6 directed channels strictly preserve FIFO.)

> **Rubric Check (Official Q1):** Explicitly state assumptions + both update-timing sub-cases; prove Safety = NO with concrete timestamp trace for both sub-cases; prove Liveness = YES via monotonicity inequality $T_{\text{req},b} \le T_b^{\text{cur}} < T_{\text{req},a}$ (no cycle) + finite-set induction (no starvation); prove Causal Ordering = NO with a valid happens-before chain $R_1 \to R_2$ where $P_2$ enters first (3-process trace cleanly respects FIFO!).

---

### Solution — Official Q2: Limited-Greedy Two-Phase Locking

#### Part (a): Serial Equivalence — **NO (VIOLATED)**

- **Assumptions:** Transactions execute under Limited-Greedy 2PL (growing phase, then shrinking phase in which a transaction may re-acquire at most 1 lock that it previously released). Works under both shared/exclusive locks and exclusive-only locks!
- **Minimal Counter-Example (1 object $X$, 2 transactions $T_1, T_2$, initial $X = 0$):**
  - $T_1$: `R(X); R(X)` $\qquad$ $T_2$: `W(X, 10)`

| Step | Transaction & Phase | Action | Lock Table | Conflict Edge Created |
| :--- | :--- | :--- | :--- | :--- |
| **1** | $T_1$ (Growing) | Acquire `RL(X)`, execute `R(X)` $\to$ **`0`** | `X: RL(T1)` | — |
| **2** | $T_1$ (Enters Shrinking) | **Release `RL(X)`** | *(empty)* | — |
| **3** | $T_2$ (Growing $\to$ Shrinking) | Acquire `WL(X)`, execute `W(X, 10)`, release `WL(X)`, commit | *(empty)* | `T1:R(X)` $\prec$ `T2:W(X)` $\implies$ **$T_1 \to T_2$** |
| **4** | $T_1$ (Shrinking — re-acquires **1** previously released lock!) | **Re-acquire `RL(X)`**, execute second `R(X)` $\to$ **`10`**, release `RL(X)`, commit | *(empty)* | `T2:W(X)` $\prec$ `T1:R(X)` $\implies$ **$T_2 \to T_1$** |

- **Rule Check:** $T_1$ strictly obeyed Limited-Greedy 2PL — after entering its shrinking phase (Step 2), it re-acquired **exactly 1** lock (`RL(X)`), which it had previously released.
- **Contradiction:** The Serialization Graph has a cycle **$T_1 \to T_2 \to T_1$**. $T_1$ read `0` then `10` (non-repeatable read), which cannot happen in either serial schedule $(T_1; T_2)$ ($T_1$ reads `0, 0`) or $(T_2; T_1)$ ($T_1$ reads `10, 10`). **Serial equivalence VIOLATED!**
*(Note: The exact same 4-step trace works with exclusive-only locks `L(X)` too!)*

#### Part (b): Can It Deadlock? — **YES (CAN DEADLOCK)**

- **Proof by Counter-Example:** Limited-Greedy 2PL permits every valid schedule of traditional 2PL (which already deadlocks in the growing phase), and even introduces shrinking-phase deadlocks.
- **Minimal Counter-Example (2 transactions $T_1, T_2$, 2 objects $X, Y$):**
  1. $T_1$ (growing phase): acquires `WL(X)`.
  2. $T_2$ (growing phase): acquires `WL(Y)`.
  3. $T_1$ (growing phase): requests `WL(Y)` $\implies$ blocks waiting for $T_2$ ($T_1 \to T_2$).
  4. $T_2$ (growing phase): requests `WL(X)` $\implies$ blocks waiting for $T_1$ ($T_2 \to T_1$).
- **Contradiction:** Circular wait **$T_1 \to T_2 \to T_1$** in the Wait-For Graph $\implies$ **Deadlock!**

> **Rubric Check (Official Q2):** (a) Verify the transaction actually releases the lock first, re-acquires at most one previously released lock, and creates a concrete SG cycle ($T_1 \to T_2 \to T_1$). (b) Show a clean 2-transaction, 2-object (or 1-object lock-conversion) wait-for cycle.

---

### Solution — Official Q3: Quorum-Modified 2PC vs. Raft/Paxos

#### 1. Is Quorum-Modified 2PC Correct? — **NO (INCORRECT — Violates Atomicity)**

- **Concrete Counter-Example (3 participants / shards $S_1, S_2, S_3$; majority quorum = 2):**
  Suppose a distributed transaction $T$ spans three database shards: debit \$100 from Account A on $S_1$, debit \$100 from Account B on $S_2$, and credit/update Account C on $S_3$ (or check a balance/foreign-key constraint on $S_3$).
  1. Coordinator $C$ sends `Prepare(T)` to $S_1, S_2, S_3$.
  2. $S_1$ and $S_2$ pass all local checks, WAL-log `<Prepared>`, and reply **`Vote-Yes`**.
  3. $S_3$ fails a local integrity constraint (e.g., insufficient funds, local OCC/lock validation abort, or disk error), logs `<Abort>`, sends **`Vote-No`**, and **unilaterally aborts** (discarding tentative updates and releasing locks).
  4. Under Quorum 2PC, $C$ receives `Vote-Yes` from $\{S_1, S_2\}$ (a majority quorum of 2/3!) and **immediately logs `<Commit>` and sends `Commit(T)`** to all servers.
  5. $S_1$ and $S_2$ permanently **commit** their debits, while $S_3$ has already **aborted**!
- **Contradiction:** $S_1, S_2$ committed while $S_3$ aborted $\implies$ **Atomicity (All-or-Nothing) VIOLATED!** *(Even if $S_3$ had merely crashed before preparing instead of voting `No`, upon recovery $S_3$ has no `<Prepared>` log record and cannot commit the lost tentative updates!)*

#### 2. Why Quorum Commit Works for Raft/Paxos, But Fails for 2PC

| Dimension | **Raft / Paxos (Consensus)** | **Two-Phase Commit (2PC)** |
| :--- | :--- | :--- |
| **Core Problem** | **State-Machine Replication** (agreeing on the same log/value) | **Distributed Atomic Commit** (all-or-nothing transaction across shards) |
| **Participant State** | **Homogeneous replicas** holding identical copies of the **same** data | **Heterogeneous shards/partitions** holding **different** disjoint data |
| **Veto Power** | **None:** replicas are interchangeable storage for the same command; any replica can apply the decided command | **Unilateral veto at every shard:** each shard validates its own local locks, constraints, and disk state — only shard $S_i$ knows if its sub-transaction can commit |
| **Why Majority Quorum Works / Fails** | **Works:** Any two majorities overlap ($Q_1 \cap Q_2 \ne \emptyset$), so once a majority persists a command, every future leader discovers it; any minority lagging/crashed replica simply **copies the missing log entries** on recovery | **Fails:** A majority of shards voting `Yes` says **nothing** about whether a minority shard voted `No` or crashed before logging tentative writes; a dissenting shard cannot "copy" another shard's state to commit its own aborted partition |

- **Real-World Bridge (e.g., Google Spanner):** Production systems get **both** high availability and atomicity by running **Paxos/Raft quorums inside each shard's replica group** (and for the coordinator) to tolerate crashes, while still requiring **unanimous 2PC across all participating shards** to guarantee Atomicity!

> **Rubric Check (Official Q3):** Verdict = NO; give a concrete $\ge 3$-participant counter-example showing majority `Yes` + minority `No`/abort $\implies$ Atomicity violated; clearly articulate **homogeneous replicas (identical state, catch-up via log)** vs. **heterogeneous shards (disjoint state, unilateral local veto)**.

---

### Solution — Official Q4: Lazy-Forwarding Chandy–Lamport (LFCL)

**Assumptions:** No process or channel failures, reliable **FIFO** point-to-point channels, strongly connected network graph.

#### 1. Safety / Correctness (If LFCL terminates, is the global state a consistent cut?): **YES — GUARANTEED.**

**Proof (by Contradiction):**
- Recall that a cut $C$ is **consistent** iff for all events $e, e'$, if $e \to e'$ and $e' \in C$, then $e \in C$.
- When each process $P_i$ records its local state $S_i$ upon receiving its first marker (or initiating), $S_i$ captures a prefix of $P_i$'s local event history — so same-process happens-before edges never leave $C$.
- Therefore, the only way $C$ could be inconsistent is if there exists some application message $m$ sent from $P_i$ to $P_j$ such that **$\text{send}(m) \notin C$** ($P_i$ sent $m$ *after* recording $S_i$) while **$\text{recv}(m) \in C$** ($P_j$ received $m$ *before* recording $S_j$).
- Suppose for contradiction that such a message $m$ exists:
  1. Since $\text{send}(m) \notin C$, $P_i$ already recorded its local state $S_i$ *before* sending $m$.
  2. By the **LFCL rule**, when $P_i$ goes to send an application message $m$ to $P_j$ after recording $S_i$, $P_i$ either already sent its outgoing `Marker` on channel $c_{ij}$ earlier, **or** piggybacks the `Marker` **immediately before** $m$ on channel $c_{ij}$. In both cases, `Marker` enters $c_{ij}$ strictly **before** $m$.
  3. Because channel $c_{ij}$ is **reliable FIFO**, `Marker` MUST arrive at $P_j$ strictly **before** $m$.
  4. When that `Marker` arrives at $P_j$, either $P_j$ has already recorded $S_j$ (from an earlier marker on another channel), or this is $P_j$'s first marker so $P_j$ immediately records $S_j$ before processing any later message on $c_{ij}$.
  5. In either case, $P_j$ records $S_j$ **before** $\text{recv}(m)$, which means $\text{recv}(m) \notin C$ — **contradiction!**
- **Channel State Accuracy:** Moreover, given that LFCL terminates, every incoming channel $c_{ij}$ eventually receives $P_i$'s marker. Because $P_j$ records every application message arriving on $c_{ij}$ *after* recording $S_j$ and *before* receiving $P_i$'s marker, FIFO guarantees the recorded channel state equals the exact set of messages with $\text{send}(m) \in C$ and $\text{recv}(m) \notin C$.
- Hence, whenever LFCL terminates, the recorded global state is **guaranteed to be a consistent cut**. $\blacksquare$

#### 2. Liveness (Is LFCL guaranteed to terminate?): **NO — NOT GUARANTEED.**

- **Minimal Counter-Example (2 processes $P_1, P_2$ connected by FIFO channels $c_{12}, c_{21}$):**
  1. $P_1$ initiates the LFCL snapshot: records local state $S_1$, starts recording incoming channel $c_{21}$, and sends its initial `Marker` on $c_{12}$ to $P_2$. *(Note: if the initiator itself also delays outgoing markers until its next application message, the snapshot hangs even earlier at Step 1 whenever $P_1$ sends no further application messages.)*
  2. $P_2$ receives its **first marker** on $c_{12}$: immediately records local state $S_2$ and marks $c_{12} = \langle\rangle$, then — by the **LFCL rule** — delays sending its outgoing `Marker` on $c_{21}$ back to $P_1$ until the next time $P_2$ sends an application message to $P_1$.
  3. Suppose the system is quiescent after this point (or $P_2$ simply never sends another application message to $P_1$ — e.g., $P_2$ has finished its work or is blocked waiting for a message from $P_1$).
  4. Because $P_2$ never sends an application message on $c_{21}$, $P_2$ **never sends `Marker` on $c_{21}$**.
  5. Consequently, $P_1$ never receives a marker on incoming channel $c_{21}$, records $c_{21}$ forever, and **LFCL never terminates!** *(corrected 2026-12-11: was relying solely on the initiator delaying its own outgoing marker, whereas `ProvidedPracticeQuestions.md` Q4 specifically states the delay triggers "when a process receives its first marker"; routing the initial marker to $P_2$ makes the counter-example hold under both initiator conventions; source T1, `ProvidedPracticeQuestions.md` Q4)*
- *(Generalization: Even in an active $N$-process system, if there exists **any** directed channel $c_{ij}$ over which $P_i$ sends no application message after recording $S_i$, $P_j$ will never receive $P_i$'s marker on $c_{ij}$ and will record $c_{ij}$ forever $\implies$ LFCL fails to terminate!)*

> **Rubric Check (Official Q4):** (1) Verdict = YES; prove by contradiction using LFCL's "marker piggybacked *before* next application message" + FIFO channel ordering to rule out $\text{send}(m) \notin C \land \text{recv}(m) \in C$, and note channel-state accuracy. (2) Verdict = NO; give a clean 2-process (or quiescent-channel) counter-example where $P_2$ receives its first marker and sends no future app message on $c_{21}$, so its return marker is never forwarded and the snapshot hangs forever.
