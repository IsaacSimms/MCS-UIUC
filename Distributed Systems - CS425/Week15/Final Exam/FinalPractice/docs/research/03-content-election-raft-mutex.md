---
topic: "Week 9 — Leader Election, Raft Consensus, and Distributed Mutual Exclusion"
weeks: [9]
exam_weight_tier: "primary-high-roi (post-midterm)"
researched: 2026-12-11
reconciled: 2026-12-11
confidence: high
sources:
  - "Week9/CoursePart2Overview/Lec1IntroToCloudComputingConceptsPrt2.md"
  - "Week9/Gen/cs425-w09-leader-election-mutual-exclusion.md"
  - "Week9/Gen/QuizNotes.md"
  - "Week9/Lesson 1 Leader Election/Lec1ElectionProblem.md"
  - "Week9/Lesson 1 Leader Election/Lec2RingLeaderElection.md"
  - "Week9/Lesson 1 Leader Election/Lec3ElectionInChubbyAndZookeeper.md"
  - "Week9/Lesson 1 Leader Election/Lec4BullyAlgo.md"
  - "Week9/Lesson 2/RaftNotes.md"
  - "Week9/Lesson 3 Mutual Exclusion/Lec1MutualExclusionBasics.md"
  - "Week9/Lesson 3 Mutual Exclusion/Lec2DistributedMutualExclusion.md"
  - "Week9/Lesson 3 Mutual Exclusion/Lec3Ricart-AgrawalaAlgo.md"
  - "Week9/Lesson 3 Mutual Exclusion/Lec4MaekawaAlgo.md"
  - "Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md"
  - "Ongaro & Ousterhout, 'In Search of an Understandable Consensus Algorithm (Extended Version)', USENIX ATC 2014"
  - "Ricart & Agrawala, 'An Optimal Algorithm for Mutual Exclusion in Computer Networks', CACM 24(1), 1981"
  - "Maekawa, 'A sqrt(N) Algorithm for Mutual Exclusion in Decentralized Systems', ACM TOCS 3(2), 1985"
  - "Sanders, 'The Information Structure of Distributed Mutual Exclusion Algorithms', ACM TOCS 5(3), 1987"
  - "Garcia-Molina, 'Elections in a Distributed Computing System', IEEE Trans. Computers C-31(1), 1982"
  - "Chang & Roberts, 'An Improved Algorithm for Decentralized Extrema-Finding in Circular Configurations of Processes', CACM 22(5), 1979"
  - "Burrows, 'The Chubby Lock Service for Loosely-Coupled Distributed Systems', OSDI 2006"
  - "Hunt, Konar, Junqueira & Reed, 'ZooKeeper: Wait-Free Coordination for Internet-Scale Systems', USENIX ATC 2010"
  - "Coulouris, Dollimore, Kindberg & Blair, Distributed Systems: Concepts and Design, 5th ed., §15.2–§15.3"
---

# Week 9 Deep Study Guide: Leader Election, Raft Consensus & Distributed Mutual Exclusion

## Exam ROI & Master Comparison Tables

> **Why this unit is Top-ROI for the CS 425 Final:**
> 1. **Direct match to official practice questions:** `ProvidedPracticeQuestions.md` **Q1** tests a modified Ricart–Agrawala protocol (swapping request timestamp $T_{\text{req}}$ for current Lamport clock $T_i$), and **Q3** explicitly asks why **Raft/Paxos** can commit on a majority quorum while **2PC** cannot.
> 2. **Proof & counter-example goldmine:** Indy's favorite final-exam pattern is *"we tweaked one line of Ring / Bully / Raft / Ricart–Agrawala / Maekawa — prove or disprove Safety, Liveness, and Ordering."*
> 3. **Exact message-count problems:** `QuizNotes.md` shows exact numerical tracing on Ring (`25`), Bully with multiple simultaneous failures (`95`), and concurrent Ricart–Agrawala (`24`).

---

### Master Table 1: Leader Election Algorithms

| Algorithm | Best-Case Messages | Worst-Case Messages | Turnaround Time (Msg Latencies) | Concurrent Initiators | Failure Handling & Network Model | Safety / Liveness |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Ring (Chang–Roberts, CS 425)** | **$2N$** (highest ID initiates) | **$3N - 1$** (clockwise *successor* of highest ID initiates)\* | $2N$ to $3N - 1$ hops | Tag with `initiatorId`; suppress lower-ID initiator runs $\Rightarrow O(N)$ | **No failures tolerated mid-run** (crash of would-be leader $\Rightarrow$ infinite loop); adding an FD hits FLP tradeoff | **Safe & Live** *only* if failure-free during run |
| **Modified Ring (Initiator-Tracked)** *(Quiz Q2)* | $2N$ | $3N - 1$ | $2N$ to $3N - 1$ hops | Same as Ring | Initiator must observe unmodified `Election` & emit `Elected`; if initiator crashes, run stalls forever | Safe (failure-free); **NOT Live** if initiator fails |
| **Bully** *(Garcia-Molina 1982)* | **$N - 2$** (2nd-highest detects failure $\to$ sends `Coordinator`) | **$O(N^2)$** ($\frac{N(N-1)}{2}$ `Election` msgs; see exact sum below) | Best: **1**; Worst: **5** msg times (incl. timeout $T$) | Higher IDs naturally suppress lower IDs via `OK` | Assumes **synchronous** network & accurate FD (Assumptions 8–9). Slow node / short $T$ $\Rightarrow$ **2 leaders!** | **Safe & Live** *only* in synchronous model; **unsafe** under false suspicion, **not live** if async |
| **Chubby** *(Burrows 2006)* | $O(N)$ per ballot (typically $N=5$, quorum $3$) | Unbounded under contention / partitions | Typ. **4–6 s** failover (up to ~30 s) | Paxos ballots + majority quorum ($\lfloor N/2 \rfloor + 1$) | Tolerates $< N/2$ crashes; **master lease** renewed while holding majority | **Always Safe** (quorum intersection); **Eventually Live** |
| **ZooKeeper** *(Hunt et al. 2010)* | Client recipe: $O(1)$ per failover (watch $z_{i-1}$); Zab FLE: $O(N^2)$ rounds | Client recipe: $O(1)$ wakes per crash (no herd); Zab: unbounded if partitioned | Fast failover via ephemeral session timeout | Client: **lowest** seq znode wins; Internal Zab FLE: **highest** `(epoch, zxid, sid)` | Tolerates $< N/2$ ensemble crashes; ephemeral znodes auto-delete on client crash | **Always Safe**; **Eventually Live** |

*\*Chang & Roberts (1979) original paper counts **all $N$ processes initiating** and **election phase only** (no `Elected` announcement): best $2N-1$, average $O(N \log N)$, worst $N(N+1)/2$. On CS 425 exams, single-initiator + `Elected` ($2N$ / $3N-1$) is the default unless stated otherwise (`cs425-w09-leader-election-mutual-exclusion.md`, L22–25).*

---

### Master Table 2: Distributed Mutual Exclusion Algorithms

> **CS 425 / Coulouris §15.2 Exact Metric Definitions (Memorize These!):**
> - **Bandwidth:** Total messages sent per CS `enter()` and `exit()` (CS 425 often lists *enter / exit* separately).
> - **Client Delay:** Time from calling `enter()` to entering the CS **when no other process is in or waiting for the CS** (uncontended latency).
> - **Synchronization Delay:** Time from one process calling `exit()` to the **next waiting process** entering the CS (handoff latency; determines max throughput).

| Algorithm | Bandwidth (Enter / Exit / Total) | Client Delay (Uncontended) | Sync Delay (Exit $\to$ Next Enter) | Safety (ME1) | Liveness (ME2) | Causal Order (ME3) | Key Weakness / Failure Mode |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **Central Server** | **2** enter (`Req`+`Grant`) / **1** exit (`Rel`) = **3 total** | **2** msg times (1 RTT) | **2** msg times (`Rel` + `Grant`) | Yes | Yes (no crash) | **No** (server arrival FIFO $\neq$ causal) | Single point of failure (SPOF) & server bottleneck |
| **Token Ring** | **1** by requester, **$1 \dots \infty$** system-wide (idle spinning) / **1** exit | **0 to $N$**\* (0 if holding token; $N$ if just passed) | **1 to $N-1$**\* (hops to next waiter) | Yes | Yes (no crash) | **No** (ring order) | Continuous idle bandwidth; **token loss** or node crash breaks ring |
| **Ricart–Agrawala** *(1981)* | **$2(N-1)$** total ($N-1$ `Req` + $N-1$ `Reply`; or $N$ w/ HW multicast)\*\* | **2** msg times (1 parallel RTT) | **1** msg time (direct deferred `Reply`) | Yes | Yes (no crash) | **Yes** (total order on `(T_req, i)`) | **1 silent crash blocks everyone**; $O(N)$ bandwidth |
| **Maekawa** *(1985)* | **$2\sqrt{N}$** enter / **$\sqrt{N}$** exit = **$3\sqrt{N}$** total (exact: $3(K-1)$ excl. self; $5(K-1)$ w/ deadlock fix) | **2** msg times (1 parallel RTT to $V_i$) | **2** msg times (`Rel` to voter + `Reply` to waiter) | Yes ($V_i \cap V_j \neq \emptyset$) | **NO** (basic **deadlocks!**); **Yes** w/ `FAILED`/`INQUIRE`/`YIELD` | **No** (basic) | Basic version **deadlocks**; crash of any voter in $V_i$ stalls $P_i$ |

*\*Metric convention note: CS 425 L18 states Ring client delay = `0 to N` and sync delay = `1 to N-1`. Coulouris §15.2 sometimes writes `0 to N-1` client delay and `1 to N` sync delay (if the same node immediately re-requests). Always write the 1-line justification on an exam.*
*\*\*Ricart–Agrawala exit note: CS 425 L18's slide table lists `2(N-1)` enter and `N-1` exit (worst-case deferred replies flushed on exit), **NOT** $3(N-1)$ total! Those deferred replies are already the $N-1$ replies counted in the next requesters' `2(N-1)` budget (`QuizNotes.md`, Q9).*

---

## Section 1: Leader Election

### 1.1 Problem Specification & Impossibility (FLP Link)

**System Model (`Lec1ElectionProblem.md`):**
- $N$ processes with unique IDs (or comparable attributes: ID, IP, uptime, CPU) and eventually delivered messages.
- Any process can call an election; a process calls at most one at a time; multiple processes may call concurrently.
- Result must **not** depend on who initiated the election.

**Correctness Properties (Coulouris §15.3; CS 425 L17):**
1. **Safety (E1):** For every non-faulty process $p_i$, `elected_i` $= \bot$ (`Null`) **or** `elected_i` $= P$, where $P$ is the **non-faulty** process with the largest attribute (highest ID). *(Electing a crashed process violates **safety**, not just liveness!)*
2. **Liveness (E2):** All processes participate and eventually every non-faulty process sets `elected_i` $\neq \bot$ (or crashes).

> **Exam Proof Hook — Election $\equiv$ Consensus $\Rightarrow$ FLP Applies:**
> Suppose you had a leader election algorithm that was both **safe and live** in an asynchronous system with $\ge 1$ crash failure. You could solve **binary consensus** by running leader election and having every process decide the least-significant bit of the elected leader's ID (or, to make it non-trivial, mapping each process's input bit or running on proposals). By **FLP (Fischer–Lynch–Paterson 1985)**, deterministic consensus is impossible in an asynchronous system with even one crash; therefore **no leader election protocol can guarantee both safety and liveness in an asynchronous crash-prone system** (`cs425-w09-leader-election-mutual-exclusion.md`, L39). Real systems (Chubby, ZooKeeper, Raft) guarantee **Safety always** and **Eventual Liveness**.

---

### 1.2 Ring-Based Election (Chang–Roberts, 1979)

Processes form a unidirectional logical ring: $p_i$ sends only clockwise to $p_{(i+1) \bmod N}$. Each process maintains `participant` $\in \{\text{false}, \text{true}\}$ and `elected` $\in \{\bot, \text{id}\}$.

```text
ALGORITHM: Chang–Roberts Ring Election (CS 425 L17 / Coulouris Fig. 15.10)
-------------------------------------------------------------------------
Init: participant_i = false; elected_i = null

To initiate election at p_i:
  participant_i = true
  send <Election, i> to clockwise neighbor

On receiving <Election, m> at p_i:
  1. if m > i:
       participant_i = true
       forward <Election, m>                        // larger ID always wins
  2. else if m < i and not participant_i:
       participant_i = true
       send <Election, i>                           // overwrite with own higher ID
  3. else if m < i and participant_i:
       drop message                                 // selective message extinction!
  4. else if m == i:                                // own ID completed full lap!
       elected_i = i
       participant_i = false
       send <Elected, i> to clockwise neighbor

On receiving <Elected, m> at p_i:
  if m != i:
    elected_i = m
    participant_i = false
    forward <Elected, m>
  else:
    stop                                            // announcement completed full lap
```

**Complexity Analysis (Single Initiator, CS 425 Convention):**
- **Best Case ($2N$ messages, $2N$ hops):** The highest-ID process $P_{\max}$ initiates. `Election(max)` circles once ($N$ hops), then `Elected(max)` circles once ($N$ hops) $= 2N$.
- **Worst Case ($3N - 1$ messages, $3N - 1$ hops):** The clockwise **successor** of $P_{\max}$ initiates!
  - Phase 1 (reaching $P_{\max}$): message travels clockwise $N - 1$ hops before hitting $P_{\max}$ (getting overwritten along the way by any monotonically increasing IDs).
  - Phase 2 ($P_{\max}$'s lap): $P_{\max}$ overwrites with its own ID and sends it $N$ hops back to itself.
  - Phase 3 (announcement): $P_{\max}$ sends `Elected(max)` for $N$ hops around the ring.
  - **Total:** $(N - 1) + N + N = \mathbf{3N - 1}$.

**Worked Trace (`QuizNotes.md` Q1):**
- Clockwise ring ($N = 9$): `10 → 3 → 2 → 4 → 7 → 6 → 8 → 9 → 5 → (back to 10)`.
- Initiator = `2`. Hop-by-hop:
  - `2` emits `E(2)` $\to$ `4` emits `E(4)` $\to$ `7` emits `E(7)` $\to$ `6` forwards `E(7)` $\to$ `8` emits `E(8)` $\to$ `9` emits `E(9)` $\to$ `5` forwards `E(9)` $\to$ `10` (7 hops so far!).
  - `10` overwrites with `E(10)` and sends it **9 hops** around the ring back to `10`. Total election msgs $= 7 + 9 = 16$.
  - `10` emits `Elected(10)` for **9 hops** around the ring back to `10`.
  - **Grand Total:** $16 + 9 = \mathbf{25}$ messages! *(Shortcut formula: distance clockwise from initiator to $P_{\max}$ is $d = 7$, so total $= d + 2N = 7 + 18 = 25$!)*

**Concurrent Initiators & Failures:**
- **Multiple initiators:** Tag every message with `(initiatorId, maxId)`. Each node caches the highest `initiatorId` seen so far and drops messages from lower-ID initiators $\Rightarrow$ only the highest-ID initiator's run completes, keeping complexity $O(N)$ (`Lec2RingLeaderElection.md`, L30–34). *(Note: classic Chang–Roberts uses `participant_i` rule 3 above, which extinguishes lower-ID messages without needing `initiatorId`, giving worst-case $N(N+1)/2$ if all $N$ initiate in ascending ring order.)*
- **Failures during election:** If $P_{\max}$ crashes *after* emitting `Election(max)`, no node ever sees `m == i`, so `Election(max)` loops forever (**liveness violated**). Patching with a failure detector exposes FLP:
  - **Incomplete FD** (misses $P_{\max}$'s crash) $\Rightarrow$ dead node gets elected (**Safety violated**).
  - **Inaccurate FD** (falsely suspects live $P_{\max}$) $\Rightarrow$ endless re-elections (**Liveness violated**).

---

### 1.3 Bully Algorithm (Garcia-Molina, 1982)

**Assumptions:** Every process knows all process IDs and addresses; **synchronous system** where worst-case one-way message latency $T_{\text{trans}}$ and processing time $T_{\text{proc}}$ are bounded, giving timeout $T = 2T_{\text{trans}} + T_{\text{proc}}$ (one RTT + processing) (`cs425-w09-leader-election-mutual-exclusion.md`, L31–35; `Lec4BullyAlgo.md`).

```text
ALGORITHM: Bully Leader Election (Garcia-Molina 1982 / CS 425 L17)
------------------------------------------------------------------
Messages: Election, OK (Answer), Coordinator

When p_i detects coordinator has failed:
  if p_i has the highest ID in the system:
    send Coordinator(i) to all lower-ID processes; DONE
  else:
    send Election(i) to ALL processes with ID > i   // (CS 425: includes failed old leader!)
    wait up to timeout T for any OK reply:
      if NO OK received within T:
        send Coordinator(i) to all lower-ID processes; DONE
      else (received >= 1 OK):
        wait up to timeout T' for a Coordinator message
        if NO Coordinator received within T':
          restart election from top

On receiving Election(j) at p_i (where i > j):
  reply OK to p_j
  start own election (if not already running one)

On receiving Coordinator(k) at p_i:
  set elected_i = k
```

*(Why "Bully"? When a crashed highest-ID process recovers, it immediately runs an election and takes over from the healthy lower-ID coordinator.)*

**Exact Complexity Breakdown:**
- **Best Case:** Second-highest process ($P_{N-1}$) detects $P_N$'s failure (knowing $P_N$ is dead or timing out after 1 probe). In CS 425's formulation where $P_{N-1}$ already knows $P_N$ failed, it immediately sends **$N - 2$ `Coordinator` messages** in **1 message transmission time**.
- **Worst Case Messages ($O(N^2)$):** Lowest-ID process ($P_1$) detects failure. Every alive process $P_i$ sends `Election` to all higher IDs.
  - **Exact formula when $k$ highest processes ($N-k+1 \dots N$) have failed** and `Election` is sent to all higher IDs including failed ones (`QuizNotes.md` Q5 pattern):
    - `Election` msgs: $\sum_{i=1}^{N-k} (N - i)$
    - `OK` (`Answer`) msgs (only alive higher processes reply): $\sum_{i=1}^{N-k} (N - k - i) = \frac{(N-k)(N-k-1)}{2}$
    - `Coordinator` msgs (from highest survivor $N-k$ to lower IDs): $(N - k - 1)$
  - *Check against `QuizNotes.md` Q5 ($N = 12$, processes $9,10,11,12$ fail so $k = 4$, highest survivor $= 8$):*
    - `Election`: $11+10+9+8+7+6+5+4 = 60$
    - `OK`: $7+6+5+4+3+2+1 = 28$
    - `Coordinator`: $7$
    - **Total:** $60 + 28 + 7 = \mathbf{95}$ messages!
- **Worst-Case Turnaround Time = 5 Message Times** *(CS 425 L17 — do NOT confuse $O(N^2)$ messages with $O(1)$ time!)*:
  1. `Election` from lowest ID ($P_1$) to higher IDs (incl. $P_{N-1}$).
  2. `OK` from $P_{N-1}$ back to $P_1$.
  3. `Election` from $P_{N-1}$ to dead $P_N$.
  4. Timeout waiting for $P_N$ to reply.
  5. `Coordinator` from $P_{N-1}$ to all lower IDs.

**Critical Safety Failure Under Asynchrony / False Suspicion:**
Garcia-Molina's safety proof relies on **Assumptions 8 & 9**: if no reply arrives within $T$, the target *truly crashed*, and any paused node resets itself. In an asynchronous network (or if $T$ is set too short), a slow but **live** $P_N$ fails to reply in time $\Rightarrow$ $P_{N-1}$ crowns itself coordinator and broadcasts `Coordinator(N-1)` while $P_N$ is still acting as coordinator $\Rightarrow$ **two simultaneous leaders (Safety violated!)**.

---

### 1.4 Real-World Election: Chubby & ZooKeeper

Both systems abandon pure Ring/Bully and rely on **consensus + intersecting majority quorums** ($\lfloor N/2 \rfloor + 1$): **always safe, eventually live**.

#### Google Chubby (Burrows, OSDI 2006)
- **Architecture:** Small replica cell (typically $N = 5$ servers; quorum $= 3$; for $N = 6$, minimum quorum $= \mathbf{4}$ since two disjoint sets of 3 exist — `QuizNotes.md` Q3).
- **Election & Safety:** Servers run **Paxos**. Each server votes for at most one master per ballot. Any two majorities overlap in $\ge 1$ server, so two masters cannot be elected simultaneously.
- **Master Lease:** Winning votes include a promise not to elect another master for a **master lease** (a few seconds). The master renews its lease continuously as long as it holds a majority. If it crashes, the lease expires and a new election completes in ~**4–6 s** (occasionally up to 30 s).
- **Lock Semantics Gotcha:** Chubby locks are **advisory** (not mandatory). To prevent stale clients with delayed packets from corrupting data after a lock handoff, Chubby uses **sequencers** (opaque token containing lock name, mode, and generation number verified by storage servers) and a **lock-delay** (up to 1 min grace hold after a client fails).

#### Apache ZooKeeper (Hunt et al., ATC 2010)
**Do NOT conflate ZooKeeper's two distinct election layers!**

| Layer | Mechanism | Who Wins? | Failure Detection / Anti-Herd |
| :--- | :--- | :--- | :--- |
| **1. Client Leader Election Recipe** *(applications built on ZK)* | Each candidate creates `/election/guid-n_` with flags **`EPHEMERAL \| SEQUENTIAL`**. (`guid` lets a client recognize its own znode if the ZK server crashed after `create()` before replying.) | **Lowest** sequence number (`n_00000001`). | Each candidate $i$ sets a watch **only on `znode_{i-1}`** (next-lower sequence number), NOT on the leader! When a node fails, its ephemeral znode disappears and wakes **exactly 1** client — **eliminating the herd effect**. |
| **2. Internal Ensemble Election** *(ZK servers electing their own Zab leader)* | **Fast Leader Election (FLE):** servers enter `LOOKING`, broadcast votes `(epoch, zxid, sid)`. Adopt any strictly higher vote tuple and rebroadcast until a **majority** agrees; then run Zab 2-phase sync (`NEW_LEADER` $\to$ majority `ACK` $\to$ `COMMIT`). | **Highest** `(epoch, zxid, sid)` lexicographically (most up-to-date log wins!). | Majority quorum + Zab atomic broadcast guarantees safety and crash recovery. |

---

## Section 2: Raft Consensus (Ongaro & Ousterhout, 2014)

Raft solves **Replicated State Machine (RSM) consensus**: a cluster of servers applies the exact same sequence of deterministic commands from a replicated log, staying consistent despite $< N/2$ crash failures (`RaftNotes.md`).

### 2.1 Core Building Blocks: States, Terms & Timeouts

- **Three Server States:**
  1. **Follower:** Passive; responds to RPCs from leaders/candidates. If `electionTimeout` elapses with no valid `AppendEntries` (heartbeat) or granted `RequestVote`, converts to Candidate.
  2. **Candidate:** Increments `currentTerm`, votes for self, resets timer, multicasts `RequestVote`. Becomes **Leader** on majority votes; reverts to **Follower** if it sees an `AppendEntries`/RPC with `term >= currentTerm`; starts new election on split-vote timeout.
  3. **Leader:** Sole acceptor of client commands; appends to local log and replicates via `AppendEntries`; sends periodic empty `AppendEntries` (**heartbeats**) to maintain authority and advance followers' `commitIndex`.
- **Terms (Logical Clock):** Monotonically increasing integers divided into elections + normal operation. **At most one leader per term** (*Election Safety*). Every RPC carries the sender's `term`:
  - If receiver's `currentTerm > rpc.term`: reject RPC.
  - If `rpc.term > currentTerm`: immediately update `currentTerm = rpc.term` and step down to **Follower**.
- **Randomized Election Timeouts:** Drawn uniformly at random (e.g., 150–300 ms) so one follower times out first and wins a majority before others start elections, preventing perpetual split-vote livelock.

---

### 2.2 Leader Election & the Up-to-Date Log Restriction

```text
RPC: RequestVote(term, candidateId, lastLogIndex, lastLogTerm) -> (currentTerm, voteGranted)
--------------------------------------------------------------------------------------------
Receiver (voter) grants vote iff ALL hold:
  1. term >= currentTerm
  2. votedFor == null OR votedFor == candidateId       // at most 1 vote per term (persisted!)
  3. Candidate's log is AT LEAST AS UP-TO-DATE as voter's log:
       (cand.lastLogTerm > voter.lastLogTerm)
       OR
       (cand.lastLogTerm == voter.lastLogTerm AND cand.lastLogIndex >= voter.lastLogIndex)
```

> **Why this restriction is non-negotiable:** Because a committed entry lives on a majority, and any new leader needs votes from a majority, the two majorities **must overlap** in at least one voter $V$ that holds the committed entry. The up-to-date check guarantees $V$ will reject any candidate whose log is stale relative to $V$, establishing **Leader Completeness**.

---

### 2.3 Log Replication, Log Matching & The Five Safety Invariants

```text
RPC: AppendEntries(term, leaderId, prevLogIndex, prevLogTerm, entries[], leaderCommit)
     -> (currentTerm, success)
--------------------------------------------------------------------------------------
Receiver rules:
  1. Reply false if term < currentTerm.
  2. Reply false if log does NOT contain an entry at prevLogIndex with term == prevLogTerm.
     (On false: leader decrements nextIndex[follower] and retries until a match is found!)
  3. If an existing entry conflicts with a new one (same index, different term),
     DELETE the existing entry and ALL that follow it (truncate conflicting tail).
  4. Append any new entries not already in the log.
  5. If leaderCommit > commitIndex:
       commitIndex = min(leaderCommit, index of last new entry)
```

**Five Core Raft Safety Properties (Ongaro & Ousterhout, Fig. 3):**
1. **Election Safety:** At most one leader can be elected in a given term.
2. **Leader Append-Only:** A leader never overwrites or deletes entries in its own log; it only appends.
3. **Log Matching Property:** If two logs contain an entry with the **same index and term**, then (a) they store the **same command**, AND (b) the logs are **identical in all preceding entries** ($1 \dots \text{index}$). *(Proved by induction: at most one entry per `(index, term)` is ever created, and `AppendEntries` verifies `(prevLogIndex, prevLogTerm)` before appending.)*
4. **Leader Completeness:** If a log entry is committed in a given term, that entry will be present in the logs of all leaders for all higher-numbered terms.
5. **State Machine Safety:** If a server has applied a log entry at a given index to its state machine, no other server will ever apply a different log entry for the same index.

---

### 2.4 The Figure 8 Commit Rule & Worked Micro-Trace

> **CRITICAL RAFT RULE (Ongaro & Ousterhout §5.4.2, Figure 8):**
> **A leader NEVER commits log entries from a *previous* term purely by counting replicas.**
> Only log entries from the leader's **current term** are committed by counting a majority. Once a current-term entry is committed, all earlier entries are **committed indirectly** via the **Log Matching Property**.

#### Worked Micro-Trace: Why Naive Majority-Counting Loses Committed Data (5 Servers: S1–S5)

```text
Index:     1      2      3
---------------------------------------------------------------------------
(a) Term 2: S1 is leader; appends (idx=2, T2), replicates to S2, then CRASHES.
  S1:    [T1]   [T2]
  S2:    [T1]   [T2]
  S3:    [T1]
  S4:    [T1]
  S5:    [T1]

(b) Term 3: S5 wins election (votes: S3, S4, S5). Accepts (idx=2, T3), then CRASHES.
  S1:    [T1]   [T2]         (crashed)
  S2:    [T1]   [T2]
  S3:    [T1]
  S4:    [T1]
  S5:    [T1]   [T3]         (crashed before replicating!)

(c) Term 4: S1 restarts, wins election (votes: S1, S2, S3 — since S1's T2 > S3's T1).
    S1 replicates its OLD entry (idx=2, T2) to S3.
    >>> NOW [T2] IS ON A MAJORITY {S1, S2, S3}! <<<
  S1:    [T1]   [T2]
  S2:    [T1]   [T2]
  S3:    [T1]   [T2]
  S4:    [T1]
  S5:    [T1]   [T3]         (crashed)

(d) THE HAZARD (if S1 naively committed [T2] by counting replicas):
    S1 crashes BEFORE replicating any Term 4 entry.
    S5 restarts and runs for Term 5!
    Can S5 win votes from {S2, S3, S4, S5}? YES!
      - S5's last entry is (idx=2, T3).
      - S2 and S3's last entry is (idx=2, T2).
      - Because T3 > T2, S5's log is MORE up-to-date than S2 and S3!
    S5 becomes Term 5 leader and OVERWRITES [T2] on S1–S4 with [T3]!
    ==> A "COMMITTED" ENTRY [T2] WAS SILENTLY ERASED! (State Machine Safety VIOLATED!)

(e) RAFT'S FIX (Current-Term Commit Rule):
    In step (c), S1 does NOT commit [T2] yet. S1 appends a Term 4 entry (idx=3, T4)
    (e.g., a client op or leader no-op) and replicates [T4] to a majority {S1, S2, S3}:
  S1:    [T1]   [T2]   [T4]
  S2:    [T1]   [T2]   [T4]
  S3:    [T1]   [T2]   [T4]
  S4:    [T1]
  S5:    [T1]   [T3]
    Now S1 commits [T4] (current term, on majority) -> indirectly commits [T2]!
    If S1 crashes now, can S5 win Term 5? NO! Any majority overlaps {S1, S2, S3},
    and every node there has lastLogTerm = T4 > T3, so S5 is BLOCKED forever.
```

---

### 2.5 Raft vs. Paxos (& Why Quorum Commit Works Here, Not in 2PC)

| Dimension | Raft | Single-Decree / Multi-Paxos |
| :--- | :--- | :--- |
| **Leadership** | **Strong leader** baked into core protocol; log flows strictly Leader $\to$ Followers | Symmetric proposers in basic Paxos; Multi-Paxos bolts on an optimization leader (not required for safety) |
| **Log Structure** | **Strictly contiguous, no holes**; new leader immediately overwrites follower suffixes to match its own | Instances can be decided out of order (log gaps allowed; requires hole-filling / reconciliation) |
| **Leader Election** | Integrated with log completeness (`lastLogTerm`, `lastLogIndex` check prevents stale leaders) | Any server can become proposer; must first run Phase 1 (`Prepare`/`Promise`) across a quorum to learn/adopt prior accepted values |
| **Safety Mechanism** | Election restriction + Log Matching + **Figure 8 current-term commit rule** | Ballot numbers + quorum intersection + adopt highest-numbered accepted value in Phase 1 |

> **Direct Bridge to `ProvidedPracticeQuestions.md` Q3 (Raft/Paxos Quorum Commit vs. 2PC):**
> - **Why Raft/Paxos can commit with a majority quorum:** All replicas execute the **same** replicated state machine (they are redundant copies of identical state). Quorum intersection guarantees that any future majority overlaps the commit quorum, so the decided value is preserved and minority stragglers can simply catch up later.
> - **Why 2PC CANNOT commit with only a quorum of "Yes" votes:** In 2PC, participants own **disjoint/heterogeneous partitions or independent integrity constraints** (e.g., Shard A checks Account 1's balance, Shard B checks Account 2's balance). A majority voting "Yes" says *nothing* about whether an uncontacted minority shard can satisfy its local constraints, avoid local deadlocks, or hasn't already unilaterally aborted! Committing without unanimous `Yes` breaks **atomicity** (some shards commit while a minority shard aborts).

---

## Section 3: Distributed Mutual Exclusion

### 3.1 System Model & Three Core Properties

**Model (`Lec1MutualExclusionBasics.md`, Coulouris §15.2):** Reliable FIFO message channels, **no process failures** (for baseline correctness analysis). Processes wrap critical code in `enter(); AccessResource(); exit();`.

1. **ME1 — Safety:** At most **one** process executes inside the critical section (CS) at any instant.
2. **ME2 — Liveness:** Every `enter()` request is **eventually** granted, and every process in CS eventually calls `exit()` (no deadlock, no starvation).
3. **ME3 — Ordering (Fairness / Causal Ordering):** If request $R_i$ happened-before request $R_j$ ($R_i \to R_j$), then $P_i$ enters the CS before $P_j$.

---

### 3.2 Central Server & Token Ring (Baseline Protocols)

#### Central Server
- **Protocol:** Elected leader holds 1 token and a FIFO request queue. Client sends `Request` $\to$ waits for `Grant` (token) $\to$ enters CS $\to$ sends `Release` on `exit()`.
- **Metrics:** **3 msgs** (2 enter, 1 exit); **2** client delay; **2** sync delay (`Release` to server, then `Grant` to next waiter).
- **Properties:** Satisfies Safety (1 token) & Liveness (FIFO queue). **Violates Causal Ordering (ME3)!**
  - *Counter-example:* $P_1$ sends `Request` to server, then sends app msg $m$ to $P_2$; upon receiving $m$, $P_2$ sends `Request` to server. Here $R_1 \to R_2$, but if $P_2$'s network path to server is faster, server receives $R_2$ first and grants $P_2$ before $P_1$!
- **Weaknesses:** Server is a SPOF and scalability bottleneck.

#### Token Ring
- **Protocol:** Processes form a logical ring with 1 continuously circulating token. Holding token + wanting CS $\Rightarrow$ enter CS, then pass token clockwise on `exit()`. Not wanting CS $\Rightarrow$ pass token immediately.
- **Metrics:** **1 to $\infty$** msgs (token spins even when system is idle!); **0 to $N$** client delay; **1 to $N-1$** sync delay.
- **Properties:** Satisfies Safety (1 token) & Liveness (token visits all $N$ nodes). **Violates Causal Ordering (ME3)** (grants in physical ring order, ignoring happens-before).
- **Weaknesses:** Idle bandwidth waste; token loss or any node crash breaks the ring (requires complex regeneration + failure detection).

---

### 3.3 Ricart–Agrawala Algorithm (1981)

Token-free, fully symmetric permission-based protocol using **Lamport timestamps** and multicast.

```text
ALGORITHM: Ricart–Agrawala Mutual Exclusion (CS 425 L18 / Ricart & Agrawala 1981)
--------------------------------------------------------------------------------
Init: state = RELEASED; myReqTs = 0; deferred = {}

On enter() at p_i:
  state = WANTED
  increment local Lamport clock L_i
  myReqTs = L_i                                    // MUST save request timestamp!
  multicast <Request, myReqTs, i> to all other (N - 1) processes
  wait until (N - 1) Reply messages have been received
  state = HELD                                     // enter CS

On receiving <Request, T_j, j> at p_i:
  L_i = max(L_i, T_j) + 1                          // standard Lamport clock update
  if (state == HELD) OR (state == WANTED AND (myReqTs, i) < (T_j, j)):
    add j to deferred                              // defer reply!
  else:
    send <Reply, i> to p_j                         // grant immediately

On exit() at p_i:
  state = RELEASED
  for each j in deferred:
    send <Reply, i> to p_j
  deferred = {}
```

*(Lexicographic pair comparison: $(T_a, a) < (T_b, b) \iff (T_a < T_b) \lor (T_a = T_b \land a < b)$.)*

**Why All 3 Properties Hold:**
- **Safety (ME1) — Proof by Contradiction:**
  - Suppose both $P_i$ and $P_j$ are in CS concurrently. Then $P_i$ received `Reply` from $P_j$ AND $P_j$ received `Reply` from $P_i$.
  - Since `(myReqTs, pid)` is a **strict total order**, assume WLOG `(T_req_i, i) < (T_req_j, j)`.
  - Consider when $P_i$ received $P_j$'s request:
    - *Case 1 ($P_i$ was already `WANTED`/`HELD`):* $P_i$ **defers** $P_j$ until exiting — contradiction!
    - *Case 2 ($P_i$ was `RELEASED` when replying):* Then $P_i$ updated its Lamport clock upon receiving $P_j$'s request *before* entering `WANTED`, so $P_i$'s Lamport clock already satisfied $L_i > T_{\text{req},j}$ when $P_i$ later created $T_{\text{req},i}$ — contradicting `(T_req_i, i) < (T_req_j, j)`!
- **Liveness (ME2):** The wait-for graph is strictly directed along the total order `(T_req, pid)` (lower pair never waits for higher pair), so **no cycle (deadlock)** can form. Since every future request has a strictly larger Lamport timestamp than any already-known request, only finitely many requests can precede $P_i$ (**no starvation**).
- **Causal Ordering (ME3):** If $R_i \to R_j$, Lamport's clock condition guarantees $T_{\text{req},i} < T_{\text{req},j}$, so $P_i$ strictly beats $P_j$.

**Exact Complexity & Worked Trace (`QuizNotes.md` Q7–Q10):**
- **Messages:** Every requester sends $N-1$ `Request`s and receives $N-1$ `Reply`s (immediate or deferred) $\Rightarrow$ exactly **$2(N-1)$ unicast messages per CS execution** (or $N$ with hardware multicast).
  - *Quiz Q9 check:* $N=5$, 3 simultaneous requesters $\{P_2, P_4, P_5\} \Rightarrow 3 \times 2(5-1) = \mathbf{24}$ messages total (concurrency only delays replies; it never adds or removes messages!).
  - *Quiz Q7/Q8/Q10 tie-breaking check:* Smaller timestamp wins ($108 < 110 \Rightarrow P_3$ beats $P_1$). Equal timestamps break by **smaller PID** (`(110, 1) < (110, 3)` $\Rightarrow P_1$ wins; `(21, 2) < (21, 4) < (21, 5)` $\Rightarrow P_2$ wins).
- **Client Delay:** **2** msg times (1 parallel RTT).
- **Synchronization Delay:** **1** msg time (exiting process sends deferred `Reply` directly to next winner).
- **Failure Vulnerability:** Needs replies from **all** $N-1$ peers — a single crashed process stalls the entire system indefinitely.

---

### 3.4 Maekawa's Quorum-Based Algorithm (1985)

Reduces Ricart–Agrawala's $O(N)$ message complexity to **$O(\sqrt{N})$** by asking permission only from a **voting set** $V_i \subseteq \{P_1, \dots, P_N\}$.

#### Voting Set Requirements & Construction
1. $P_i \in V_i$ (every process is in its own voting set).
2. **Intersection property (Safety):** $\forall i, j: V_i \cap V_j \neq \emptyset$.
3. Equal sizes: $|V_i| = K$ for all $i$.
4. Equal load: every process belongs to exactly $M$ voting sets.

- **Optimal Size (Maekawa 1985):** Minimizing $K$ yields $K = M$ and $N \approx K(K - 1) + 1 \implies \mathbf{K \approx \sqrt{N}}$ (exact optimum constructed via **finite projective planes** when $K-1$ is a prime power).
- **Simple Practical Construction (CS 425 L18):** Arrange $N$ processes in a $\sqrt{N} \times \sqrt{N}$ grid; set $V_i =$ **(row of $P_i$) $\cup$ (column of $P_i$)**. Clearly any two sets intersect at (row of $i$, col of $j$) and (row of $j$, col of $i$), giving $K = \mathbf{2\sqrt{N} - 1} = O(\sqrt{N})$.

```text
ALGORITHM: Basic Maekawa Mutual Exclusion (CS 425 L18 / Coulouris §15.2)
------------------------------------------------------------------------
Init: state = RELEASED; voted = false; queue = empty

On enter() at p_i:
  state = WANTED
  multicast <Request, i> to all p_k in V_i
  wait until <Reply> received from ALL p_k in V_i
  state = HELD                                      // enter CS

On exit() at p_i:
  state = RELEASED
  multicast <Release, i> to all p_k in V_i

On receiving <Request, j> at p_i:
  if (state == HELD) OR (voted == true):
    enqueue j in queue
  else:
    send <Reply> to p_j
    voted = true

On receiving <Release, j> at p_i:
  if queue is non-empty:
    k = dequeue(queue)
    send <Reply> to p_k
    voted = true
  else:
    voted = false
```

**Correctness & Performance:**
- **Safety (ME1): YES.** Any two processes $P_i, P_j$ share at least one voter $P_m \in V_i \cap V_j$. Because $P_m$ sets `voted = true` and issues at most **one** vote at a time until receiving `Release`, $P_i$ and $P_j$ cannot simultaneously collect all votes.
- **Liveness (ME2): NO in basic Maekawa — IT CAN DEADLOCK!** (See Twist 5 below for exact 3-process and 4-process deadlock traces.)
- **Deadlock-Free Extension (Maekawa 1985; refined by Sanders 1987):** Tag requests with Lamport timestamps `(T_req, i)` and add 3 control messages:
  1. **`FAILED`:** Voter sends `FAILED` to requester $P_i$ if voter already voted for a **higher-priority** (smaller timestamp) request (or a higher-priority request is already waiting).
  2. **`INQUIRE`:** If voter already voted for a **lower-priority** process $P_k$ and receives a higher-priority request from $P_i$, voter sends `INQUIRE` to $P_k$.
  3. **`RELINQUISH` / `YIELD`:** If $P_k$ receives `INQUIRE` and has received a `FAILED` from *any* other voter (meaning $P_k$ might be in a deadlock cycle), $P_k$ yields its vote back to the voter via `RELINQUISH`/`YIELD` so the higher-priority request can proceed.
- **Metrics:**
  - **Bandwidth:** **$2\sqrt{N}$** enter (`Request` + `Reply`) + **$\sqrt{N}$** exit (`Release`) = **$3\sqrt{N}$ total** (exact: $3(K-1)$ excluding self; **$3(K-1)$ to $5(K-1)$** under contention with deadlock-avoidance).
  - **Client Delay:** **2** msg times (1 parallel RTT to $V_i$).
  - **Synchronization Delay:** **2** msg times (exiter sends `Release` to shared voter [1] $\to$ voter dequeues and sends `Reply` to next waiter [2]).

---

## How Indy Could Twist This on the Final ("Algorithm Twists" & Proof Traps)

### Twist 1: Bully Algorithm with an Unreliable Failure Detector / Slow Network
- **The Twist:** Run Bully in an asynchronous network (or with a timeout $T$ smaller than actual network latency). Does it still preserve **Safety** and **Liveness**?
- **Answer:** **Violates BOTH Safety AND Liveness!**
- **Counter-example (Safety):** Let $N = 3$ ($P_1, P_2, P_3$) with current leader $P_3$ alive but temporarily slow (delay $> T$). $P_2$ suspects $P_3$, sends `Election(2)` to $P_3$, and times out after $T$ before $P_3$'s `OK` arrives. $P_2$ declares itself leader and sends `Coordinator(2)` to $P_1$. Now $P_1$ and $P_2$ believe `elected = P_2`, while $P_3$ still believes `elected = P_3` $\Rightarrow$ **two simultaneous leaders (Safety violated)**.
- **Counter-example (Liveness):** Repeated false suspicions trigger continuous waves of `Election` messages without ever converging on a stable coordinator.

### Twist 2: Raft Leader Commits a Previous-Term Entry Purely by Counting Replicas
- **The Twist:** Simplify Raft's commit rule to *"a leader commits any entry at index $k$ as soon as it is stored on a majority of servers"* (dropping the current-term requirement).
- **Answer:** **Violates Leader Completeness & State Machine Safety!**
- **Counter-example:** Use the **Figure 8 trace** (Section 2.4): in Term 4, `S1` replicates old entry `(idx=2, T2)` onto majority `{S1, S2, S3}` and commits it under the naive rule, then crashes before replicating any Term 4 entry. `S5` (holding `(idx=2, T3)`) wins Term 5 with votes from `{S2, S3, S4, S5}` because `T3 > T2`, and **overwrites the committed `[T2]` entry with `[T3]`**.

### Twist 3: Raft Removes the "Up-to-Date Log" Check in `RequestVote`
- **The Twist:** Let voters grant votes to any candidate with `term >= currentTerm` (ignoring `lastLogTerm` and `lastLogIndex`).
- **Answer:** **Violates Leader Completeness & State Machine Safety!**
- **Counter-example (3 servers: S1, S2, S3):**
  1. Term 1: `S1` is leader, appends `(idx=1, T1, cmd="X")`, replicates it to `S2` (majority `{S1, S2}`), commits `"X"`, and applies `"X"` to its state machine. `S3` is partitioned and has an empty log `[]`.
  2. `S1` crashes; partition heals. Term 2: `S3` starts election and sends `RequestVote(T2)` to `S2`. Without the up-to-date check, `S2` votes for `S3`!
  3. `S3` wins majority `{S2, S3}` with an **empty log**, becomes leader, accepts client command `"Y"` at `(idx=1, T2)`, and forces `S2` to overwrite `(idx=1, T1, "X")` with `(idx=1, T2, "Y")`.
  4. Result: `S1` applied `"X"` at index 1 while `S2, S3` apply `"Y"` at index 1 $\Rightarrow$ **State Machine Safety violated!**

### Twist 4: Ricart–Agrawala Comparison & Timestamp Mutations *(Directly Covers Practice Q1!)*

| Mutation to `if (state==HELD) or (state==WANTED and (T_req_i, i) < (T_j, j))` | Safety (ME1) | Liveness (ME2) | Causal Order (ME3) |
| :--- | :---: | :---: | :---: |
| **(a) Flip `<` to `>`** *(larger timestamp wins)* | **BROKEN!** (corrected 2026-12-11: was "**Holds** (`>` is still a strict total order)"; source T1, Ricart & Agrawala, CACM 24(1), 1981 mutual exclusion proof, and T2, `Distributed Systems - CS425/Week9/Gen/cs425-w09-leader-election-mutual-exclusion.md` L51 & §3.3 L427) | **BROKEN (Starvation!)** | **BROKEN** |
| **(b) Drop PID tie-break using strict `<`** *(only `T_req_i < T_j`)* | **BROKEN!** | Holds | Holds |
| **(c) Drop PID tie-break using `<=`** *(only `T_req_i <= T_j`)* | Holds | **BROKEN (Deadlock!)** | Holds |
| **(d) Use CURRENT clock $T_i$ instead of `myReqTs`** *(Exact `ProvidedPracticeQuestions.md` Q1!)* | **BROKEN!** | Holds (if no crash) | **BROKEN!** |

**Exact Proofs & Counter-Examples for Twist 4:**
- **(a) Flip `<` to `>`:**
  - *Safety (broken):* RA's safety proof relies on `<` aligning with Lamport clock monotonicity when a `RELEASED` process replies before requesting.
    - *Counter-example ($N=3$, FIFO):* $P_1$ (`WANTED`, $T_{\text{req},1}=1$) sends `<Req, 1, 1>` to $P_2, P_3$ (delayed to $P_3$). `RELEASED` $P_2$ receives it ($L_2=2$), replies `<Reply, 2>` to $P_1$, then calls `enter()` ($T_{\text{req},2}=3$) and sends `<Req, 3, 2>` to $P_1, P_3$. Still-`WANTED` $P_1$ receives `<Req, 3, 2>`, sees `(1, 1) > (3, 2)` is **false**, and immediately sends `<Reply, 1>` to $P_2$. `RELEASED` $P_3$ replies to $P_2$ then to delayed $P_1$ $\implies$ **both $P_1$ and $P_2$ enter CS simultaneously!**
  - *Causal (broken):* $R_1 \to R_2 \implies T_1 < T_2$, so $R_2$ enters before $R_1$.
  - *Liveness (broken):* A waiter $P_i$ with fixed $T_{\text{req},i}$ can be starved forever by an unbounded stream of newly arriving requests with ever-larger timestamps $T_j > T_{\text{req},i}$.
- **(b) Drop PID tie-break using strict `<`:** Concurrent $P_1, P_2$ both send `Request` with $T_1 = T_2 = 5$. Neither satisfies $5 < 5$, so **both reply immediately** and **both enter CS simultaneously**!
- **(c) Drop PID tie-break using `<=`:** Concurrent $P_1, P_2$ both send `Request` with $T_1 = T_2 = 5$. Both satisfy $5 \le 5$, so **both defer each other forever** $\Rightarrow$ deadlock!
- **(d) Use CURRENT clock $T_i$ instead of `myReqTs` *(Practice Q1)*:**
  - *Case 1 (Lamport update BEFORE check):* Receiving `<T_j, j>` updates $T_i \leftarrow \max(T_i, T_j) + 1 > T_j$, so `(T_i, i) < (T_j, j)` is **always false** $\Rightarrow$ every `WANTED` process replies immediately $\Rightarrow$ two concurrent requesters **both enter CS**!
  - *Case 2 (even if check is BEFORE update):* $P_1$ sends `<1, 1>` and $P_2$ sends `<1, 2>`. Before messages arrive, both execute local events advancing $T_1 = 5, T_2 = 5$. When `<1, 2>` arrives at $P_1$, `(5, 1) < (1, 2)` is **false** $\Rightarrow P_1$ replies. When `<1, 1>` arrives at $P_2$, `(5, 2) < (1, 1)` is **false** $\Rightarrow P_2$ replies. **Both enter CS simultaneously!**
  - *Causal (ME3 broken):* Same local-event drift also lets an earlier causal request $R_1 \to R_2$ have $T_1 > T_{\text{req},2}$ and lose to $R_2$, breaking ME3!

### Twist 5: Maekawa Voting Sets — Disjoint Sets vs. Deadlock Cycle
- **Part A (Disjoint Sets $\Rightarrow$ Safety Violated, `QuizNotes.md` Q4):**
  - Given $N=6$ with $V_1=\{P_1,P_2,P_3\}$ and $V_4=\{P_4,P_5,P_6\}$. Since $V_1 \cap V_4 = \emptyset$, $P_1$ collects votes from $\{P_1,P_2,P_3\}$ while $P_4$ collects votes from $\{P_4,P_5,P_6\}$ $\Rightarrow$ **both enter CS simultaneously (Safety violated)**.
- **Part B (Valid Intersecting Sets $\Rightarrow$ Concrete 3-Process Deadlock Trace in Basic Maekawa):**
  - Let $N = 3$ with optimal projective-plane voting sets ($K = M = 2$, $N = 2(2-1)+1 = 3$):
    $$V_1 = \{P_1, P_2\}, \quad V_2 = \{P_2, P_3\}, \quad V_3 = \{P_3, P_1\}$$
    *(Check: every $P_i \in V_i$, and every pair intersects: $V_1 \cap V_2 = \{P_2\}$, $V_2 \cap V_3 = \{P_3\}$, $V_3 \cap V_1 = \{P_1\}$.)*
  - **Deadlock Trace:** $P_1, P_2, P_3$ call `enter()` simultaneously:
    1. Each $P_i$ receives its **own** `<Request, i>` first, replies to itself, and sets `voted_i = true`.
    2. Cross-requests arrive:
       - $P_2$ receives `<Request, 1>`, sees `voted_2 == true`, **queues $P_1$** ($P_1$ waits on $P_2$).
       - $P_3$ receives `<Request, 2>`, sees `voted_3 == true`, **queues $P_2$** ($P_2$ waits on $P_3$).
       - $P_1$ receives `<Request, 3>`, sees `voted_1 == true`, **queues $P_3$** ($P_3$ waits on $P_1$).
    3. **Circular wait:** $P_1 \to P_2 \to P_3 \to P_1$. Each holds 1 of 2 needed votes; none can enter CS or send `Release` $\Rightarrow$ **Deadlock (Liveness violated)!**
  - *(CS 425 L18 also shows a 4-process deadlock cycle: $P_1 \to P_3 \to P_4 \to P_2 \to P_1$.)*

---

## Local Note Gaps & Gotchas

Watch out for these **7 concrete errors or subtle ambiguities** found in the Week 9 local notes:

1. **Ring Worst-Case Initiator (`Lec2RingLeaderElection.md`, L28 — ERROR):**
   - Local note says worst case ($3N-1$) happens when the initiator is the **"predecessor"** of the highest attribute. **Incorrect!** The predecessor is only 1 hop *before* $P_{\max}$, costing $1 + N + N = 2N + 1$ messages. The worst case is the clockwise **successor** of $P_{\max}$ ($(N-1) + N + N = 3N - 1$), as correctly noted in `cs425-w09-leader-election-mutual-exclusion.md` (L24).
2. **Maekawa Exit Message Count (`Lec4MaekawaAlgo.md`, L48 — ERROR):**
   - Local note says Maekawa requires **"$2\sqrt{N}$ messages to exit"** (which would imply $4\sqrt{N}$ total). **Incorrect!** Exit sends only `Release` to the voting set = **$\sqrt{N}$ messages** (total $= 2\sqrt{N} + \sqrt{N} = \mathbf{3\sqrt{N}}$, or $3(K-1)$ excluding self). Also watch the grid vs. projective-plane convention: optimal projective plane gives $K \approx \sqrt{N}$, whereas CS 425's grid construction gives $K = 2\sqrt{N} - 1$ (still $O(\sqrt{N})$, $\approx 6\sqrt{N}$ exact messages).
3. **Bully Safety Caveat Missing (`Lec4BullyAlgo.md`, L15 — OVERSTATEMENT):**
   - Local note states unconditionally: *"Bully satisfies safety. It will always elect only the highest-ID non-failed process."* **Watch out!** That holds **only** under a synchronous network with an accurate failure detector (Garcia-Molina Assumptions 8–9). Under asynchrony or a short timeout $T$, Bully **violates safety** by allowing two concurrent coordinators.
4. **ZooKeeper Sequence Direction Mixed Up (`Lec3ElectionInChubbyAndZookeeper.md`, L37–39 — CONFLATION):**
   - Local note says each server creates a sequence number, *"the highest id among the servers becomes the leader"*, and each monitors *"the next highest id"*. That blends **internal Zab FLE** (where **highest** `(epoch, zxid, sid)` wins) with the **client ephemeral-sequential znode recipe** (where the **lowest** sequence number is leader and each node watches the next-**lowest** `znode_{i-1}`). Know both layers separately!
5. **Maekawa Deadlock-Freedom Explanation (`QuizNotes.md`, Q4, L36 & L40 — OVERSIMPLIFICATION):**
   - Local note says Maekawa's liveness comes simply from *"the Lamport-timestamp grant rule (grant to the lowest timestamp, queue the rest)."* In fact, queueing by timestamp alone **does not prevent deadlock** if a younger request arrived earlier and already received the vote. True liveness requires Maekawa/Sanders' vote-revocation protocol (`FAILED`, `INQUIRE`, `RELINQUISH`/`YIELD`).
6. **Mutex Delay & Exit-Message Counting Conventions (`cs425-w09-leader-election-mutual-exclusion.md`, L61–66 vs. Coulouris §15.2):**
   - **Ricart–Agrawala:** CS 425 L18's summary table writes `2(N-1)` enter / `N-1` exit, which can trick students into thinking total is $3(N-1)$. Total amortized messages per CS execution is strictly **$2(N-1)$** (the $N-1$ deferred replies sent on exit are the `Reply` half of other processes' `2(N-1)`).
   - **Ring Mutex:** CS 425 L18 states client delay = `0 to N` and sync delay = `1 to N-1`; Coulouris sometimes writes `0 to N-1` and `1 to N`. Both are right under slightly different boundary interpretations (whether the exiting node itself can immediately re-enter). State your boundary case in one line.
7. **Raft Gaps in `RaftNotes.md`:**
   - `RaftNotes.md` gives a clean conceptual overview, but omits the **Figure 8 counter-example trace**, the exact **`RequestVote` up-to-date predicate** (`lastLogTerm` strictly greater, or equal term with `lastLogIndex >=`), the **5 named safety properties**, and the **Raft vs. Paxos / 2PC quorum contrast** — all supplied in Section 2 above.
