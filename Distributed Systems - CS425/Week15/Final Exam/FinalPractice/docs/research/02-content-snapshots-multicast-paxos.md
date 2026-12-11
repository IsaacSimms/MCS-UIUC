---
topic: "Global Snapshots, Multicast Ordering & Virtual Synchrony, Consensus, FLP Impossibility, and Paxos"
weeks: [7]
exam_weight_tier: primary-high-roi (post-midterm)
researched: 2026-12-11
reconciled: 2026-12-11
confidence: high
sources:
  - local: "Distributed Systems - CS425/Week7/Lesson 1 Snapshot/Lec1WhatisGlobalSnapshot.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 1 Snapshot/Lec2GlobalSnapshotAlgorithm.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 1 Snapshot/Lec3ConsistentCutsNotes.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 1 Snapshot/Lec4SafetyAndLiveness.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 2 Multicast/Lec1MulticastOrderingNotes.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 2 Multicast/Lec2&Lec3ImplementingMulticastOrdering.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 2 Multicast/Lec4ReliableMulticast.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 2 Multicast/Lec5VirtualSynchrony.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 3 Paxos/Lec1TheConsensusProblem.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 3 Paxos/Lec2ConsensusInSynchronousSystems.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 3 Paxos/Lec3Paxos.md"
  - local: "Distributed Systems - CS425/Week7/Lesson 3 Paxos/Lec4FLPProof.md"
  - local: "Distributed Systems - CS425/Week8/Homework 3/hw3.fa26.pdf"
  - local: "Distributed Systems - CS425/Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md"
  - primary: "Chandy & Lamport, 'Distributed Snapshots: Determining Global States of Distributed Systems', ACM TOCS 3(1), Feb 1985, pp. 63–75"
  - primary: "Birman & Joseph, 'Reliable Communication in the Presence of Failures', ACM TOCS 5(1), Feb 1987 (ISIS / Virtual Synchrony)"
  - primary: "Fischer, Lynch, Paterson (FLP), 'Impossibility of Distributed Consensus with One Faulty Process', JACM 32(2), Apr 1985, pp. 374–382"
  - primary: "Lamport, 'Paxos Made Simple', ACM SIGACT News 32(4), Dec 2001, pp. 51–58"
  - textbook: "Coulouris, Dollimore, Kindberg, Blair, Distributed Systems: Concepts and Design, 5th ed. (§14.5, §15.4, §15.5.2, §17.3.1, §21.5.2)"
---

# Week 7 Deep Study Guide: Global Snapshots, Multicast, FLP & Paxos

> **Why this unit matters on the Final:** Post-midterm proof and counter-example questions heavily target Week 7. In [ProvidedPracticeQuestions.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/ProvidedPracticeQuestions.md), **Q4** twists Chandy-Lamport ("Lazy-Forwarding CL") and **Q3** contrasts 2PC unanimity against Paxos/Raft quorums. In [hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf), **6 of 10 problems** (Q1–Q5, Q10) (corrected 2026-12-11: was "5 of 10 problems"; source T1, `Distributed Systems - CS425/Week8/Homework 3/hw3.fa26.pdf`) directly test Week 7 algorithms and proofs.

---

## Exam ROI & Core Invariants Cheat Table

| Protocol / Result | Key Model Assumptions | Safety Invariant | Liveness Guarantee | Message Complexity | Classic Exam Trap |
|---|---|---|---|---|---|
| **Chandy-Lamport Snapshot** | Reliable **FIFO** unidirectional channels, strongly connected graph, **no failures** | Recorded global state $S_{\text{snap}}$ is a **consistent cut** ($S_{\text{init}} \leadsto S_{\text{snap}} \leadsto S_{\text{final}}$) | Terminates once every process receives a marker on every incoming channel | $O(E)$ markers (complete graph: $N(N-1)$ markers) | Dropping FIFO allows post-record app msg to beat marker; forgetting to send marker back on $C_{ik}$ breaks termination & channel state ([hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf) Q10) |
| **Reliable Multicast (R-multicast)** | Reliable point-to-point channels (e.g., TCP); crash failures allowed | **Integrity** (deliver $\le 1$ time, only if sent) | **Validity** (correct sender delivers own $m$) + **Agreement** (if one correct process delivers $m$, all correct processes do) | $O(N^2)$ unicasts per multicast (re-multicast on 1st receipt) | Naive B-multicast breaks **Agreement** if sender crashes mid-loop |
| **FIFO Multicast** | Group of $N$ processes; async network (reordering ok) | Per-sender order: $\text{send}_p(m) \to \text{send}_p(m') \implies \text{deliv}_q(m) \to \text{deliv}_q(m')$ | Delivers once gap $S = P_i[j]+1$ fills (assuming no loss) | $O(1)$ scalar header per multicast | Does **not** order causally related messages from *different* senders |
| **Causal Multicast** | Group of $N$ processes; async network | $\text{send}(m) \to \text{send}(m') \implies \text{deliv}(m) \to \text{deliv}(m')$ (implies FIFO) | Delivers once $V_m[j] = V_i[j]+1$ AND $\forall k \ne j, V_m[k] \le V_i[k]$ | $O(N)$ vector header per multicast | Updating local vector on *buffer* instead of *deliver*, or taking element-wise $\max$ like standard Vector Clocks |
| **Sequencer Total Order** | Dedicated non-failing sequencer; reliable channels | All correct processes deliver all messages in identical order $S = 1, 2, \dots$ | Delivers when both payload $M$ and $\langle M, S\rangle$ arrive and $S_i + 1 = S$ | $O(N)$ per multicast (sender $\to$ group + seq; seq $\to$ group) | **Total $\not\Rightarrow$ FIFO or Causal**; sender's own copy must still wait for $S_i + 1 = S$ ([hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf) Q3) |
| **ISIS Total Order (Skeen)** | Decentralized group of $N$; reliable channels; no failures in base protocol | All processes sort hold-back queue by agreed `(priority, pid)` and deliver head only when **deliverable** | Terminates in 3 phases (multicast $\to$ propose $\to$ agreed) | $3(N-1)$ messages ($O(N)$ per multicast, 3 message delays) | Delivering lowest *proposed* priority before it is marked **deliverable** breaks Total Order |
| **Virtual Synchrony** | Group membership + multicast + failure detector + FIFO channels | Surviving members moving $V_i \to V_{i+1}$ deliver the **exact same set** of messages in $V_i$; view changes globally ordered | Flush protocol drains unstable messages before installing $V_{i+1}$ | Flush barrier: $O(N^2)$ flush + re-sent unstable msgs | Installing $V_{i+1}$ before receiving `Flush` from every survivor leaks $V_i$ messages across view boundary |
| **Synchronous Consensus ($f+1$ rounds)** | **Synchronous** (bounded delay, drift, speed); $\le f$ crash failures; reliable channels | **Agreement** & **Validity/Integrity** (all survivors hold identical `Values^{f+2}`) | **Termination** guaranteed in exactly $f+1$ rounds | $O((f+1)N^2)$ worst-case messages | $f$ rounds is **not** enough (1 crash/round hides a value); breaks under asynchrony with **0 crashes** ([hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf) Q1) |
| **FLP Impossibility (1985)** | **Asynchronous**, **deterministic**, reliable network, $\ge 1$ crash failure | Proves **no** deterministic protocol achieves Safety + Liveness simultaneously | Every safe protocol has an infinite admissible non-deciding run | N/A (impossibility result) | Does **not** forbid randomized protocols, partial synchrony, failure detectors, or safe-but-non-terminating protocols (Paxos) |
| **Single-Decree Paxos** | **Asynchronous**, crash-recovery (stable disk log), $\le \lfloor(N-1)/2\rfloor$ crashes (generalized: $|Q_1|+|Q_2|>N$) | **Safety always holds:** at most one value chosen (quorum intersection + adopt highest `n_prev`) | **Eventual liveness only** (can livelock via dueling proposers; respects FLP) | 2 RTTs / $4N$ msgs in steady-state (Multi-Paxos: 1 RTT / $2N$ msgs) | Picking *lowest* `n_prev` or *most frequent* value in Phase 2a breaks safety; asymmetric quorums ($N/3+1, 2N/3+1$) ARE safe |

---

## Section 1: Global Snapshots, Consistent Cuts, Safety & Liveness

*Sources: Chandy & Lamport (1985), Coulouris §14.5, [Lec1WhatisGlobalSnapshot.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%201%20Snapshot/Lec1WhatisGlobalSnapshot.md)–[Lec4SafetyAndLiveness.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%201%20Snapshot/Lec4SafetyAndLiveness.md).*

### 1.1 Global State & Consistent Cuts

A **global state** consists of the local state of every process $P_1, \dots, P_N$ **plus** the state of every directed communication channel $C_{ij}$ (the sequence of messages sent on $C_{ij}$ that have not yet been received). Simply synchronizing physical clocks and sampling at wall-clock time $t$ fails because clock skew is never zero, it misses in-flight channel messages, and it can violate causality.

A **cut** $C$ is a union of prefixes of each process's event history: $C = C_1 \cup C_2 \cup \dots \cup C_N$, where $C_i$ is a prefix of events at $P_i$. The **frontier** of the cut is the last event in each $C_i$.

> **Definition — Consistent Cut:**
> A cut $C$ is **consistent** if and only if it is closed under Lamport's happens-before relation ($\to$):
> $$\forall e, e': \quad (e' \in C \;\land\; e \to e') \implies e \in C$$

**Exam 4-Case Message Arrow Test (for a message $m$ with events $\text{send}(m)$ and $\text{recv}(m)$):**

| $\text{send}(m)$ | $\text{recv}(m)$ | Valid in Consistent Cut? | Recorded Channel State |
|---|---|---|---|
| **In** $C$ | **In** $C$ | **Yes** | Not in channel (already delivered before cut) |
| **Out** of $C$ | **Out** of $C$ | **Yes** | Not in channel (not yet sent at cut) |
| **In** $C$ | **Out** of $C$ | **Yes** | **In-flight** — MUST be recorded in $C_{ij}$! |
| **Out** of $C$ | **In** $C$ | **NO — ILLEGAL** | Causality violation (effect without cause; $\text{send}(m) \to \text{recv}(m)$ violated) |

### 1.2 The Chandy-Lamport (CL) Global Snapshot Algorithm

**Required System Model:**
1. $N$ processes connected by unidirectional channels $C_{ij}$ ($P_i \to P_j$); the communication graph must be **strongly connected** (CS 425 uses a complete graph with both $C_{ij}$ and $C_{ji}$ for every pair $i \ne j$).
2. **FIFO channels:** Messages on any single channel $C_{ij}$ are delivered in the exact order sent (no cross-channel ordering assumed).
3. **Reliable channels & no process failures:** No dropped, duplicated, or corrupted messages; every sent message arrives in finite time.
4. **Non-intrusive:** Application execution continues concurrently; markers are control messages distinct from application messages.

**Algorithm Box — Chandy-Lamport (CS 425 Immediate-Send Formulation):**

```text
[Rule 1 — Initiator Pi (any process may initiate)]
  1. Record Pi's local state immediately.
  2. For every outgoing channel C_ij (j != i):
       send a Marker message on C_ij.
  3. For every incoming channel C_ji (j != i):
       start recording incoming application messages on C_ji.

[Rule 2 — Process Pi receives a Marker on incoming channel C_ki]
  if (this is the FIRST Marker Pi has seen and Pi has not recorded its state):
      1. Record Pi's local state.
      2. Mark channel C_ki's state as EMPTY (<>).
      3. For every outgoing channel C_ij (j != i, INCLUDING C_ik back to Pk!):
           send a Marker message on C_ij.
      4. For every OTHER incoming channel C_ji (j != i AND j != k):
           start recording incoming application messages on C_ji.
  else:  // Pi has already recorded its state
      1. Stop recording channel C_ki.
      2. Set channel C_ki's state = sequence of application messages that arrived
         specifically on C_ki since recording on C_ki was turned on.

[Termination]
  The algorithm terminates when every process has recorded its local state AND
  has received a Marker on every one of its incoming channels (N-1 markers each
  in a complete graph).
```

> **Course vs. Paper Subtlety (Crucial for Q4 in `ProvidedPracticeQuestions.md`!):**
> In CS 425 Lecture 13, Rule 1 & Rule 2 send all outgoing markers **immediately** upon recording local state. In Chandy & Lamport (1985 §3.2), the **marker-sending rule** only requires that for each outgoing channel $c$, $P_i$ sends one marker on $c$ *after* recording its state and *before* sending any further application message on $c$. Delaying markers preserves **safety** (consistent cut) if it terminates, but delaying until the next application message breaks **liveness** (termination) if no further application message is ever sent!

### 1.3 Proof Sketch: Why Chandy-Lamport Always Produces a Consistent Cut

**Theorem (Chandy & Lamport 1985):** Every terminating run of Chandy-Lamport yields a consistent cut.

**Proof (by contradiction):**
1. Let $R_i$ denote the event where process $P_i$ records its local state. An event $e$ at $P_i$ is in the cut $C$ iff $e$ occurs before $R_i$ (written $e \prec R_i$).
2. Suppose for contradiction that $C$ is inconsistent. Then there exist events $e_i$ (at $P_i$) and $e_j$ (at $P_j$) such that $e_i \to e_j$, $e_j \in C$ ($e_j \prec R_j$), yet $e_i \notin C$ ($R_i \prec e_i$).
3. By definition of $\to$, there is a causal chain of local steps and message sends/receives from $e_i$ to $e_j$. Since $e_i$ is outside $C$ and $e_j$ is inside $C$, some single link along this chain must cross from outside $C$ into $C$. A local step at one process cannot jump from after $R_x$ to before $R_x$, so there must exist a message $m$ sent by some $P_a$ to some $P_b$ with:
   $$R_a \prec \text{send}(m) \quad \text{and} \quad \text{recv}(m) \prec R_b.$$
4. By CL's marker-sending rule, $P_a$ sends a `Marker` on $C_{ab}$ immediately after $R_a$ and **before** sending $m$: $\text{send}(\text{Marker}_{ab}) \prec \text{send}(m)$.
5. Because channel $C_{ab}$ is **FIFO**, $P_b$ MUST receive $\text{Marker}_{ab}$ **before** receiving $m$:
   $$\text{recv}(\text{Marker}_{ab}) \prec \text{recv}(m).$$
6. By CL's marker-receiving rule, $P_b$ records its state $R_b$ upon (or before, if another marker arrived earlier) receiving $\text{Marker}_{ab}$:
   $$R_b \preceq \text{recv}(\text{Marker}_{ab}).$$
7. Chaining (5) and (6) gives $R_b \prec \text{recv}(m)$, contradicting $\text{recv}(m) \prec R_b$. $\blacksquare$

*(Channel state consistency also follows immediately from FIFO: a message $m$ on $C_{ab}$ is recorded in $C_{ab}$ iff $P_b$ receives it after $R_b$ and before $\text{Marker}_{ab}$, which by FIFO holds iff $\text{send}(m) \prec \text{send}(\text{Marker}_{ab})$ — i.e., $\text{send}(m) \in C$ and $\text{recv}(m) \notin C$.)*

### 1.4 Safety, Liveness, and Stable Properties

| Concept | Intuitive Meaning | Formal Global-State Definition (CS 425 / CL) | Falsifiability & Examples |
|---|---|---|---|
| **Safety** | "Nothing bad ever happens" | Property $Pr$ holds at $S$ iff $S \models Pr$ **and** for **every** state $S'$ reachable from $S$, $S' \models Pr$. | Falsified by a **finite** execution prefix. Examples: mutual exclusion, no deadlock, consensus agreement, consistent cut, failure detector accuracy. |
| **Liveness** | "Something good eventually happens" | Property $Pr$ holds at $S$ iff $S \models Pr$ **or** there exists a causal path from $S$ to some $S'$ where $S' \models Pr$ *(in LTL/Alpern-Schneider: every fair infinite run eventually satisfies $Pr$)*. | **Cannot** be falsified in any finite prefix (good event could still happen later). Examples: termination, reachability, consensus termination, failure detector completeness. |
| **Stable Property** | Once true, stays true forever | $\forall S, S': (S \models P \;\land\; S \leadsto S') \implies S' \models P$. | Examples: **deadlock** (stable *non-safety*), **termination** (stable *liveness*), **garbage / orphaned object** (no pointers left). |

**Why Chandy-Lamport Detects Stable Properties (The Reachability Sandwich Theorem):**
Even though $S_{\text{snap}}$ may **never** have existed at any single wall-clock instant during the real run, Chandy & Lamport (1985 §4) proved that there exists an equivalent permutation of concurrent events (preserving all $\to$ edges) that passes directly through $S_{\text{snap}}$:
$$S_{\text{init}} \;\leadsto\; S_{\text{snap}} \;\leadsto\; S_{\text{final}}$$
where $S_{\text{init}}$ is the global state when the snapshot started and $S_{\text{final}}$ is the global state when the snapshot terminated.

- **If stable $P$ is true in $S_{\text{snap}}$ $\implies$ $P$ is definitely true in $S_{\text{final}}$** (zero false positives for deadlock/termination detection!).
- **If stable $P$ was already true in $S_{\text{init}}$ $\implies$ $P$ is definitely true in $S_{\text{snap}}$** (guaranteed detection of pre-existing deadlocks/termination).
- **Non-stable properties** (e.g., *"total money in transit > $0$"* or *"CPU usage > 90%"*) CANNOT be reliably detected, because $S_{\text{snap}}$ might only lie on the equivalent permutation, not the real wall-clock trajectory, or the property may flip false again before $S_{\text{final}}$.

### 1.5 Worked Micro-Trace: 3-Process Chandy-Lamport with In-Flight Message

**Setup:** Three processes $P_1, P_2, P_3$ with initial bank balances $P_1 = \$100,\; P_2 = \$100,\; P_3 = \$100$ (global invariant: total = $\$300$). $P_1$ initiates a snapshot.

```text
Time --->
P1 ($100):  [Record S1=$100; send M12, M13; rec C21, C31] ---- recv(m1: +$20 from P2) --- recv(M21) --- recv(M31)
                     \              \                               ^                        ^             ^
                      \ M12          \ M13                         / m1 ($20)               / M21         / M31
                       v              \                           /                        /             /
P2 ($100):  send(m1: -$20 -> P1) ------+---> recv(M12) ----------+------------------------+             /
            (now $80)                  |     [Record S2=$80; C12=<>; send M21, M23; rec C32]           /
                                       v                                      \ M23                   /
P3 ($100): ------------------> recv(M13) --------------------------------------+----> recv(M23) -----+
                               [Record S3=$100; C13=<>; send M31, M32; rec C23]       [C23=<>]
                                                        \ M32 -> P2 (arrives after M12: C32=<>)
```

| Step | Event | Process State / Action | Channel Recording State |
|---|---|---|---|
| 1 | $P_2$ sends `m1` ($\$20$) to $P_1$ | $P_2$ debits $\$20 \to \$80$ | `m1` in flight on $C_{21}$ |
| 2 | $P_1$ initiates snapshot | Records $S_1 = \$100$; sends $M_{12}, M_{13}$ | Starts recording $C_{21}, C_{31}$ |
| 3 | $P_3$ receives $M_{13}$ (1st) | Records $S_3 = \$100$; sets $C_{13} = \langle\rangle$; sends $M_{31}, M_{32}$ | Starts recording $C_{23}$ |
| 4 | $P_2$ receives $M_{12}$ (1st) | Records $S_2 = \$80$; sets $C_{12} = \langle\rangle$; sends $M_{21}, M_{23}$ | Starts recording $C_{32}$ |
| 5 | $P_1$ receives `m1` on $C_{21}$ | $P_1$ credits $\$20 \to \$120$ (does NOT alter $S_1$) | Recording on $C_{21}$ logs `m1` ($\langle \$20 \rangle$) |
| 6 | $P_1$ receives $M_{21}$ on $C_{21}$ | Already recorded | Stops $C_{21}$; **$C_{21} = \langle \text{m1 (\$20)} \rangle$** |
| 7 | Remaining markers $M_{31}, M_{32}, M_{23}$ arrive | All remaining channels have 0 logged app msgs | $C_{31} = C_{32} = C_{23} = \langle\rangle$ |

**Final Recorded Global Snapshot:**
$S_1 = \$100,\; S_2 = \$80,\; S_3 = \$100,\; C_{21} = \langle \$20 \rangle$, all other 5 channels $= \langle\rangle$.
**Check:** $\$100 + \$80 + \$100 + \$20 = \$300$. Notice $\text{send}(\text{m1}) \in C$ (before $S_2$) and $\text{recv}(\text{m1}) \notin C$ (after $S_1$), so `m1` is captured cleanly in $C_{21}$!

---

## Section 2: Multicast Ordering, Reliability & Virtual Synchrony

*Sources: Birman & Joseph (1987), Coulouris §15.4, [Lec1MulticastOrderingNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%202%20Multicast/Lec1MulticastOrderingNotes.md)–[Lec5VirtualSynchrony.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%202%20Multicast/Lec5VirtualSynchrony.md), [hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf) Q2–Q3.*

### 2.1 Receive vs. Deliver & Reliable Multicast

- **Receive:** The lower-level multicast protocol layer receives packet $m$ from the network and places it in a **hold-back queue**.
- **Deliver:** The protocol performs an upcall handing $m$ to the application once the ordering contract is satisfied.
- **Self-delivery convention (CS 425):** The sender $P_i$ is a member of group $g$, so when $P_i$ multicasts $m$, $P_i$ also receives $m$ immediately at send time. *(Exam trap: under Sequencer Total Order, $P_i$'s own copy can still be buffered if earlier global sequence numbers haven't been delivered yet!)*

**Reliable Multicast Formal Contract (defined strictly over *correct* / non-faulty processes):**
1. **Integrity:** A correct process delivers message $m$ **at most once**, and only if $m$ was previously multicast by some process.
2. **Validity:** If a **correct** process multicasts $m$, then it will eventually deliver $m$.
3. **Agreement:** If a **correct** process delivers $m$, then **every** correct process in group $g$ will eventually deliver $m$.

**Basic Multicast (B-multicast) vs. Reliable Multicast (R-multicast):**
- **B-multicast:** Sender loops over every $q \in g$ and sends $m$ via reliable unicast (e.g., TCP). **Fails Agreement** if the sender crashes halfway through the loop (some correct processes deliver $m$, others never receive it).
- **R-multicast (over B-multicast):**
  ```text
  To R-multicast(g, m):
      B-multicast(g, m)

  On B-deliver(m) at process p (from sender q):
      if m not in Received_p:
          Received_p := Received_p U {m}
          if q != p:
              B-multicast(g, m)   // Re-multicast to all group members to help sender!
          R-deliver(m)
  ```
  - **Why it works:** As long as **at least one** correct process receives $m$ before the sender dies, that process re-multicasts $m$ to all of $g$, ensuring Agreement.
  - **Cost:** $O(N^2)$ unicast messages per multicast ($N$ processes each send $N-1$ copies). Reliability is **orthogonal** to ordering — you can stack R-FIFO, R-Causal, R-Total, etc.

### 2.2 The Multicast Ordering Hierarchy

```text
          Causal-Total  (strongest: respects -> AND single global order)
           /        \
     FIFO-Total    Causal  (if send(m) -> send(m'), deliver m before m')
       /     \       |
    Total     \    FIFO    (per-sender order: send_p(m) -> send_p(m') => deliver m before m')
               \   /
         Unordered (Basic)
```

- **Causal $\implies$ FIFO:** Two multicasts from the *same* sender satisfy $\text{send}(m) \to \text{send}(m')$, so any Causal protocol automatically guarantees FIFO. Converse is false (FIFO ignores cross-sender causal chains).
- **Total is ORTHOGONAL to FIFO and Causal:**
  - Total $\not\Rightarrow$ FIFO: If $P_1$ sends $m_1$ then $m_2$, a pure Total Order protocol may legally deliver $m_2$ then $m_1$ — as long as **every** process delivers $m_2$ then $m_1$.
  - Total $\not\Rightarrow$ Causal: A reply $m'$ can be delivered before the original post $m$, as long as *everyone* delivers $m'$ before $m$.
  - Causal $\not\Rightarrow$ Total: Concurrent messages $m_1 \parallel m_2$ may be delivered as $(m_1, m_2)$ at $P_1$ and $(m_2, m_1)$ at $P_2$.

### 2.3 Exact Ordering Implementation Algorithms

#### A. FIFO Multicast
- **State at $P_i$:** Vector $P_i[1..N]$ initialized to all `0`s. $P_i[j]$ = sequence number of the latest multicast from $P_j$ that $P_i$ has **delivered** (for $j=i$: last sent by $P_i$).
- **Send at $P_j$:** Increment $P_j[j] \leftarrow P_j[j] + 1$. Attach **only the scalar** $S = P_j[j]$ to $m$ and multicast $(m, S)$ to $g$.
- **Receive $(m, S)$ from $P_j$ at $P_i$ ($i \ne j$):**
  - **Deliver** iff $S = P_i[j] + 1$; upon delivery, set $P_i[j] \leftarrow P_i[j] + 1$ (then re-check buffer for consecutive messages from $P_j$).
  - **Else** ($S > P_i[j] + 1$): buffer $m$ in hold-back queue until $S = P_i[j] + 1$. *(If $S \le P_i[j]$, duplicate — discard.)*

#### B. Causal Multicast (Birman-Schiper-Stephenson)
- **State at $P_i$:** Vector $V_i[1..N]$ initialized to all `0`s. $V_i[k]$ = number of multicasts from $P_k$ that $P_i$ has **delivered** (for $k=i$: number sent by $P_i$).
- **Send at $P_j$:**
  1. $V_j[j] \leftarrow V_j[j] + 1$.
  2. Attach the **entire vector** $V_m = V_j$ to $m$ and multicast $(m, V_m)$ to $g$. *(Self-delivery is immediate.)*
- **Receive $(m, V_m)$ from $P_j$ at $P_i$ ($i \ne j$):**
  - Buffer $m$ in hold-back queue until **BOTH** conditions hold:
    1. **Next from sender (FIFO):** $\; V_m[j] = V_i[j] + 1$
    2. **All causal predecessors delivered:** $\; \forall k \ne j:\; V_m[k] \le V_i[k]$
  - When both hold: **deliver** $m$, and update **ONLY** the sender's entry:
    $$V_i[j] \leftarrow V_m[j] \quad (\text{equivalently } V_i[j] \leftarrow V_i[j] + 1)$$
    *(Re-check hold-back queue for any buffered messages now unblocked!)*

> **CRITICAL EXAM DISTINCTION — Causal Multicast Vector vs. Standard Vector Clock:**
> | Dimension | Standard Vector Clock (Fidge/Mattern) | Causal Multicast Vector |
> |---|---|---|
> | **When does $V_i[i]$ increment?** | Every local event, every send, AND every receive | **ONLY** when $P_i$ sends a group multicast |
> | **What happens on receipt/delivery from $P_j$?** | Take component-wise $\max(V_i[k], V_m[k])$ for all $k$, AND increment $V_i[i]$ | Update **ONLY** $V_i[j] \leftarrow V_m[j]$ (do **NOT** copy other slots and do **NOT** increment $V_i[i]$!) |
> | **When does state update?** | Immediately on receipt | **ONLY on delivery** (never while buffered!) |
> | **Why?** | Captures partial order of *all* events | Guarantees $V_i[k]$ is exact count of delivered multicasts from $P_k$, so Condition 2 never misses a gap |

#### C. Total Order — Sequencer-Based Approach
- **Sequencer** (special elected leader): Maintains global sequence number $S$ (initially `0`). On receiving $M$, sets $S \leftarrow S + 1$ and multicasts $\langle M.\text{id}, S \rangle$ to $g$.
- **Sender $P_j$:** Multicasts $M$ to all processes in $g$ **and** to the sequencer.
- **Receiver $P_i$:** Maintains local delivered counter $S_i$ (initially `0`). Buffers $M$ until:
  1. $P_i$ has received both payload $M$ (from $P_j$) and order message $\langle M.\text{id}, S(M) \rangle$ (from sequencer), **AND**
  2. $S_i + 1 = S(M)$.
  Then delivers $M$ and sets $S_i \leftarrow S_i + 1$.
- **Trade-offs:** Simple, $O(N)$ messages, 2 message delays — but the sequencer is a **bottleneck** and **single point of failure (SPOF)**.

#### D. Total Order — ISIS Decentralized Algorithm (Skeen / Birman-Joseph)
Eliminates the central sequencer using a 3-step proposed/agreed priority protocol.

**State at each process $q \in g$:**
- $P_g^q$: largest **proposed** sequence number $q$ has issued (initially `0`).
- $A_g^q$: largest **agreed** sequence number $q$ has observed (initially `0`).
- **Hold-back priority queue:** stores tuples `(m, priority, pid, status)` sorted ascending by `(priority, pid)` where `status` $\in \{\text{undeliverable}, \text{deliverable}\}$.

```text
[Step 1 — Sender p]
  Multicast message m to all processes in group g (including p).

[Step 2 — Every receiver q in g, on receiving m]
  1. P_g^q := max(A_g^q, P_g^q) + 1
  2. Place m in hold-back queue with priority (P_g^q, q) and status = UNDELIVERABLE.
  3. Send proposed priority (P_g^q, q) back to sender p.

[Step 3 — Sender p collects proposals from ALL q in g]
  1. Compute agreed priority:  a = max_{q in g} (P_g^q, q)   // lexicographic max on (seq, pid)
  2. Multicast (m.id, a) to all processes in g.

[Step 4 — Every receiver q in g, on receiving agreed priority (m.id, a)]
  1. A_g^q := max(A_g^q, a.seq)
  2. Update m's priority in hold-back queue to a, mark m = DELIVERABLE, and re-sort queue.
  3. while (head of hold-back queue has status == DELIVERABLE):
         pop head and TO-deliver it to the application!
```

- **Why ties are always broken uniquely:** Pairing `P_g^q` with the proposer's ID `q` guarantees two distinct messages can **never** receive the same agreed priority `(seq, pid)` — even from the same sender — because $q$ strictly increments $P_g^q$ on every message it proposes for!
- **Why Total Order holds:** Because `a` is the **maximum** of all proposed priorities, a message's priority can only **increase** (never decrease) when it transitions from `undeliverable` to `deliverable`. Therefore, once message $m_1$ is `deliverable` at the head of $q$'s queue, NO other message $m_2$ currently in the queue (or arriving later!) can ever end up with an agreed priority smaller than $m_1$'s:
  - Any $m_2$ already in $q$'s queue currently has priority $> m_1$'s agreed priority, and $m_2$'s final agreed priority can only be $\ge$ its current proposed priority.
  - Any $m_2$ arriving at $q$ *after* $q$ received $m_1$'s agreed priority $a_1$ will receive a proposal from $q$ of $P_g^q \ge A_g^q + 1 > a_1$, so $m_2$'s agreed priority (the max of all proposals) will strictly exceed $a_1$!

### 2.4 Virtual Synchrony (View-Synchronous Group Communication)

Combines a **group membership protocol** (views) with **reliable ordered multicast** so failures/joins never leave survivors with divergent state.

- **View $V_k$:** A membership list delivered as a special event (`ViewChange(V_k)`). All correct processes observe view changes in the **exact same sequence** (e.g., $\{P_1, P_2, P_3\} \to \{P_1, P_2\} \to \{P_1, P_2, P_4\}$).
- **The Virtual Synchrony Contract:**
  1. **Same-view delivery set:** All surviving processes that transition together from view $V_k$ to $V_{k+1}$ deliver the **exact same set** of multicasts during view $V_k$ (*"what happens in a view stays in that view"*).
  2. **Sender membership:** A multicast sent in view $V_k$ is delivered in $V_k$ (if delivered at all); no message sent in $V_k$ leaks into $V_{k+1}$.
  3. **Failure exclusion:** If $P_i$ fails to deliver a message $m$ in $V_k$ that other surviving members delivered, $P_i$ is removed from $V_{k+1}$.

**How the Flush Protocol Implements a View Change ($V_k \to V_{k+1}$):**
1. Failure detector / membership service proposes new view $V_{k+1}$ (e.g., $P_3$ crashed).
2. Each surviving member $p \in V_k \cap V_{k+1}$ stops sending new view-$V_k$ application messages and **re-multicasts any unstable messages** it received in $V_k$ (messages not yet known to be received by all survivors) to all other survivors.
3. Each survivor $p$ then sends a **`Flush(V_k)`** message over reliable **FIFO** channels to all other survivors.
4. Once $p$ receives `Flush(V_k)` from **every** survivor in $V_{k+1}$ (guaranteeing by FIFO that all unstable messages from $V_k$ have arrived), $p$ delivers any remaining $V_k$ messages and **installs view $V_{k+1}$**.

### 2.5 Worked Micro-Traces: Causal Buffering & ISIS Total Order

#### Micro-Trace A: Causal Multicast Buffering (3 Processes: $P_1, P_2, P_3$)
All vectors start at `[0, 0, 0]` in order `[P1, P2, P3]`.
1. $P_1$ sends $m_1$: increments $V_1[1] \to$ **`[1, 0, 0]`**, multicasts $(m_1, [1, 0, 0])$.
2. $P_2$ receives $m_1$: checks $V_m[1]=1 = 0+1$ and $V_m[3]=0 \le 0$ $\implies$ **Delivers $m_1$**, updates $V_2 = [1, 0, 0]$.
3. $P_2$ replies with $m_2$: increments $V_2[2] \to$ **`[1, 1, 0]`**, multicasts $(m_2, [1, 1, 0])$.
4. **Out-of-order arrival at $P_3$:** $m_2$ arrives at $P_3$ *before* $m_1$!
   - $P_3$ checks $(m_2, [1, 1, 0])$ against $V_3 = [0, 0, 0]$:
     - Cond 1 ($P_2$ slot): $V_m[2] = 1 = V_3[2] + 1$ (PASS)
     - Cond 2 ($P_1$ slot): $V_m[1] = 1 \le V_3[1] = 0$ (**FAIL!**)
   - **$P_3$ buffers $m_2$**; $V_3$ stays `[0, 0, 0]`.
5. $m_1$ arrives at $P_3$: checks $(m_1, [1, 0, 0])$ against $V_3 = [0, 0, 0]$ $\implies$ both pass $\implies$ **Delivers $m_1$**, sets $V_3 = [1, 0, 0]$.
6. $P_3$ re-checks buffered $m_2$: $V_m[2]=1 = 0+1$ and $V_m[1]=1 \le 1$ $\implies$ **Delivers $m_2$**, sets $V_3 = [1, 1, 0]$. Causality $m_1 \to m_2$ preserved!

#### Micro-Trace B: ISIS Agreed-Priority Delivery (2 Processes: $P_1, P_2$)
$P_1$ multicasts $m_1$ and $P_2$ concurrently multicasts $m_2$. Both start with $P = 0, A = 0$.

| Step | Event at $P_1$ | $P_1$ Queue (sorted) | Event at $P_2$ | $P_2$ Queue (sorted) |
|---|---|---|---|---|
| 1 | $P_1$ receives own $m_1$: proposes `(1, 1)` | `[(m1, (1,1), U)]` | $P_2$ receives own $m_2$: proposes `(1, 2)` | `[(m2, (1,2), U)]` |
| 2 | $P_1$ receives $m_2$: proposes `(2, 1)` | `[(m1, (1,1), U), (m2, (2,1), U)]` | $P_2$ receives $m_1$: proposes `(2, 2)` | `[(m2, (1,2), U), (m1, (2,2), U)]` |
| 3 | $P_2$ collects $m_2$'s proposals `{(1,2), (2,1)}` $\to$ agreed **`(2, 1)`**; $P_1$ gets agreed `(2, 1)` for $m_2$ | `[(m1, (1,1), U), (m2, (2,1), D)]` *(CANNOT deliver $m_2$ yet — head $m_1$ is `U`!)* | $P_2$ gets agreed `(2, 1)` for $m_2$ | `[(m2, (2,1), D), (m1, (2,2), U)]` $\implies$ **Head $m_2$ is `D`: DELIVER $m_2$!** Queue: `[(m1, (2,2), U)]` |
| 4 | $P_1$ collects $m_1$'s proposals `{(1,1), (2,2)}` $\to$ agreed **`(2, 2)`**; $P_1$ updates $m_1$ to `(2, 2)` and re-sorts! | `[(m2, (2,1), D), (m1, (2,2), D)]` $\implies$ **DELIVER $m_2$, then DELIVER $m_1$!** | $P_2$ gets agreed `(2, 2)` for $m_1$ | `[(m1, (2,2), D)]` $\implies$ **DELIVER $m_1$!** |

Both $P_1$ and $P_2$ deliver in identical total order: **$m_2$, then $m_1$**. Notice at Step 3 how $P_1$'s hold-back queue saved Total Order by refusing to deliver $m_1$ (undeliverable) OR $m_2$ (behind $m_1$)!

---

## Section 3: Consensus, Synchronous Rounds, FLP & Paxos

*Sources: FLP (1985), Lamport (2001), Coulouris §15.5.2, [Lec1TheConsensusProblem.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%203%20Paxos/Lec1TheConsensusProblem.md)–[Lec4FLPProof.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%203%20Paxos/Lec4FLPProof.md), [hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf) Q1 & Q4.*

### 3.1 The Consensus Problem & Equivalence to Atomic Broadcast

Each of $N$ processes starts with input $x_p \in \{0, 1\}$ (or arbitrary value $v_p$) and has a write-once decision register $y_p$ (initially $\bot$). A consensus protocol must satisfy:
1. **Agreement (Safety):** All non-faulty processes decide the **same** value.
2. **Integrity & Validity (Safety):**
   - *Validity (CS 425):* If all processes propose the same value $v$, then every non-faulty process decides $v$.
   - *Integrity:* Any decided value was proposed by some process. *(Non-triviality in FLP: both 0 and 1 are reachable outputs from some initial states.)*
3. **Termination (Liveness):** Every non-faulty process eventually writes a decision.

**Equivalence: Consensus $\equiv$ Atomic Broadcast (Reliable Total-Order Multicast):**
- *Atomic Broadcast $\implies$ Consensus:* Every process AB-broadcasts its proposal $v_i$; every process decides on the **first** message it AB-delivers. (Total order gives Agreement; reliability gives Termination; Integrity gives Integrity.)
- *Consensus $\implies$ Atomic Broadcast:* Run a sequence of consensus instances $k = 1, 2, \dots$; in round $k$, processes propose their sets of received-but-undelivered messages, run Consensus to agree on a common batch $B_k$, and deliver $B_k$ in deterministic order (e.g., sorted by message ID).
- **Consequence:** Because Consensus is impossible in an asynchronous system with 1 crash failure (FLP), **Atomic Broadcast / Total-Order Reliable Multicast is equally impossible** in that model!

### 3.2 Synchronous Consensus with Crash Failures ($f+1$ Rounds)

**Model:** Bounded message delay $D$, bounded clock drift, bounded process step time; reliable channels; at most $f$ crash-stop failures ($f < N$). Processes operate in lockstep rounds of duration $> D$.

**Algorithm Box — $f+1$-Round FloodSet / Synchronous Consensus (Coulouris §15.5.2 / CS 425):**

```text
Initialize: Values_i^0 := {} ;  Values_i^1 := {v_i}

for round r = 1 to f + 1 do:
    multicast (Values_i^r  -  Values_i^{r-1}) to all processes   // delta multicast (new values only)
    Values_i^{r+1} := Values_i^r
    for each message V_j received during round r:
        Values_i^{r+1} := Values_i^{r+1} U V_j
end for

decide d_i := minimum(Values_i^{f+2})   // any deterministic choice function (e.g., min value or min pid)
```

**Proof of Agreement (by contradiction):**
- Claim: After round $f+1$, every non-faulty process holds the exact same set $\text{Values}^{f+2}_i$.
- Suppose not: some non-faulty $p_i$ has value $v \in \text{Values}^{f+2}_i$, while non-faulty $p_j$ has $v \notin \text{Values}^{f+2}_j$.
- $p_i$ must have first learned $v$ in round $f+1$ (**else**, $p_i$ would have multicast $v$ in round $f+1$, and since $p_i$ is non-faulty and the system is synchronous, $p_j$ would have received $v$ in round $f+1$).
- Therefore, some third process $p_k$ sent $v$ to $p_i$ in round $f+1$ and **crashed** mid-multicast before sending $v$ to $p_j$.
- By the same logic, $p_k$ must have first learned $v$ in round $f$ from some fourth process $p_\ell$ that crashed in round $f$ before sending $v$ to $p_j$.
- Walking backward across all $f+1$ rounds requires at least **one distinct crash per round** $\implies f+1$ distinct crashed processes, contradicting the assumption of at most $f$ crashes! $\blacksquare$

**Boundary Cases & Model Breakdown:**
- **Why $f$ rounds is NOT enough:**
  - An adversary can crash 1 process per round: $p_1$ crashes in round 1 after sending $v_1$ only to $p_2$; $p_2$ crashes in round 2 after sending $v_1$ only to $p_3$; $\dots$; $p_f$ crashes in round $f$ after sending $v_1$ only to $p_{f+1}$, withholding it from $p_{f+2}$.
  - After $f$ rounds, $p_{f+1}$ has $v_1$ while $p_{f+2}$ does not! Round $f+1$ is the **pigeonhole crash-free round** where all surviving knowledge synchronizes.
- **Why it breaks under Asynchrony ([hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf) Q1):**
  - The proof step *"else $p_i$ would have sent $v$ to $p_j$ and $p_j$ would have received it in that round"* fails when message delay can exceed any finite timeout.
  - *Counter-example (0 crashes):* With $N=3, f=1$, proposals $\{1, 2, 3\}$, and **zero crashes**, delaying $p_1$'s round-1 messages `{1}` past $p_2$ and $p_3$'s round-2 timeouts leaves $p_1$ deciding `1` (`{1,2,3}`) while $p_2, p_3$ decide `2` (`{2,3}`) — breaking **Agreement**!

### 3.3 FLP Impossibility Theorem (Fischer, Lynch, Paterson, JACM 1985)

> **Theorem (FLP 1985):** In an **asynchronous** distributed system with a **reliable** network (arbitrary delay/reordering, no message loss), **no deterministic** consensus protocol can guarantee both safety and termination if even **one** process may suffer a crash failure ($f = 1$).

**Core Proof Definitions:**
- **Configuration $C$:** Global state (all local process states + global message buffer of in-flight messages).
- **Event $e = (p, m)$:** Receipt of message $m$ (or null message $\emptyset$) by process $p$, followed by $p$'s deterministic state transition and outgoing sends.
- **Schedule $s$:** A finite or infinite sequence of events; $s(C)$ is the resulting configuration.
- **Bivalent configuration:** From $C$, both a `0`-decision and a `1`-decision are reachable.
- **Univalent ($0$-valent or $1$-valent):** Only one decision value is reachable from $C$.

**The 3-Lemma Proof Blueprint:**
1. **Lemma 1 (Commutativity of Disjoint Schedules):** If schedules $s_1$ and $s_2$ involve disjoint sets of processes, then $s_1(s_2(C)) = s_2(s_1(C))$.
2. **Lemma 2 (Bivalent Initial Configuration Exists):**
   - *Proof by contradiction:* Suppose every initial configuration is univalent. By non-triviality, both 0-valent and 1-valent initial configs exist. Walk from all-0 inputs to all-1 inputs flipping one process's input at a time; some adjacent pair $I_0$ (0-valent) and $I_1$ (1-valent) differs **only** in the initial bit of a single process $p$.
   - Now keep $p$ completely silent (as if $p$ crashed at $t=0$). Since the protocol tolerates 1 crash, there is a finite deciding schedule $s$ from $I_0$ in which $p$ takes no steps. Because $I_0$ and $I_1$ are identical at all processes $\ne p$, applying $s$ to $I_1$ produces the **exact same decision** — contradicting that $I_0$ is 0-valent and $I_1$ is 1-valent!
3. **Lemma 3 (Bivalent $\to$ Bivalent Step):** Starting from any bivalent config $C$ and **any** applicable event $e = (p, m)$, let $\mathscr{C}$ be all configs reachable from $C$ without applying $e$, and let $\mathscr{D} = e(\mathscr{C})$. Then $\mathscr{D}$ contains a bivalent configuration.
   - *Proof by contradiction:* Assume every config in $\mathscr{D}$ is univalent. Since $C$ is bivalent, $\mathscr{D}$ contains both a 0-valent and a 1-valent config. Walking along a path in $\mathscr{C}$, find two **neighbors** $C_0, C_1 \in \mathscr{C}$ with $C_1 = e'(C_0)$, $e' = (p', m')$, such that $D_0 = e(C_0)$ is 0-valent and $D_1 = e(C_1)$ is 1-valent.
   - **Case I ($p' \ne p$):** By Lemma 1, $e$ and $e'$ commute: $e'(D_0) = e'(e(C_0)) = e(e'(C_0)) = D_1$. Impossible, because $D_1$ (1-valent) cannot be reachable from $D_0$ (0-valent)!
   - **Case II ($p' = p$):** Let $s$ be a finite deciding schedule starting from $C_0$ in which $p$ takes **no** steps (exists because 1 crash is allowed), reaching $A = s(C_0)$. Because $s$ is disjoint from $p$, Lemma 1 commutes $s$ past $e$ and $e'$:
     - $e(A) = s(e(C_0)) = s(D_0)$ is **0-valent**, and
     - $e(e'(A)) = s(e(e'(C_0))) = s(D_1)$ is **1-valent**.
     - Thus both 0 and 1 are reachable from $A$, making $A$ **bivalent** — contradicting that $s$ is a deciding run! $\blacksquare$
     - *Why is $p' = p$ legal?* Because $\mathscr{C}$ only withholds the single event $e=(p,m)$; other events $e'=(p,m')$ of process $p$ are still allowed in $\mathscr{C}$! ([hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf) Q4i.)

**Constructing the Infinite Admissible Non-Deciding Run:**
1. Start at a bivalent initial config (Lemma 2) and maintain a round-robin queue of processes.
2. At each stage, pick the front process $p$ and its oldest buffered message $m$ (or $\emptyset$), invoke Lemma 3 to advance through $e=(p,m)$ to a new bivalent config, and move $p$ to the back of the queue.
3. Every process takes infinitely many steps and every message is delivered (admissible!), yet the system remains forever bivalent and **never decides**.

**What FLP Does NOT Say (How Real Systems Escape FLP):**
- **Randomized protocols** (Ben-Or, Rabin): Break determinism; terminate with probability 1.
- **Partial synchrony** (DLS / Raft / PBFT): System is eventually synchronous after an unknown Global Stabilization Time (GST).
- **Failure detectors** ($\Diamond S$, Chandra-Toueg): Augment asynchrony with an eventually strong failure detector.
- **Give up guaranteed liveness while keeping strict safety:** **Paxos** (always safe, terminates whenever the network stabilizes long enough).

### 3.4 Paxos (Lamport 1998/2001 & CS 425 Lecture 18)

**Terminology Bridge (Know BOTH for the Exam!):**

| Standard Lamport Name | CS 425 Lecture 18 Name | Role / Action |
|---|---|---|
| **Phase 1a: `Prepare(n)`** | **Phase 1: Election** (request) | Proposer picks unique higher ballot $n$, sends to Acceptors |
| **Phase 1b: `Promise(n, n_prev, v_prev)`** | **Phase 1: Election** (OK reply) | Acceptor promises not to accept $< n$, returns highest previously accepted `(n_prev, v_prev)` |
| **Phase 2a: `Accept(n, v)`** | **Phase 2: Bill** (propose) | Proposer picks `v_prev` of **highest `n_prev`** returned by $Q_1$ (or own $v$ if none), sends to Acceptors |
| **Phase 2b: `Accepted(n, v)`** | **Phase 2: Bill** (OK reply) | Acceptor accepts `(n, v)` if $n \ge n_{\text{promised}}$, logs to disk, replies |
| **Learn / `Decide(v)`** | **Phase 3: Law** (announce) | Once $Q_2$ accepts `(n, v)` (**Point of No Return**), broadcast decision `v` to Learners |

**Roles** *(in practice, each server plays all three)*:
- **Proposers:** Propose values.
- **Acceptors:** Fault-tolerant quorum memory — must log `n_promised`, `n_accepted`, `v_accepted` to **stable disk** before replying so crash-recovery cannot break promises!
- **Learners:** Learn the decided value.

**Ballot Numbers:** Globally unique and totally ordered — e.g., $n = (\text{round\_counter}, \text{proposer\_id})$ so no two distinct proposers can ever issue the same ballot number $n$.

**Algorithm Box — Single-Decree Synod Paxos:**

```text
Acceptor durable state (persisted to disk before sending any reply):
    n_promised := 0         // highest ballot promised
    n_accepted := 0         // highest ballot accepted
    v_accepted := null      // value accepted at ballot n_accepted

[Phase 1a — Proposer (Election)]
    Choose unique ballot n > any ballot previously used by this proposer.
    Send Prepare(n) to at least a Phase-1 quorum Q1 of acceptors (standard: majority > N/2).

[Phase 1b — Acceptor (Election Reply)]
    On receiving Prepare(n):
        if n > n_promised:
            n_promised := n             // persist to disk!
            reply Promise(n, n_accepted, v_accepted)
        else:
            ignore (or send NACK(n_promised))

[Phase 2a — Proposer (Bill)]
    Wait for Promise(n, n_a, v_a) from a Phase-1 quorum Q1.
    if ANY reply in Q1 has v_a != null:
        let (n_max, v_max) be the pair with the HIGHEST n_a across all replies in Q1
        v := v_max                      // MUST adopt highest-ballot prior value!
    else:
        v := proposer's own value       // free to propose own value
    Send Accept(n, v) to at least a Phase-2 quorum Q2 of acceptors (standard: majority > N/2).

[Phase 2b — Acceptor (Bill Reply)]
    On receiving Accept(n, v):
        if n >= n_promised:             // NOTE: >= allows accepting the ballot we just promised!
            n_promised := n             // persist to disk!
            n_accepted := n             // persist to disk!
            v_accepted := v             // persist to disk!
            reply Accepted(n, v) to proposer (and/or learners)
        else:
            ignore (or send NACK(n_promised))

[Point of No Return & Phase 3 — Learn (Law)]
    Value v is CHOSEN (committed) the moment a Phase-2 quorum Q2 has persisted Accepted(n, v).
    Once proposer/learner observes Accepted(n, v) from Q2, broadcast Decide(v) to all learners.
```

#### Proof of Paxos Safety (Quorum Intersection + Strong Induction, Lamport §2.2 P2c)

**Quorum Requirement:** Every Phase-1 quorum $Q_1$ must intersect every Phase-2 quorum $Q_2$:
$$Q_1 \cap Q_2 \ne \emptyset \quad (\text{sufficient condition: } |Q_1| + |Q_2| > N).$$

**Theorem (Agreement):** If proposal $(m, v)$ is **chosen** (accepted by some Phase-2 quorum $Q_2$), then **every** proposal issued with any ballot $n > m$ has value $v$.

**Proof (by strong induction on $n > m$):**
1. **Inductive Hypothesis:** Assume every proposal issued with ballot $k$ satisfying $m \le k < n$ has value $v$. (Base case $k = m$: unique ballot numbers ensure only one proposal has ballot $m$, namely $(m, v)$.)
2. Consider the proposer issuing `Accept(n, v')`. Before doing so, it received `Promise(n, ...)` from some Phase-1 quorum $Q_1$.
3. Because $Q_1 \cap Q_2 \ne \emptyset$, there is at least one acceptor $a \in Q_1 \cap Q_2$ that both accepted $(m, v)$ AND promised $n$.
4. Acceptor $a$ MUST have accepted $(m, v)$ **before** replying `Promise(n, ...)` — because if $a$ had promised $n > m$ first, its `n_promised` would already be $\ge n > m$, so Phase 2b would have rejected `Accept(m, v)`!
5. Since `n_accepted` only increases monotonically at $a$, when $a$ replies to `Prepare(n)`, its reported $n_a$ satisfies $m \le n_a < n$.
6. Therefore, across all replies in $Q_1$, the set of reported accepted ballots is non-empty, and its **maximum** $n_{\max}$ satisfies $m \le n_{\max} < n$.
7. By the **strong inductive hypothesis**, the proposal at ballot $n_{\max}$ MUST have value $v$.
8. By Phase 2a's rule, the proposer of $n$ sets $v' = v$. Thus every proposal with ballot $n > m$ also carries $v$, so no different value can ever be chosen! $\blacksquare$

#### Liveness, Dueling Proposers & Multi-Paxos
- **Why Paxos can livelock (respects FLP):** Two proposers $P_1, P_2$ can interleave infinitely:
  1. $P_1$ runs `Prepare(1)` $\to$ quorum promises `1`.
  2. Before $P_1$'s `Accept(1, X)` arrives, $P_2$ runs `Prepare(2)` $\to$ quorum promises `2`.
  3. $P_1$'s `Accept(1, X)` arrives $\to$ rejected ($1 < 2$). $P_1$ retries with `Prepare(3)` $\to$ quorum promises `3`.
  4. $P_2$'s `Accept(2, Y)` arrives $\to$ rejected ($2 < 3$). $P_2$ retries with `Prepare(4)` $\to$ infinite ping-pong!
- **Fixes:** Randomized backoff on NACK/timeout, or electing a single **distinguished proposer (leader)** via a failure detector / lease.
- **Multi-Paxos Optimization:** For replicated logs (sequence of consensus slots $1, 2, 3, \dots$), a stable leader runs **Phase 1 (`Prepare`) ONCE** for all future log slots $\ge k$, then commits each new client command with **Phase 2 (`Accept`/`Accepted`) only** — cutting steady-state latency from **2 RTTs to 1 RTT**!
- **Paxos vs. 2PC (`ProvidedPracticeQuestions.md` Q3 preview):** Paxos replicates **identical state** across $N$ homogeneous replicas, so any quorum intersection preserves every committed decision (tolerating $\lfloor(N-1)/2\rfloor$ crashes). **2PC** coordinates **independent shards/partitions** where each participant holds distinct data and local integrity constraints; a single dissenting shard MUST be able to abort, so 2PC requires **unanimity** (all $N$ "Yes"), not a quorum!

### 3.5 Worked Micro-Trace: 3-Proposer, 3-Acceptor Paxos (Showing Adoption of Highest `n_prev`) (corrected 2026-12-11: was "2-Proposer"; source T1, §3.5 setup & trace below use three proposers $P_1, P_2, P_3$)

**Setup:** 3 acceptors $A_1, A_2, A_3$ (quorum = 2). $P_1$ wants `X` (ballot 1), $P_2$ wants `Y` (ballot 2), $P_3$ wants `Z` (ballot 3).

| Step | Action | $A_1$ `(prom, acc, val)` | $A_2$ `(prom, acc, val)` | $A_3$ `(prom, acc, val)` | Key Outcome |
|---|---|---|---|---|---|
| 1 | $P_1$ sends `Prepare(1)` to $A_1, A_2$ | `(1, 0, -)` | `(1, 0, -)` | `(0, 0, -)` | $P_1$ gets quorum of empty promises; chooses own `X` |
| 2 | $P_1$ sends `Accept(1, X)`; reaches **$A_1$ only** (msg to $A_2$ delayed!) | `(1, 1, X)` | `(1, 0, -)` | `(0, 0, -)` | `X` is **NOT committed** (only 1 acceptor) |
| 3 | $P_2$ sends `Prepare(2)` to $A_2, A_3$ | `(1, 1, X)` | `(2, 0, -)` | `(2, 0, -)` | Both return `(0, -)`! $P_2$ chooses own `Y` |
| 4 | $P_2$ sends `Accept(2, Y)` to $A_2, A_3$ | `(1, 1, X)` | `(2, 2, Y)` | `(2, 2, Y)` | **POINT OF NO RETURN:** `Y` is **COMMITTED** on $\{A_2, A_3\}$! ($P_2$ crashes before Law/Decide!) |
| 5 | $P_1$'s delayed `Accept(1, X)` reaches $A_2$ | `(1, 1, X)` | `(2, 2, Y)` | `(2, 2, Y)` | **Rejected** at $A_2$ because $1 < n_{\text{promised}} = 2$ |
| 6 | $P_3$ sends `Prepare(3)` to $\{A_1, A_2\}$ | `(3, 1, X)` | `(3, 2, Y)` | `(2, 2, Y)` | $P_3$ receives **`(1, X)` from $A_1$** and **`(2, Y)` from $A_2$** |
| 7 | $P_3$ runs Phase 2a: picks **highest `n_prev`** ($\max(1, 2) = 2 \to$ **`Y`**!) | `(3, 3, Y)` | `(3, 3, Y)` | `(2, 2, Y)` | $P_3$ MUST abandon `Z` and ignore `(1, X)`, proposing `Accept(3, Y)` $\to$ `Y` is learned safely! |

---

## How Indy Could Twist This on the Final ("Algorithm Twists" & Proof Traps)

> **Exam Playbook:** When Indy modifies one line of a canonical algorithm, immediately test **(1) Safety** (try to build the smallest counter-example violating the invariant) and **(2) Liveness** (check if a node can stall forever). State your assumptions cleanly!

### Twist 1: Non-FIFO Channels in Chandy-Lamport
- **Claim:** Does CL still produce a consistent cut if channels can reorder messages? **NO — Safety (consistent cut) breaks.**
- **Minimal Counter-Example (2 processes $P_1, P_2$):**
  1. $P_1$ initiates snapshot: records $S_1$, sends `Marker` $M_{12}$ on $C_{12}$, starts recording $C_{21}$.
  2. Immediately after $S_1$, $P_1$ sends application message $m$ on $C_{12}$ (so $\text{send}(m) \notin C$).
  3. Because $C_{12}$ is **non-FIFO**, $m$ overtakes $M_{12}$ and arrives at $P_2$ **before** $M_{12}$!
  4. $P_2$ processes $m$ (so $\text{recv}(m) \in C$), and *then* receives $M_{12}$ and records $S_2$.
  5. **Violation:** $\text{send}(m) \to \text{recv}(m)$, $\text{recv}(m) \in C$, yet $\text{send}(m) \notin C$ ("send out, receive in"). Inconsistent cut!
- **Related Indy Twists to remember:**
  - *Lazy-Forwarding CL ([ProvidedPracticeQuestions.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/ProvidedPracticeQuestions.md) Q4):* Still **safe** if it terminates (FIFO + marker-before-next-app-message still holds!), but **not live** (never terminates if a process sends no more app messages).
  - *Skipping `k` in outgoing marker loop ([hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf) Q10):* Initiator never receives markers back on $C_{ji}$, breaking both termination and channel state!

### Twist 2: Causal Multicast Checks ONLY $V_m[j] = V_i[j] + 1$ (Drops $\forall k \ne j, V_m[k] \le V_i[k]$)
- **Claim:** Does this still guarantee Causal Ordering? **NO — it degrades to pure FIFO ordering and breaks causality.**
- **Minimal Counter-Example (3 processes $P_1, P_2, P_3$, all start `[0, 0, 0]`):**
  1. $P_1$ multicasts $m_1$ with `[1, 0, 0]`.
  2. $P_2$ receives and delivers $m_1$ ($V_2 = [1, 0, 0]$), then multicasts reply $m_2$ with `[1, 1, 0]`. So $\text{send}(m_1) \to \text{send}(m_2)$.
  3. $m_2$ arrives at $P_3$ before $m_1$. Under the modified rule, $P_3$ checks ONLY $V_{m_2}[2] = 1 = V_3[2] + 1$ — which **passes**!
  4. $P_3$ delivers $m_2$ **before** $m_1$, violating Causal Ordering!

### Twist 3: ISIS Delivers the Message with Lowest *Proposed* Priority Before It Is Marked *Deliverable*
- **Claim:** Does this still guarantee Total Order? **NO — Safety (Total Order) breaks.**
- **Minimal Counter-Example (2 processes $P_1, P_2$):**
  1. $P_1$ sends $m_1$; $P_1$ receives own $m_1$ first, assigns proposed priority `(1, 1)`.
  2. $P_2$ concurrently sends $m_2$; $P_2$ receives own $m_2$ first, assigns proposed priority `(1, 2)`.
  3. $P_2$ receives $m_1$, proposes `(2, 2)`. $P_1$ receives $m_2$, proposes `(2, 1)`.
  4. **Premature delivery at $P_1$:** $P_1$'s queue is `[(m1, (1,1), U), (m2, (2,1), U)]`. Under the buggy rule, $P_1$ delivers $m_1$ immediately because `(1, 1)` is currently lowest!
  5. Meanwhile, $m_2$'s agreed priority is $\max((1,2), (2,1)) = (2, 1)$ and $m_1$'s agreed priority is $\max((1,1), (2,2)) = (2, 2)$.
  6. $P_2$ receives $m_2$'s agreed priority `(2, 1)` (smaller than $m_1$'s `(2, 2)`) and delivers **$m_2$, then $m_1$**, whereas $P_1$ delivered **$m_1$, then $m_2$**. Total Order violated!

### Twist 4: Paxos Phase 2a Picks the *Lowest* `n_prev` OR the *Most Frequent* Value Instead of the *Highest* `n_prev`
- **Claim:** Does Paxos remain safe? **NO — Safety (Agreement) breaks in both variants!**
- **Variant 4a — Picking *Lowest* `n_prev` (3 acceptors $A_1, A_2, A_3$, quorum = 2):**
  *(Re-uses the exact setup of Micro-Trace 3.5!)*
  1. Ballot 1: `Accept(1, X)` accepted by **$A_1$ only** (`X` is NOT committed).
  2. Ballot 2: `Prepare(2)` hits $\{A_2, A_3\}$ (both empty) $\to$ `Accept(2, Y)` accepted by $\{A_2, A_3\}$. **`Y` IS COMMITTED!**
  3. Ballot 3: `Prepare(3)` hits $\{A_1, A_2\}$ $\to$ receives `(1, X)` and `(2, Y)`.
  4. Buggy Phase 2a picks **lowest `n_prev`** (`1` $\to$ `X`) and runs `Accept(3, X)` on $\{A_1, A_2\}$ $\to$ **`X` IS ALSO COMMITTED!** Two different values decided!
- **Variant 4b — Picking *Most Frequent* Value (5 acceptors $A_1..A_5$, quorum = 3):**
  1. Ballot 1: `Accept(1, X)` accepted by $\{A_1, A_2\}$ only (2 acceptors $<$ quorum 3 $\implies$ `X` NOT committed).
  2. Ballot 2: `Prepare(2)` hits $\{A_3, A_4, A_5\}$ (all empty) $\to$ `Accept(2, Y)` accepted by $\{A_3, A_4, A_5\}$ (3 acceptors = quorum $\implies$ **`Y` IS COMMITTED!**).
  3. Ballot 3: `Prepare(3)` hits $\{A_1, A_2, A_3\}$ $\to$ receives `(1, X)`, `(1, X)`, `(2, Y)`.
  4. Buggy Phase 2a picks **most frequent** value (`X`, count 2 vs `Y`, count 1) and runs `Accept(3, X)` on $\{A_1, A_2, A_3\}$ $\to$ **`X` IS ALSO COMMITTED!** Safety violated!

### Twist 5: Paxos with Non-Overlapping Quorums ($|Q_1| + |Q_2| \le N$) OR Dropping the `Prepare` Phase Entirely
- **Variant 5a — Non-Overlapping Quorums ($|Q_1| + |Q_2| \le N$):**
  - **Unsafe!** Example: $N = 4$, $|Q_1| = 2, |Q_2| = 2$. $P_1$ runs ballot 1 on $\{A_1, A_2\}$ and commits `X`. $P_2$ runs ballot 2 on disjoint $\{A_3, A_4\}$, sees zero promises with `X`, and commits `Y`. Agreement violated!
  - **Contrast (Exam Trap from [hw3.fa26.pdf](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week8/Homework%203/hw3.fa26.pdf) Q4iii):** Asymmetric quorums ARE **safe** as long as $|Q_1| + |Q_2| > N$! For example, Election threshold $|Q_1| = \lfloor N/3 \rfloor + 1$ and Bill threshold $|Q_2| = \lfloor 2N/3 \rfloor + 1$ sum to $N+1$ or $N+2 > N$, so every Election quorum STILL intersects every Bill quorum! (Two Election quorums need *not* intersect each other because unique ballot numbers prevent two leaders from sharing a ballot.)
- **Variant 5b — Dropping Phase 1 (`Prepare`) Entirely (Going straight to `Accept(n, v)`):**
  - **Unsafe!** Without Phase 1, a higher proposer neither discovers committed values nor blocks late lower ballots via `n_promised`.
  - **Minimal Counter-Example (3 acceptors $A_1, A_2, A_3$, quorum = 2):**
    1. $P_1$ sends `Accept(1, X)` to $\{A_1, A_2\}$ $\to$ both accept $\to$ **`X` IS COMMITTED!**
    2. $P_2$ (unaware of `X`) immediately sends `Accept(2, Y)` to $\{A_2, A_3\}$. Because $2 \ge 1$ at $A_2$ and $2 \ge 0$ at $A_3$, both accept (`A2` overwrites `(1, X)` with `(2, Y)`) $\to$ **`Y` IS ALSO COMMITTED!** Agreement violated!

---

## Local Note Gaps & Gotchas

When reviewing your own Week 7 markdown notes, watch out for these concrete errors and omissions:

1. **CRITICAL TYPO in [Lec4FLPProof.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%203%20Paxos/Lec4FLPProof.md#L6):** Says *"In an **synchronous** system, no consensus protocol always terminates if even one process may crash."* This is backwards — FLP is strictly for **asynchronous** systems! (Also omits Lemmas 1–3, the Case I / Case II split for $p' \ne p$ vs $p' = p$, and admissible runs.)
2. **CRITICAL OMISSION in [Lec3Paxos.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%203%20Paxos/Lec3Paxos.md#L24):** Says *"If any Phase 1 reply carried a prior accepted v', propose that v'"* — omits that when **multiple** acceptors return different prior accepted values, the proposer MUST pick the value with the **highest ballot number `n_prev`**! Also omits Lamport's `Prepare`/`Promise`/`Accept`/`Accepted` names, the `n > n_promised` vs `n >= n_promised` rules, dueling proposers livelock, and Multi-Paxos.
3. **MISSING ALGORITHM in [Lec2&Lec3ImplementingMulticastOrdering.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%202%20Multicast/Lec2&Lec3ImplementingMulticastOrdering.md):** Covers only sequencer-based Total Order and completely omits the **ISIS decentralized total-order algorithm** (proposed/agreed priorities, hold-back queue, deliverable flag). Also cuts off mid-word on line 69 (`Reme`), and line 7 says `Pi(j)` is the last sequence number *"received"* rather than **delivered** (a classic exam trap: buffered receipts do NOT update the vector!).
4. **IMPRECISION in [Lec2GlobalSnapshotAlgorithm.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%201%20Snapshot/Lec2GlobalSnapshotAlgorithm.md#L33-L35):** First-marker rule says *"mark that channel as empty, send marker on every outgoing channel, start recording every incoming channel"* — clarify that you start recording every **other** incoming channel ($C_{ji}$ for $j \ne i, k$), NOT $C_{ki}$ which was just closed as empty, while you DO still send a marker on outgoing $C_{ik}$ back to $P_k$!
5. **TERMINOLOGY SLIP in [Lec4SafetyAndLiveness.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%201%20Snapshot/Lec4SafetyAndLiveness.md#L10):** Calls consensus termination *"Consensus is sound (every process eventually decides)"* — **termination** is liveness, whereas **soundness/agreement/validity** are safety properties.
6. **OMISSION in [Lec5VirtualSynchrony.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%202%20Multicast/Lec5VirtualSynchrony.md):** Explains the view contract clearly, but omits the **Flush protocol** mechanism (re-sending unstable messages + FIFO `Flush` barrier before installing $V_{k+1}$).
7. **MINOR TYPO in [Lec2ConsensusInSynchronousSystems.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week7/Lesson%203%20Paxos/Lec2ConsensusInSynchronousSystems.md#L13):** Writes `Values^0_1 = {}` instead of `Values^0_i = {}`.
