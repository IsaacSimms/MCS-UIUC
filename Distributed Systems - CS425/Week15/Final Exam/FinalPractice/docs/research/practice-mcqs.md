---
topic: "CS 425 Cumulative Final Exam — Multiple Choice Practice Set"
question_count: 45
post_midterm_ratio: "32/45 (71.1%)"
researched: 2026-12-11
reconciled: 2026-12-11
confidence: high
sources:
  - "exam-shape.md"
  - "MidtermPractice/GeneratedPracticeMCQs.md"
  - "MidtermPractice/MultipleChoicePracticeExam/MultipleChoiceQuestionsFromPracticeExam.md"
  - "02-content-snapshots-multicast-paxos.md"
  - "03-content-election-raft-mutex.md"
  - "04-content-concurrency-replication-2pc.md"
  - "05-content-streams-graphs-networks-scheduling.md"
  - "06-content-dfs-dsm-sensor-networks.md"
  - "07-content-security-datacenter-outages.md"
  - "01-content-pre-midterm-review.md"
---

# CS 425 Final Exam — Multiple Choice Practice Set (45 Questions)

**Instructions:** Select the **ONE BEST** answer (`a`, `b`, `c`, or `d`) for every question. No partial credit. Budget roughly **1.5–2 minutes per question** (~75–90 minutes for the full 45-question drill; keep blank scratch paper and a basic scientific calculator handy, mirroring ProctorU Record+ conditions).

- **Section A (Q1–Q32):** Post-Midterm Core — 32 questions (**71.1%**)
- **Section B (Q33–Q45):** Pre-Midterm Cumulative — 13 questions (**28.9%**)

> **Spoiler Guard:** All answers and worked explanations sit strictly below the `---` barrier after Q45. Do **not** scroll past Q45 until you have recorded all 45 answers.

---

## Section A — Post-Midterm Core (Q1–Q32)

### Week 7: Global Snapshots, Multicast, Virtual Synchrony, Consensus, FLP & Paxos (Q1–Q7)

**Use the following scenario for Questions 1 and 2.**

Three processes $P_1, P_2, P_3$ are connected by reliable, unidirectional **FIFO** channels in a complete graph (no failures). Initially, each process holds a bank balance of $\$100$ (global invariant: $\$300$). The following events occur in real-time order:

1. $P_2$ sends application message `m1` (transferring $\$25$ to $P_1$), debiting its balance to $\$75$.
2. $P_1$ initiates the **Chandy–Lamport** global snapshot algorithm (records its local state $S_1$, sends markers $M_{12}, M_{13}$, and begins recording $C_{21}, C_{31}$).
3. $P_3$ sends application message `m2` (transferring $\$10$ to $P_2$), debiting its balance to $\$90$.
4. $P_3$ receives $M_{13}$ (its first marker), records $S_3$, and sends $M_{31}, M_{32}$.
5. $P_2$ receives `m2` (crediting $\$10$ so its balance becomes $\$85$), and **then** receives $M_{12}$ (its first marker), records $S_2$, and sends $M_{21}, M_{23}$.
6. $P_1$ receives `m1` on $C_{21}$ (crediting $\$25$ so its balance becomes $\$125$), and **then** receives $M_{21}$ on $C_{21}$.
7. All remaining markers ($M_{31}, M_{32}, M_{23}$) arrive with no additional application messages sent.

**1.** What is the final global snapshot recorded by Chandy–Lamport (local states $S_1, S_2, S_3$ and all non-empty recorded channel states)?

- a. $S_1 = \$125,\; S_2 = \$85,\; S_3 = \$90$; all channels empty
- b. $S_1 = \$100,\; S_2 = \$85,\; S_3 = \$90$; only $C_{21} = \langle \$25 \rangle$
- c. $S_1 = \$100,\; S_2 = \$75,\; S_3 = \$90$; $C_{21} = \langle \$25 \rangle$ and $C_{32} = \langle \$10 \rangle$
- d. $S_1 = \$100,\; S_2 = \$85,\; S_3 = \$90$; $C_{21} = \langle \$25 \rangle$ and $C_{32} = \langle \$10 \rangle$

**2.** Referring to the same Chandy–Lamport snapshot model, which of the following statements about consistent cuts, safety/liveness, and stable properties is **FALSE**?

- a. If channel $C_{12}$ were **non-FIFO** and an application message sent by $P_1$ after recording $S_1$ overtook $M_{12}$ and arrived at $P_2$ before $M_{12}$, the resulting cut would violate consistency (a **safety** violation).
- b. If every process delayed sending its outgoing markers until it next sent an application message ("lazy forwarding"), any terminating snapshot would still be a consistent cut (**safety** holds), but termination (**liveness**) would no longer be guaranteed.
- c. Because $S_{\text{snap}}$ satisfies the reachability sandwich $S_{\text{init}} \leadsto S_{\text{snap}} \leadsto S_{\text{final}}$, if a stable property such as **deadlock** holds in $S_{\text{snap}}$, it is guaranteed to hold in $S_{\text{final}}$.
- d. Because $S_{\text{snap}}$ is a consistent cut, if the non-stable predicate *"at least one message is currently in transit"* is true in $S_{\text{snap}}$, that predicate must have held at some real wall-clock instant during execution and must still hold in $S_{\text{final}}$.

---

**3.** Three processes $P_1, P_2, P_3$ run the Birman–Schiper–Stephenson **Causal Multicast** protocol with all local vectors initialized to `[0, 0, 0]`:

1. $P_1$ multicasts $m_1$.
2. $P_2$ receives and delivers $m_1$, then multicasts $m_2$.
3. Before receiving $m_2$, $P_1$ multicasts $m_3$.
4. At $P_3$ (still at `V_3 = [0, 0, 0]`), messages arrive from the network in the order **$m_2$, then $m_3$** (with $m_1$ still delayed in transit).

Immediately after $m_2$ and $m_3$ arrive at $P_3$, what has $P_3$ done under **Causal Multicast**, and how would **FIFO Multicast alone** behave?

- a. Under Causal Multicast, $P_3$ buffers **both** $m_2$ and $m_3$ (leaving `V_3 = [0, 0, 0]`); under FIFO Multicast alone, $P_3$ would deliver $m_2$ immediately and buffer $m_3$.
- b. Under Causal Multicast, $P_3$ delivers $m_2$ immediately (setting `V_3 = [1, 1, 0]`) and buffers $m_3$; under FIFO Multicast alone, $P_3$ would buffer both $m_2$ and $m_3$.
- c. Under Causal Multicast, $P_3$ buffers $m_2$ and delivers $m_3$ immediately (setting `V_3 = [2, 0, 0]`); under FIFO Multicast alone, $P_3$ would deliver both immediately.
- d. Under both Causal Multicast and FIFO Multicast, $P_3$ buffers both $m_2$ and $m_3$ until $m_1$ arrives.

---

**4.** Two processes $P_1$ and $P_2$ run the decentralized **ISIS Total-Order Multicast** algorithm (both start with $P = 0, A = 0$). Concurrently, $P_1$ multicasts $m_1$ and $P_2$ multicasts $m_2$:

- Each process receives its own message first: $P_1$ proposes `(1, 1)` for $m_1$, and $P_2$ proposes `(1, 2)` for $m_2$.
- Each then receives the other's message: $P_1$ proposes `(2, 1)` for $m_2$, and $P_2$ proposes `(2, 2)` for $m_1$.

Suppose $P_1$ receives the agreed priority for $m_2$ **before** receiving the agreed priority for $m_1$. What must $P_1$ do at that moment, and what is the final delivery order at both processes?

- a. $P_1$ immediately delivers $m_2$ (since $m_2$ is `deliverable`), and later delivers $m_1$; both deliver $(m_2, m_1)$.
- b. $P_1$ immediately delivers $m_1$ (since `(1, 1)` is the smallest priority in its queue), and then delivers $m_2$; both deliver $(m_1, m_2)$.
- c. $P_1$ delivers **neither** message yet because the head of its queue (`m1`, `(1, 1)`) is still `undeliverable`; once `m1`'s agreed priority `(2, 2)` arrives and re-sorts the queue, both processes deliver **$m_2$, then $m_1$**.
- d. $P_1$ delivers **neither** message yet, and once `m1`'s agreed priority `(2, 2)` arrives, both processes deliver **$m_1$, then $m_2$** because $P_1$ has the smaller process ID.

---

**5.** A group in view $V_1 = \{P_1, P_2, P_3\}$ uses **Virtual Synchrony** over reliable FIFO channels. $P_3$ crashes, and the membership service initiates a view transition to $V_2 = \{P_1, P_2\}$. Suppose $P_1$ modifies the Flush protocol so that after re-multicasting its own unstable $V_1$ messages and sending `Flush(V1)` to $P_2$, $P_1$ **immediately installs $V_2$ without waiting to receive `Flush(V1)` from $P_2$**. What breaks?

- a. An unstable message $m$ that $P_2$ received from $P_3$ (before $P_3$ crashed) and re-multicasts to $P_1$ can arrive at $P_1$ **after** $P_1$ has already installed $V_2$, violating Virtual Synchrony's guarantee that all surviving members transitioning $V_1 \to V_2$ deliver the exact same set of messages in $V_1$.
- b. Nothing breaks, because reliable FIFO channels automatically deliver $P_2$'s re-multicast before $P_1$ can execute its local `install(V2)` call.
- c. Only **liveness** breaks (the view change deadlocks), because $P_2$ will never receive `Flush(V1)` from $P_1$.
- d. Virtual Synchrony still holds, because messages sent by a crashed process ($P_3$) are never allowed to be delivered by surviving processes.

---

**6.** Which of the following statements about Consensus, the $(f + 1)$-round synchronous FloodSet algorithm, and the **FLP Impossibility Theorem** is **TRUE**?

- a. Running FloodSet for only $f$ rounds in a synchronous system with at most $f$ crash failures still guarantees Agreement, though it may violate Validity.
- b. Running the $(f + 1)$-round FloodSet algorithm in an **asynchronous** system with $N = 3$ and $f = 1$ still guarantees Agreement as long as **zero** processes actually crash.
- c. FLP proves that in an asynchronous system with a reliable network and at most one crash failure, no **deterministic** consensus protocol can guarantee both Safety (Agreement/Validity) and Liveness (Termination) — which also implies reliable Total-Order Multicast (Atomic Broadcast) is impossible in that model.
- d. Because of FLP, Paxos sacrifices Safety (Agreement) during long network delays in order to guarantee Termination in every asynchronous execution.

---

**7.** Five acceptors $A_1, \dots, A_5$ run Single-Decree **Paxos** with majority quorums ($|Q_1| = |Q_2| = 3$). Initially all acceptors have `(n_promised=0, n_accepted=0, v_accepted=null)`:

1. Proposer $P_1$ completes Phase 1 at ballot `1` and sends `Accept(1, X)`, which is received and accepted **only** by $A_1$ and $A_2$.
2. Proposer $P_2$ runs `Prepare(2)` on $\{A_3, A_4, A_5\}$ (all return empty promises), then runs `Accept(2, Y)` on $\{A_3, A_4, A_5\}$ — all three accept `(2, Y)` (committing `Y`), and $P_2$ immediately crashes before broadcasting `Decide(Y)`.
3. Proposer $P_3$ (whose own preferred value is `Z`) runs `Prepare(3)` on $\{A_1, A_2, A_3\}$ and receives promises carrying `(1, X)`, `(1, X)`, and `(2, Y)`.

What MUST $P_3$ propose in Phase 2a, and what would happen if $P_3$ instead picked the **most frequently reported** value?

- a. $P_3$ must send `Accept(3, X)` because `X` appears on a majority (2 of 3) of the Phase-1 replies; picking `Y` would violate Agreement.
- b. $P_3$ must send `Accept(3, Y)` because `Y` has the **highest** previously accepted ballot (`2 > 1`); picking the most frequent value `X` allows `X` to be chosen after `Y` was already committed, violating Agreement.
- c. $P_3$ may freely send `Accept(3, Z)` because neither `X` nor `Y` reached a majority of the 5 acceptors within $Q_1$.
- d. $P_3$ must abort ballot `3` and retry with ballot `4` because $Q_1$ returned two conflicting accepted values.

---

### Week 9: Leader Election, ZooKeeper/Chubby, Raft & Mutual Exclusion (Q8–Q14)

**8.** Eight processes ($N = 8$) are arranged in a unidirectional clockwise ring for **Chang–Roberts Ring Leader Election** (CS 425 single-initiator formulation including the `Elected` announcement), with IDs in clockwise order:

`14 → 5 → 9 → 3 → 11 → 7 → 12 → 6 → (back to 14)`

Process `9` initiates an election (no failures). How many total messages (`Election` + `Elected`) are transmitted before the election terminates?

- a. `16`
- b. `18`
- c. `22`
- d. `23`

---

**9.** Seven processes with IDs `1, 2, 3, 4, 5, 6, 7` run the **Bully** leader election algorithm (CS 425 convention: each alive process sends `Election` to **all** higher-ID processes, including crashed ones; each alive higher-ID process replies `OK` and starts its own election if not already running; the highest alive process sends `Coordinator` to all lower-ID processes).

Processes `6` and `7` have both crashed. Process `1` detects the failure and starts an election. How many total messages (`Election` + `OK` + `Coordinator`) are sent?

- a. `34`
- b. `24`
- c. `30`
- d. `36`

---

**10.** Which of the following statements about leader election in **Bully**, **Google Chubby**, and **Apache ZooKeeper** is **FALSE**?

- a. In an asynchronous network (or if timeout $T$ is set smaller than actual round-trip delay), the Bully algorithm can violate **Safety** by electing two simultaneous coordinators.
- b. In a Chubby cell with $N = 6$ replica servers, the minimum quorum size required to elect a master safely is **4** servers.
- c. In ZooKeeper's client leader-election recipe, each candidate creates an `EPHEMERAL | SEQUENTIAL` znode, the **lowest** sequence number is the leader, and every other candidate watches only the next-lower znode (`znode_{i-1}`) to avoid the herd effect.
- d. In ZooKeeper's client leader-election recipe, every candidate places a watch directly on the current leader's znode so that upon leader crash, all candidates wake up simultaneously and elect the **highest** sequence number.

---

**11.** A 5-server **Raft** cluster (`S1`–`S5`) is in **Term 4**. `S1` has just been elected leader for Term 4 and has replicated its old Term 2 entry to `S3`, producing the following logs (shown as `[index: term]`):

- `S1`: `[1: T1], [2: T2]`
- `S2`: `[1: T1], [2: T2]`
- `S3`: `[1: T1], [2: T2]`
- `S4`: `[1: T1]`
- `S5` (currently crashed): `[1: T1], [2: T3]`

Why does Raft **forbid** `S1` from immediately committing `[2: T2]` purely by counting replicas (even though `{S1, S2, S3}` is a majority of 5)?

- a. Because `[2: T2]` and `S5`'s `[2: T3]` violate Raft's Log Matching Property, making `S1`'s Term 4 election illegal.
- b. Because if `S1` crashes before replicating a Term 4 entry, `S5` can reboot, win a Term 5 election (its `lastLogTerm = T3 > T2` makes its log more up-to-date than `S2, S3, S4`), and overwrite `[2: T2]` with `[2: T3]`, violating State Machine Safety.
- c. Because Raft requires a leader to replicate any previous-term entry to **all 5** servers before committing it.
- d. Because upon becoming Term 4 leader, `S1` is required to truncate `[2: T2]` from its own log until `S5` recovers.

---

**12.** Which of the following statements about **Raft's** safety invariants and RPC rules is **FALSE**?

- a. **Election Safety** ensures at most one leader is elected in any given term, because a candidate needs a majority of votes and each server persists `votedFor` and grants at most one vote per term.
- b. **Log Matching** guarantees that if two logs contain an entry with the same index and term, they store the same command and are identical in all preceding entries (`1 .. index - 1`).
- c. If a candidate has `(lastLogTerm = 4, lastLogIndex = 5)` and a voter has `(lastLogTerm = 3, lastLogIndex = 9)`, the voter must **reject** `RequestVote` because the voter's log is longer.
- d. If a follower receives an `AppendEntries` RPC whose `(prevLogIndex, prevLogTerm)` does not match its local log, the follower replies `false`, causing the leader to decrement `nextIndex` for that follower and retry.

---

**13.** Consider distributed mutual exclusion across $N = 6$ processes (reliable FIFO channels, no failures) comparing **Central Server**, **Token Ring**, and **Ricart–Agrawala**. Which statement is **TRUE**?

- a. Central Server satisfies Causal Ordering (ME3) because the single server processes incoming `Request` messages in FIFO arrival order.
- b. Ricart–Agrawala has a synchronization delay of **1 message time** (direct deferred `Reply` on `exit()`) and uses exactly **$2(N - 1) = 10$** unicast messages per CS execution, even when multiple processes contend simultaneously.
- c. Modifying Ricart–Agrawala to compare a process's **current** Lamport clock `(L_i, i)` instead of its saved request timestamp `(myReqTs, i)` preserves Safety (ME1) and only violates Causal Ordering (ME3).
- d. Token Ring has a constant client delay of 1 message time and consumes zero network bandwidth while no process wants the critical section.

---

**14.** Consider **Basic Maekawa's algorithm** (without `FAILED`/`INQUIRE`/`YIELD`) on $N = 3$ processes with voting sets $V_1 = \{P_1, P_2\}$, $V_2 = \{P_2, P_3\}$, $V_3 = \{P_3, P_1\}$, and its general scaling to $N$ processes with optimal voting-set size $K \approx \sqrt{N}$. Which statement is **TRUE**?

- a. Basic Maekawa guarantees **Safety (ME1)** on these voting sets, **can deadlock** if $P_1, P_2, P_3$ call `enter()` concurrently (each voting for itself first), and scales to **$3\sqrt{N}$** messages per CS execution ($2\sqrt{N}$ enter + $\sqrt{N}$ exit) with a synchronization delay of **2** message times.
- b. Because every pair of voting sets overlaps, Basic Maekawa guarantees **both** Safety (ME1) and Liveness (ME2) on these voting sets without needing vote-revocation messages.
- c. Basic Maekawa violates Safety on these voting sets because no single process belongs to all three voting sets ($V_1 \cap V_2 \cap V_3 = \emptyset$).
- d. Basic Maekawa requires $4\sqrt{N}$ messages per CS execution ($2\sqrt{N}$ enter + $2\sqrt{N}$ exit) and achieves a synchronization delay of **1** message time.

---

### Week 10: RPCs, Serial Equivalence, 2PL, OCC/TO, Replication, Consistency, Quorums & 2PC (Q15–Q22)

**15.** A single key-value server initially holds `x = 0` and uses **at-least-once** RPC semantics (clients retry on timeout; the server performs no duplicate filtering):

1. Client `C1` issues `W(x = 2)`, the server executes it, and the reply is lost.
2. Before `C1`'s retry arrives, Client `C2` executes `R(x) -> 2` and then `W(x = 3)` (acknowledged).
3. `C1`'s retried `W(x = 2)` arrives and executes at the server, and `C1` receives the ack.
4. Finally, `C2` executes `R(x) -> 2`.

Which statement is **TRUE**?

- a. Because `W(x = 2)` is an idempotent assignment, this execution is still **linearizable** and sequentially consistent.
- b. This execution violates **Linearizability**, but still satisfies **Sequential Consistency** because `C1`'s write overlapped `C2`'s operations.
- c. This execution violates **both Linearizability and Sequential Consistency** because `C1`'s single logical write appears to take effect twice; preventing duplicate execution requires **at-most-once** server-side deduplication (though true **exactly-once** remains impossible under arbitrary crashes and network loss).
- d. Switching to **maybe** RPC semantics guarantees that every write executes at least once even when request packets are lost or the server crashes before executing.

---

**16.** Two transactions $T_1$ and $T_2$ access objects `x` and `y`:

- $T_1$: `R(x)`, `R(y)`, `W(y)`
- $T_2$: `R(x)`, `W(x)`, `R(y)`

Consider two interleaved schedules:

- **Schedule I:** `T1:R(x) → T2:R(x) → T1:R(y) → T2:R(y) → T1:W(y) → T2:W(x)`
- **Schedule II:** `T2:R(x) → T1:R(x) → T1:R(y) → T1:W(y) → T2:R(y) → T2:W(x)`

Which statement is **TRUE**?

- a. **Both** Schedule I and Schedule II are serially equivalent to `(T1; T2)`.
- b. Schedule I is serially equivalent to `(T1; T2)`, while Schedule II is **not** serially equivalent.
- c. **Neither** Schedule I nor Schedule II is serially equivalent.
- d. Schedule I is **not** serially equivalent (conflict cycle $T_1 \to T_2$ on `x` and $T_2 \to T_1$ on `y`), whereas Schedule II **is** serially equivalent to **`(T1; T2)`** (even though $T_2$ executed the first operation).

---

**17.** Which of the following statements about **2PL**, **Strict 2PL**, **Deadlocks**, and **Timestamp Ordering (TO)** is **TRUE**?

- a. Strict 2PL is deadlock-free because every transaction releases all its locks atomically at commit or abort.
- b. Plain 2PL prevents cascading aborts as long as no transaction acquires a lock after releasing its first lock.
- c. Under Strict 2PL with Read–Write locks, two transactions operating on only a **single** shared object `x` can still deadlock if both acquire `RL(x)` and then both attempt to promote `RL(x)` to `WL(x)`.
- d. Under Basic Timestamp Ordering (TO), when $T_i$ requests `Write(O)` and `read-TS(O) > TS(T_i)`, $T_i$ blocks until the younger reader commits rather than aborting.

---

**18.** Three transactions execute under **Kung–Robinson Optimistic Concurrency Control (OCC)** with serial backward validation (writes go to private workspaces and are published atomically on commit):

- $T_1$: $RS = \{A, B\}$, $WS = \{B\}$; Read `[t=1..3]`, Validate/Write/Commit at `t=4`.
- $T_2$: $RS = \{A, C\}$, $WS = \{A\}$; Read `[t=2..5]`, Validate at `t=6` (commits immediately at `t=6` if valid).
- $T_3$: $RS = \{B, C\}$, $WS = \{C\}$; Read `[t=3..6]`, Validate at `t=7`.

What is the validation outcome for $T_2$ and $T_3$?

- a. **$T_2$ commits** (since $WS(T_1) \cap RS(T_2) = \emptyset$), and **$T_3$ aborts** (since $WS(T_1) \cap RS(T_3) = \{B\} \neq \emptyset$), with zero cascading aborts.
- b. **Both $T_2$ and $T_3$ abort**, because $RS(T_1) \cap WS(T_2) = \{A\} \neq \emptyset$ and $WS(T_1) \cap RS(T_3) = \{B\} \neq \emptyset$.
- c. **$T_2$ aborts** (conflict on `A`), and **$T_3$ commits** (since $T_2$ aborted).
- d. **Both $T_2$ and $T_3$ commit**, because their write sets $\{B\}, \{A\}, \{C\}$ are pairwise disjoint.

---

**19.** Compare **Passive (Primary–Backup)** replication and **Active (Replicated State Machine)** replication. Which of the following statements is **FALSE**?

- a. In Active Replication, every replica must execute requests **deterministically**, because feeding identical inputs in the same total order must yield identical replica states.
- b. In Active Replication, front ends multicast every operation to all replicas via **Total-Order Multicast** (paired with Virtual Synchrony for view changes), allowing crash masking without electing a new primary.
- c. In Passive Replication, if the primary crashes, the backups must run a leader election to choose a new primary, introducing a failover pause.
- d. In Passive Replication where the primary executes requests and ships resulting state updates to backups, every backup must still independently execute non-deterministic operations identically, so Passive Replication cannot tolerate non-deterministic server logic.

---

**20.** Which of the following statements about **Linearizability**, **Sequential Consistency (SC)**, and **One-Copy Serializability (1SR)** is **FALSE**?

- a. Linearizability is a **local (composable)** property: if every individual object's history is linearizable, the combined multi-object history is linearizable.
- b. Sequential Consistency is **also local (composable)**: if two FIFO queues $p$ and $q$ are each individually sequentially consistent, their combined multi-object history is guaranteed to be sequentially consistent.
- c. A replicated transaction history can be strictly **serial** in wall-clock time ($T_1$ finishes completely before $T_2$ starts) and yet still **violate One-Copy Serializability (1SR)** if replicas hold divergent versions.
- d. Every linearizable execution is sequentially consistent, whereas a sequentially consistent execution may reorder non-overlapping operations issued by different processes relative to real time.

---

**21.** A replicated file uses **Gifford's Weighted Quorum Consensus** across 5 replicas with vote weights:
`R1: 2 votes`, `R2: 2 votes`, `R3: 1 vote`, `R4: 1 vote`, `R5: 0 votes` (weak representative / read cache).

Which `(R, W)` quorum configuration satisfies **both** of Gifford's required quorum inequalities?

- a. `R = 4, W = 3`
- b. `R = 2, W = 4`
- c. `R = 1, W = 5`
- d. `R = 3, W = 4`

---

**22.** In **Two-Phase Commit (2PC)**, participant `P1` has force-written `<Prepared>` (with its tentative writes) to its WAL and sent `Vote-Yes` to coordinator `C`. Coordinator `C` then crashes before sending any Phase-2 decision. Which statement is **TRUE**?

- a. After its timeout expires, `P1` may safely **unilaterally abort** and release its locks, because no participant can have committed yet.
- b. `P1` is in the **Uncertain (Prepared)** state and **must block** (retaining its locks and unable to unilaterally commit or abort) until `C` recovers — or until a reachable peer that already learned `C`'s decision informs `P1`.
- c. To make 2PC non-blocking, `C` should commit the transaction as soon as a **majority quorum** of participants vote `Yes`, just like Raft/Paxos.
- d. `P1` is only required to persist `<Prepared>` to its WAL *after* receiving `Commit` from `C`, so if `P1` also crashes before Phase 2 it may unilaterally abort upon reboot.

---

### Week 11: Stream Processing, Graph Processing, Network Structure & Scheduling (Q23–Q26)

**23.** In an **Apache Storm** word-count topology (default anchored emits + ackers):

- A Spout emits root tuple $T_0$ (`0x5A`) to a Splitter Bolt (parallelism 4), which emits anchored word tuples $C_1$ (`0x3C`) and $C_2$ (`0x65`) and calls `ack(T_0)` (sending `T_0 XOR C_1 XOR C_2` to the acker).
- Both children are sent to a stateful Counter Bolt (parallelism 4).
- Suppose Counter Bolt 1's `ack(C_1)` reaches the acker **before** Splitter's ack message, followed by Splitter's ack message, followed by Counter Bolt 2's `ack(C_2)`.

Which statement is **TRUE**?

- a. Splitter $\to$ Counter must use **Fields grouping** (on the word field) for accurate counts; because XOR is commutative and associative, `ack_val` still reaches **`0`** despite out-of-order acks, giving **at-least-once** processing (with $O(1)$ state per root tuple).
- b. Splitter $\to$ Counter should use **Shuffle grouping** for accurate word counts, and the out-of-order `ack(C_1)` causes `ack_val` to stay non-zero (`0x66`), forcing a timeout replay after 30 s.
- c. Default anchored Storm XOR acking guarantees **exactly-once** processing without needing Trident, because each tuple ID is XORed out to `0` exactly once.
- d. If a bolt calls `emit(newValues)` **without** anchoring to `inputTuple` and that child fails downstream, `ack_val` remains non-zero so the Spout still replays $T_0$.

---

**24.** Which of the following statements about distributed graph processing in **Pregel (BSP)** and **PowerGraph** is **FALSE**?

- a. A Pregel job terminates at the end of superstep $S$ if and only if **all vertices are inactive** (have called `VoteToHalt()`) **and zero messages are in flight** for superstep $S + 1$.
- b. Messages sent by a vertex during superstep $S$ are delivered at the start of superstep $S + 1$ (never in $S$), automatically reactivating any inactive recipient vertex.
- c. A Pregel **Combiner** can safely compute the exact **median** of incoming messages targeting the same destination vertex, because Pregel guarantees all messages for a destination are combined in a single global pass.
- d. On skewed power-law graphs, **PowerGraph** mitigates high-degree hub bottlenecks by replacing Pregel's edge-cut (`hash(ID) mod N`) with **vertex-cuts** that assign edges evenly and split hub vertices into one master plus multiple mirrors.

---

**25.** Compare **Watts–Strogatz Small-World** networks ($0 < \beta \ll 1$) and **Barabási–Albert Power-Law (Scale-Free)** networks ($P(k) \propto k^{-\alpha}$). Which statement is **TRUE**?

- a. Every Watts–Strogatz small-world network has a heavy-tailed power-law degree distribution and rapidly disconnects when a small fraction of highest-degree nodes are targeted.
- b. On a **log–log** plot of $P(k)$ vs. $k$, a power-law network produces a straight line of slope $-\alpha$, and it is highly resilient to **random** node failures yet extremely fragile under **targeted attacks on high-degree hubs**.
- c. Rewiring a tiny fraction $\beta$ of edges in a regular ring lattice causes clustering coefficient $C(\beta)$ to collapse immediately to $k/N$, while average path length $L(\beta)$ remains linear in $N$.
- d. In an Erdős–Rényi random graph $G(N, p)$, both clustering coefficient $C$ and average path length $L$ are high.

---

**26.** A multi-tenant cluster has total capacity **18 CPUs and 36 GB RAM** and schedules tasks using **Dominant Resource Fairness (DRF)**:

- **Job A** demands $\langle 2\text{ CPUs},\; 8\text{ GB RAM} \rangle$ per task.
- **Job B** demands $\langle 3\text{ CPUs},\; 2\text{ GB RAM} \rangle$ per task.

What is the DRF task allocation `(tasks for Job A, tasks for Job B)` and each job's resulting dominant share?

- a. Job A: **3 tasks**, Job B: **3 tasks** (dominant shares $2/3$ and $1/2$)
- b. Job A: **3 tasks**, Job B: **4 tasks** (both with dominant share **$2/3$**)
- c. Job A: **4 tasks**, Job B: **2 tasks** (both with dominant share $8/9$)
- d. Job A: **2 tasks**, Job B: **4 tasks** (dominant shares $4/9$ and $2/3$)

---

### Week 12: Distributed File Systems (NFS/AFS), DSM & Sensor Networks (Q27–Q29)

**27.** An **NFSv3** client caches a block of file `F` with freshness interval $t = 30\text{ s}$:

- At $T = 10\text{ s}$, the client validates the block (`Tc = 10`, `Tm_client = 5`, cached data = `"v1"`).
- At $T = 22\text{ s}$, another client overwrites `F` on the server with `"v2"` (`Tm_server = 22`, write-through).
- Without closing or reopening the file, the first client reads the cached block at **$T = 35\text{ s}$** and reads it again at **$T = 42\text{ s}$**.

What values does the first client read at $T = 35\text{ s}$ and $T = 42\text{ s}$, and how does **AFS** handle cache validation?

- a. `"v1"` at $T = 35\text{ s}$ and `"v1"` at $T = 42\text{ s}$; AFS validates via periodic `getattr` polling just like NFS.
- b. `"v2"` at $T = 35\text{ s}$ and `"v2"` at $T = 42\text{ s}$; AFS pushes individual modified blocks to `Vice` immediately on every `write()`.
- c. `"v1"` at $T = 35\text{ s}$ and `"v2"` at $T = 42\text{ s}$; in AFS, `Vice` breaks the first client's **callback promise** when the second client calls `close()`, so the first client fetches `"v2"` on its next `open()` without `getattr` polling.
- d. `"v1"` at $T = 35\text{ s}$ and `"v2"` at $T = 42\text{ s}$; in AFS, `Vice` is completely stateless and drops all client metadata on every `close()`.

---

**28.** Which of the following statements about page-based **Distributed Shared Memory (IVY Write-Invalidate)** and **Release Consistency (RC)** is **FALSE**?

- a. Under IVY Write-Invalidate, a state in which `P1` holds page `X` in `R` mode while `P2` simultaneously holds page `X` in `W` mode is illegal because it violates the Single-Writer / Multiple-Reader (SWMR) invariant.
- b. **False sharing** occurs when two processes repeatedly write unrelated variables that happen to share the same OS page, triggering page ping-ponging (**thrashing**) under Write-Invalidate.
- c. **Release Consistency** (especially with a twin/diff multiple-writer protocol) defers and batches write propagation until synchronization boundaries (`release`/`acquire`), mitigating false sharing while preserving Sequential Consistency for properly synchronized programs.
- d. Under IVY Write-Invalidate, if `P1` is **already the owner** of page `X` and holds it in `R` mode (while `P2` and `P3` also hold `R` copies), `P1` may immediately upgrade to `W` mode locally with **zero network messages** because `P1` already owns the page.

---

**29.** Which of the following statements about **Wireless Sensor Networks** (energy asymmetry, **Directed Diffusion**, and **TAG** in-network aggregation) is **FALSE**?

- a. Under TAG tree aggregation, `SUM` and `AVG` are **duplicate-insensitive** (safe over multi-path redundant routing without double-counting), whereas `MIN` and `MAX` are duplicate-sensitive.
- b. Radio transmission consumes far more battery energy than active CPU computation (roughly ~1000× per bit vs. per instruction), motivating local in-network aggregation and aggressive radio duty-cycling.
- c. In **Directed Diffusion**, the sink floods a data-centric *interest*, nodes install backward *gradients*, sources emit low-rate exploratory data, and the sink positively *reinforces* the best path with a higher data rate.
- d. Under TAG tree aggregation, `AVG` is an **algebraic** aggregate compressed into a constant-size `(sum, count)` partial state record, whereas `MEDIAN` is a **holistic** aggregate that cannot be compressed to constant size for an exact result.

---

### Week 13: Security, Cryptography & Datacenter Outages (Q30–Q32)

**30.** Alice wants to send a message $M$ to Bob over an insecure network with **confidentiality**, **authentication/integrity**, and **non-repudiation** using asymmetric cryptography and a cryptographic hash `H`. Which construction achieves all three properties, and why does a symmetric **MAC** (`HMAC(K_AB, M)`) fall short?

- a. Send $K_{A,\text{priv}}\big(M,\; K_{B,\text{pub}}(H(M))\big)$; a symmetric MAC lacks confidentiality because cryptographic hashes are publicly invertible.
- b. Send $K_{A,\text{pub}}\big(M,\; K_{B,\text{priv}}(H(M))\big)$; a symmetric MAC lacks integrity because shared keys cannot detect tampering.
- c. Send $K_{B,\text{pub}}\big(M,\; K_{A,\text{priv}}(H(M))\big)$; a symmetric MAC lacks **non-repudiation** because Bob also holds the shared secret $K_{AB}$ and could forge a valid MAC himself.
- d. Send $K_{B,\text{pub}}\big(M,\; K_{A,\text{pub}}(H(M))\big)$; a symmetric MAC lacks non-repudiation because $K_{AB}$ is transmitted in plaintext.

---

**31.** Which of the following statements about **nonce-based authentication**, **reflection/replay attacks**, **Kerberos**, and **digital certificates** is **TRUE**?

- a. In the compressed 3-message shared-key handshake (`1. A→B: A, R_A`; `2. B→A: R_B, K_AB(R_A)`; `3. A→B: K_AB(R_B)`), an active attacker Eve without $K_{AB}$ can impersonate Alice via a two-session **reflection attack** that tricks Bob into encrypting his own challenge $R_B$; separately, **Kerberos** mitigates replay of old Needham–Schroeder tickets by embedding **timestamps and lifetimes**.
- b. Compressing the 5-message shared-key nonce handshake into the 3-message form above is provably secure against active attackers as long as $R_A$ and $R_B$ are fresh random numbers.
- c. In Needham–Schroeder, omitting $B$'s identity from the AS reply `{N_A, B, K_AB, Ticket}_{K_{A,AS}}` is safe because $A$ already named $B$ in Message 1.
- d. A CA signature `K_{CA,priv}(H(Name, CardNumber))` automatically prevents an attacker from altering an unhashed plaintext `CardType` field carried alongside it in the certificate.

---

**32.** Consider the datacenter outage case studies covered in CS 425 (**AWS EBS Apr 2011**, **Facebook Sept 2010**, and **The Planet May 2008**). Which statement is **FALSE**?

- a. In the **AWS EBS (Apr 2011)** outage, a human routing mistake shifted traffic onto the low-capacity secondary replication network, triggering an aggressive **re-mirroring storm** and unthrottled retries that starved the regional control plane; multi-AZ customer deployments largely survived.
- b. In the **Facebook (Sept 2010)** outage, pushing an invalid config value to the persistent DB triggered an automated cache-repair stampede; even after the value was fixed, clients treated DB errors as invalid values, deleted cache keys, and retried immediately with **no backoff**, forcing engineers to shut down the site to recover.
- c. In **The Planet (May 2008)** outage, a transformer short circuit and UPS battery-fume explosion damaged **zero customer servers**, yet 9,000 servers went offline for days because the fire department evacuated the building and forbade running backup generators.
- d. Across datacenter disasters, publishing frequent customer status updates and candid post-mortems is the primary technical mechanism that **directly cuts active outage duration**, whereas pre-testing failover plans rarely reduces downtime.

---

## Section B — Pre-Midterm Cumulative (Q33–Q45)

### Clouds & MapReduce (Q33–Q34)

**33.** You are running a Hadoop **MapReduce** job on YARN to compute the **arithmetic mean** temperature per city across 10 TB of logs, and you want to use a **Combiner** to shrink Shuffle traffic. Which statement is **TRUE**?

- a. Using the `Reduce` function that directly computes `mean(values)` as the Combiner is always exact because MapReduce guarantees the Combiner executes once on equal-sized partitions.
- b. The Mapper should emit `(city, (temp, 1))`, the Combiner should sum tuples into `(city, (partial_sum, partial_count))` (associative and commutative, matching Map's output type), and the Reducer should sum all pairs and divide `total_sum / total_count` before writing its output to **HDFS**.
- c. The Combiner runs on Reduce machines after Shuffle reads intermediate data from **HDFS**, and the **NodeManager (NM)** makes cluster-wide container scheduling decisions.
- d. A Combiner can directly compute the exact **median** per city as long as the Mapper emits `(city, temp)` and the Combiner outputs `(city, local_median)`.

---

**34.** Halfway through the **Reduce** phase of a MapReduce job, worker node `W7` permanently crashes. Earlier, `W7` had **completed** 4 Map tasks (`M1`–`M4`) and **completed** 1 Reduce task (`R2`), and was currently running Reduce task `R5`. Simultaneously, worker `W9` is running abnormally slowly (a straggler) on Reduce task `R8`. How does Hadoop/YARN respond?

- a. `M1`–`M4` **must be re-run** on healthy nodes (their outputs lived on `W7`'s local disk), `R2` does **not** need to be re-run (its output is already replicated in HDFS), `R5` is restarted, and the ApplicationMaster launches a **speculative (backup) copy** of `R8`, taking whichever finishes first.
- b. Neither `M1`–`M4` nor `R2` needs to be re-run because both completed tasks persisted outputs to HDFS; `R5` restarts and `R8` is killed immediately without a backup.
- c. `R2` must be re-run (Reduce writes to local disk) while `M1`–`M4` do not need to be re-run (Map writes to HDFS); `R8` runs alone until `W9` finishes.
- d. The entire job must restart from Map task 1 because MapReduce cannot recover from crashes after the Map-to-Reduce barrier.

---

### Gossip Convergence & SWIM Failure Detection (Q35–Q37)

**35.** In an $N$-node system using epidemic gossip (constant fanout $b = 1$ per round), suppose a message has already reached **half** the nodes ($p_0 = 1/2$ uninfected), and the protocol now uses **Pull Gossip** ($k = 1$ random peer queried per round). Which statement accurately describes the remaining convergence and overall Pull Gossip latency?

- a. Starting from 1 infected node, pure Pull Gossip reaches all $N$ nodes in **$O(\log \log N)$ total rounds** because $p_{i+1} = p_i^2$ applies from round 1.
- b. Once half the nodes are infected, **Push** gossip finishes the remaining half faster than Pull because an infected node's probability of hitting an uninfected peer rises toward 1.
- c. The uninfected fraction decays as $p_{i+1} = p_i^2$, finishing the second half in **$O(\log \log N)$** rounds (faster than Push on the tail), while end-to-end Pull Gossip from 1 infected node still takes **$O(\log N)$** total rounds.
- d. Uniformly random gossip across subnets automatically imposes $O(1)$ load on core routers without needing topology-aware target biasing.

---

**36.** In an asynchronous distributed system running **Gossip-Style Heartbeating** (with failure timeout $T_{\text{fail}}$ and cleanup timeout $T_{\text{cleanup}}$), which of the following statements is **FALSE**?

- a. No failure detector in an asynchronous network can simultaneously guarantee **100% Completeness** and **100% Accuracy**; practical systems guarantee 100% Completeness and minimize false positives.
- b. Setting $T_{\text{cleanup}} = 0$ can cause **ghost re-insertion**, where a stale in-flight gossip entry causes a failed process to be re-added as alive.
- c. Holding $T_{\text{fail}}$ **fixed** and **decreasing** $T_{\text{gossip}}$ (more frequent gossip) increases bandwidth while **decreasing** the false positive rate.
- d. Gossip-style heartbeating achieves **$O(1)$ per-process network load** independent of cluster size $N$, matching SWIM's load scaling.

---

**37.** Which of the following statements about **SWIM** (Scalable Weakly-Consistent Infection-Style Membership) is **TRUE**?

- a. By decoupling failure detection from dissemination (piggybacking membership updates onto `Ping`/`Ack`/`Ping-Req`), SWIM achieves **$O(1)$ per-node message load**, **$O(1)$ expected time to first detection** ($\frac{e}{e - 1} \approx 1.58$ periods), and **$O(\log N)$ dissemination time**.
- b. Removing indirect `Ping-Req` ($K = 0$) lowers the false positive rate because fewer helper nodes can mistakenly suspect the target.
- c. In SWIM's suspicion mechanism, any healthy neighbor may increment a suspected process $p_j$'s incarnation number to refute suspicion, and at the same incarnation number `Alive` overrides `Suspect`.
- d. Selecting ping targets uniformly at random (without round-robin permutation of the membership list) still guarantees a deterministic worst-case first detection time of $2N - 1$ protocol periods.

---

### P2P Systems, Gnutella & Chord DHT (Q38–Q39)

**38.** A **Chord** ring has $2^5 = 32$ points ($m = 5$, IDs `0..31`) and live peers **`{2, 7, 14, 21, 27, 30}`**. A lookup for key **`k = 1`** starts at peer **`7`**. Using the exact Chord routing algorithm (successor check first, then farthest clockwise finger strictly preceding `k`), what is the routing path to the peer responsible for key `1`?

- a. `7 → 27 → 2`
- b. `7 → 27 → 30 → 2`
- c. `7 → 14 → 21 → 27 → 30 → 2`
- d. `7 → 30 → 2`

---

**39.** Which of the following statements about **Gnutella**, **Chord**, and **Kelips** is **FALSE**?

- a. In **Chord**, removing all finger tables while keeping accurate successor pointers still preserves lookup correctness, but degrades worst-case lookup latency from $O(\log N)$ to $O(N)$ hops; periodic stabilization achieves strong stability in $O(N^2)$ rounds.
- b. In **Gnutella**, `Query` packets are flooded up to a TTL bound (using Descriptor IDs to suppress duplicates), while `QueryHit` replies are **reverse-routed** along the path the `Query` took.
- c. In **Kelips**, $k = \sqrt{N}$ affinity groups yield **$O(1)$** (1-hop) lookup latency with **$O(\sqrt{N})$** per-node memory, while file payloads stay on the uploading peer.
- d. In **Chord**, storing a successor list of $r = 2 \log N$ consecutive successors ensures that even if 50% of peers crash simultaneously, lookups still finish in **$O(1)$ hops** without using finger tables.

---

### Cassandra, HBase, CAP & Consistency Models (Q40–Q42)

**40.** A **Cassandra** ring in one datacenter has 7 nodes in clockwise order:

- **Ring:** `N1 → N2 → N3 → N4 → N5 → N6 → N7 → (N1)`
- **Racks:** **Rack A** = `{N1, N3, N4}`, **Rack B** = `{N2, N5}`, **Rack C** = `{N6, N7}`

Using `NetworkTopologyStrategy` with replication factor `RF = 3`, the partitioner places the first replica of key `K` at **`N3`**. Which three nodes store `K`, and how does each replica handle a write?

- a. `{N3, N4, N5}`; each replica writes directly into its on-disk Commit Log and in-memory Memtable.
- b. `{N3, N5, N6}`; each replica appends sequentially to its on-disk **Commit Log** and updates its in-memory **Memtable** (flushed later to immutable **SSTables**).
- c. `{N3, N2, N6}`; each replica appends to its Commit Log and Memtable.
- d. `{N3, N5, N6}`; each replica updates its on-disk SSTables in place and clears deleted keys' bits in its Bloom filter.

---

**41.** A **Cassandra** keyspace has replication factor **$N = 8$**. You require **strong consistency** (every read quorum overlaps every write quorum, AND every two write quorums overlap) assuming no failures. Which statement about valid `(W, R)` quorums and per-SSTable **Bloom filters** is **TRUE**?

- a. `(W = 4, R = 5)` guarantees strong consistency, and a Bloom filter can produce false negatives but never false positives.
- b. `(W = 5, R = 3)` guarantees strong consistency, and a Bloom filter has 0% false negatives while permitting false positives.
- c. `(W = 5, R = 4)` guarantees strong consistency (both $W + R > 8$ and $W > 4$ hold), and a Bloom filter has **0% false negatives** (any `0` bit safely skips reading that SSTable) while permitting false positives.
- d. `(W = 4, R = 5)` guarantees strong consistency, and deleting a key from an SSTable flips its Bloom-filter hash bits back to `0`.

---

**42.** Which of the following statements about **HBase**, **Cassandra**, the **CAP Theorem**, and the **Consistency Spectrum** is **FALSE**?

- a. Under a network partition, **Apache HBase** (built on HDFS + ZooKeeper with a single RegionServer per HRegion writing to an HLog WAL) favors **Consistency over Availability (CP)**, whereas **Cassandra** defaults to **Availability over Consistency (AP)**.
- b. **Causal Consistency** guarantees all processes see causally related writes ($W_1 \to W_2$) in the same order, while allowing different processes to observe concurrent writes ($W_1 \parallel W_2$) in different orders.
- c. Ordered from strongest to weakest: **Linearizability $>$ Sequential Consistency $>$ Causal Consistency $>$ Eventual Consistency**.
- d. Under **Eventual Consistency**, once a client receives an acknowledgment for a write $W$, every subsequent read by **any** client is guaranteed to return $W$ or a later write, even while a network partition persists.

---

### Time Synchronization & Logical Ordering (Q43–Q45)

**43.** Two machines synchronize clocks via **NTP**:

1. **Parent** sends Message 1 at Parent's clock time $t_{s1} = 1000\text{ ms}$.
2. **Child** receives Message 1 at Child's clock time $t_{r1} = 1055\text{ ms}$.
3. **Child** sends Message 2 at Child's clock time $t_{s2} = 1065\text{ ms}$.
4. **Parent** receives Message 2 at Parent's clock time $t_{r2} = 1050\text{ ms}$.

By how much should **Child** adjust its clock (by slewing), and what is the **maximum possible synchronization error** (bound on $|o_{\text{real}} - o|$)?

- a. Child adds **$35\text{ ms}$** (adjustment $+35\text{ ms}$); max error **$\pm 20\text{ ms}$**
- b. Child subtracts **$35\text{ ms}$** (adjustment $-35\text{ ms}$); max error **$\pm 20\text{ ms}$**
- c. Child subtracts **$35\text{ ms}$** (adjustment $-35\text{ ms}$); max error **$\pm 40\text{ ms}$**
- d. Child subtracts **$20\text{ ms}$** (adjustment $-20\text{ ms}$); max error **$\pm 25\text{ ms}$**

---

**Use the following execution for Questions 44 and 45.**

Three processes $P_1, P_2, P_3$ start with Lamport clocks at `0` and Vector clocks at `(0, 0, 0)`. Events occur in the following local order on each process:

- **P1:** `a` (local), `b = Send(m1 → P2)`, `c` (local), `d = Recv(m3)`
- **P2:** `e` (local), `f = Recv(m1)`, `g = Send(m2 → P3)`, `h` (local)
- **P3:** `i` (local), `j = Recv(m2)`, `k = Send(m3 → P1)`

**44.** What are the **Lamport timestamp** $L(d)$ and **Vector timestamp** $V(d)$ of event `d = Recv(m3)` at $P_1$?

- a. $L(d) = 7$ and $V(d) = (3, 3, 3)$
- b. $L(d) = 6$ and $V(d) = (4, 3, 3)$
- c. $L(d) = 7$ and $V(d) = (4, 4, 3)$
- d. $L(d) = 7$ and $V(d) = (4, 3, 3)$

**45.** In the same execution, how many events are **concurrent** with event `h` at $P_2$, and what is the exact causal relationship between `h` and `d`?

- a. **3** events (`c, i, j`); and `h → d` because $L(h) < L(d)$.
- b. **4** events (`c, i, j, k`); and `h → d` because `P2` sent `m2` to `P3` who sent `m3` to `P1`.
- c. **5** events (`c, d, i, j, k`); and `h` and `d` are concurrent ($V(h)$ and $V(d)$ are incomparable).
- d. **6** events (`b, c, d, i, j, k`); and `h` and `d` are concurrent ($V(h)$ and $V(d)$ are incomparable).

---
---

# SPOILER BARRIER — DO NOT SCROLL PAST THIS LINE UNTIL FINISHED

---
---

## Answer Key & Worked Explanations

### Quick Grading Grid

| Q | Ans | Q | Ans | Q | Ans | Q | Ans | Q | Ans |
|---|---|---|---|---|---|---|---|---|---|
| **1** | **b** | **10** | **d** | **19** | **d** | **28** | **d** | **37** | **a** |
| **2** | **d** | **11** | **b** | **20** | **b** | **29** | **a** | **38** | **b** |
| **3** | **a** | **12** | **c** | **21** | **d** | **30** | **c** | **39** | **d** |
| **4** | **c** | **13** | **b** | **22** | **b** | **31** | **a** | **40** | **b** |
| **5** | **a** | **14** | **a** | **23** | **a** | **32** | **d** | **41** | **c** |
| **6** | **c** | **15** | **c** | **24** | **c** | **33** | **b** | **42** | **d** |
| **7** | **b** | **16** | **d** | **25** | **b** | **34** | **a** | **43** | **b** |
| **8** | **c** | **17** | **c** | **26** | **b** | **35** | **c** | **44** | **d** |
| **9** | **a** | **18** | **a** | **27** | **c** | **36** | **d** | **45** | **c** |

---

### Detailed Per-Question Explanations

#### Section A — Post-Midterm Core (Q1–Q32)

**1. Answer: `b`**
- **Proof/Trace:**
  - **$S_1 = \$100$:** $P_1$ initiates at Step 2 (before `m1` arrives) and starts recording $C_{21}, C_{31}$.
  - **$S_3 = \$90$:** $P_3$ sends `m2` ($\$100 \to \$90$) at Step 3, then receives $M_{13}$ at Step 4.
  - **$S_2 = \$85$:** $P_2$ debits $\$25$ (`m1`) at Step 1 ($\to \$75$), receives `m2` ($+\$10 \to \$85$) at Step 5 **before** receiving $M_{12}$, so `m2` is **not** in $C_{32}$.
  - **$C_{21} = \langle \$25 \rangle$:** At Step 6, `m1` arrives at $P_1$ on $C_{21}$ **after** $S_1$ was recorded and **before** $M_{21}$.
  - **Sanity check:** $\$100 + \$85 + \$90 + \$25 = \$300$.
- **Why main distractor fails:** `(d)` double-counts `m2` in both $S_2$ and $C_{32}$ (summing to $\$310$); `(c)` wrongly puts `m2` after $M_{12}$.
- **Review:** [02-content-snapshots-multicast-paxos.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/02-content-snapshots-multicast-paxos.md) (§1.2, §1.5).

**2. Answer: `d`**
- **Proof/Analysis:** Statement `(d)` is **FALSE** on two counts:
  1. $S_{\text{snap}}$ is guaranteed to lie on an *equivalent* causal permutation ($S_{\text{init}} \leadsto S_{\text{snap}} \leadsto S_{\text{final}}$), not necessarily at any real wall-clock instant.
  2. *"At least one message in transit"* is **non-stable** (messages get delivered), so holding in $S_{\text{snap}}$ does **not** imply it still holds in $S_{\text{final}}$.
- **Why main distractor fails:** `(a)` is true (non-FIFO lets a post-cut send arrive pre-cut $\implies$ inconsistent cut); `(b)` is true (exact *Lazy-Forwarding CL* result: safe if it terminates, not live if no more app messages are sent); `(c)` is true by the definition of a stable property.
- **Review:** [02-content-snapshots-multicast-paxos.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/02-content-snapshots-multicast-paxos.md) (§1.3–1.4, Twist 1).

**3. Answer: `a`**
- **Proof/Trace:** Vectors attached to messages: $m_1$ from $P_1$ carries `[1, 0, 0]`; $P_2$ delivers $m_1$ (`V_2 = [1, 0, 0]`) and sends $m_2$ with `[1, 1, 0]`; $P_1$ sends $m_3$ with `[2, 0, 0]`. At $P_3$ (`V_3 = [0, 0, 0]`):
  - On $m_2$ (`[1, 1, 0]` from $P_2$): $V_m[2] = 1 = V_3[2] + 1$ passes, **but** $V_m[1] = 1 \not\le V_3[1] = 0$ fails $\implies$ **buffer $m_2$** (do **not** update `V_3`).
  - On $m_3$ (`[2, 0, 0]` from $P_1$): $V_m[1] = 2 \neq V_3[1] + 1 = 1$ fails $\implies$ **buffer $m_3$**.
  - Under **FIFO Multicast alone**, $m_2$ has per-sender seq $S = 1 = P_3[2] + 1$, so FIFO delivers $m_2$ immediately while buffering $m_3$ ($S = 2$).
- **Why main distractor fails:** `(d)` forgets that FIFO only tracks per-sender order and ignores cross-sender causality ($m_1 \to m_2$).
- **Review:** [02-content-snapshots-multicast-paxos.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/02-content-snapshots-multicast-paxos.md) (§2.3, §2.5, Twist 2).

**4. Answer: `c`**
- **Proof/Trace:**
  1. **Agreed priorities (lexicographic max):** $a(m_1) = \max((1,1), (2,2)) = (2, 2)$ and $a(m_2) = \max((1,2), (2,1)) = (2, 1)$.
  2. **When $a(m_2) = (2, 1)$ arrives first:** $P_1$'s sorted queue is `[(m1, (1,1), undeliverable), (m2, (2,1), deliverable)]`. ISIS delivers **only from the head** when the head is `deliverable`, so $P_1$ must wait.
  3. **Once `(m1, (2,2), deliverable)` arrives:** Re-sorting places `m2` `(2,1)` ahead of `m1` `(2,2)`, so both processes deliver **$m_2$, then $m_1$**.
- **Why main distractor fails:** `(a)` violates ISIS's head-of-queue rule (in general, `m1` could still receive an agreed priority lower than `m2`); `(b)` breaks Total Order because $P_2$ delivers $m_2$ first.
- **Review:** [02-content-snapshots-multicast-paxos.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/02-content-snapshots-multicast-paxos.md) (§2.3D, §2.5B, Twist 3).

**5. Answer: `a`**
- **Proof/Analysis:** The `Flush(V1)` message acts as a FIFO barrier guaranteeing every unstable $V_1$ message re-multicast by $P_2$ arrives at $P_1$ before $P_1$ leaves $V_1$. Installing $V_2$ before receiving $P_2$'s `Flush(V1)` lets $P_2$'s re-sent unstable message $m$ arrive at $P_1$ during $V_2$ while $P_2$ delivered $m$ in $V_1$ — violating same-view delivery.
- **Why main distractor fails:** `(b)` confuses FIFO delivery on a channel with cross-process synchronization (FIFO only orders $P_2$'s own re-multicasts ahead of $P_2$'s `Flush(V1)`, which helps only if $P_1$ actually waits for `Flush(V1)`!).
- **Review:** [02-content-snapshots-multicast-paxos.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/02-content-snapshots-multicast-paxos.md) (§2.4).

**6. Answer: `c`**
- **Proof/Analysis:** FLP (1985) proves no deterministic asynchronous consensus protocol tolerates even 1 crash failure with both Safety and Liveness. Since Consensus $\equiv$ Atomic Broadcast (Reliable Total-Order Multicast), Atomic Broadcast is equally impossible in that model.
- **Why main distractor fails:** `(a)` fails because 1 crash per round hides a value across $f$ rounds (breaking Agreement); `(b)` fails (HW3 Q1) because unbounded async delays break Agreement with **0 crashes**; `(d)` is backwards — Paxos always keeps Safety and sacrifices guaranteed Liveness.
- **Review:** [02-content-snapshots-multicast-paxos.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/02-content-snapshots-multicast-paxos.md) (§3.1–3.3).

**7. Answer: `b`**
- **Proof/Trace:**
  1. `Y` was already accepted by a majority $\{A_3, A_4, A_5\}$ at ballot `2`, so `Y` is committed.
  2. Phase 1 quorum $Q_1 = \{A_1, A_2, A_3\}$ intersects $Q_2$ at $A_3$, returning `(1, X)`, `(1, X)`, and `(2, Y)`.
  3. Paxos Phase 2a mandates adopting the value with the **highest** `n_prev` (`2 > 1` $\implies$ `Y`). Adopting the most frequent value (`X`, count 2) lets $P_3$ commit `X` on $\{A_1, A_2, A_3\}$ at ballot `3`, deciding two different values.
- **Why main distractor fails:** `(a)` is the exact "most-frequent value" safety trap (Twist 4b).
- **Review:** [02-content-snapshots-multicast-paxos.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/02-content-snapshots-multicast-paxos.md) (§3.4–3.5, Twist 4).

**8. Answer: `c`**
- **Calculation:** Ring ($N = 8$): `14 → 5 → 9 → 3 → 11 → 7 → 12 → 6 → 14` (max ID = `14`):
  - Clockwise distance from initiator `9` to `14`: `9→3(1)→11(2)→7(3)→12(4)→6(5)→14(6)`, so $d = 6$ hops.
  - Full-ring `Election(14)` pass: $N = 8$ hops; full-ring `Elected(14)` pass: $N = 8$ hops.
  - Total $= d + 2N = 6 + 16 = \mathbf{22}$.
- **Why main distractor fails:** `(b)` (`18`) walks counter-clockwise ($d = 2$); `(a)` (`16`) is best case ($2N$); `(d)` (`23`) is worst case ($3N - 1$, if `5` initiated).
- **Review:** [03-content-election-raft-mutex.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/03-content-election-raft-mutex.md) (§1.2).

**9. Answer: `a`**
- **Calculation:** $N = 7$, $k = 2$ failed (`6, 7`), alive = `{1, 2, 3, 4, 5}`:
  - `Election` msgs (each alive $i$ sends to all $7 - i$ higher IDs): $6 + 5 + 4 + 3 + 2 = 20$.
  - `OK` msgs (only alive higher IDs reply): $4 + 3 + 2 + 1 = 10$ (formula $\frac{5 \times 4}{2} = 10$).
  - `Coordinator` msgs (`5` sends to lower IDs `1..4`): $4$.
  - Total $= 20 + 10 + 4 = \mathbf{34}$.
- **Why main distractor fails:** `(b)` (`24`) omits `Election` messages sent to dead processes `6` and `7`; `(c)` (`30`) forgets the 4 `Coordinator` messages; `(d)` (`36`) sends `Coordinator` to `6` and `7` too.
- **Review:** [03-content-election-raft-mutex.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/03-content-election-raft-mutex.md) (§1.3).

**10. Answer: `d`**
- **Proof/Analysis:** Statement `(d)` is **FALSE** on two counts: in ZooKeeper's client recipe, watching the leader directly triggers the **herd effect** (every candidate wakes up at once), and the **lowest** sequence number — not the highest — wins (don't confuse the client recipe with internal Zab Fast Leader Election, where highest `(epoch, zxid, sid)` wins).
- **Why main distractor fails:** `(b)` is true ($\lfloor 6/2 \rfloor + 1 = 4$, since two disjoint sets of 3 exist); `(a)` and `(c)` are exact protocol properties.
- **Review:** [03-content-election-raft-mutex.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/03-content-election-raft-mutex.md) (§1.3–1.4, Gotcha #4).

**11. Answer: `b`**
- **Proof/Trace (Raft's Figure 8 hazard):**
  - If `S1` commits `[2: T2]` and crashes before committing a Term 4 entry, `S5` (holding `[2: T3]`) has a strictly higher `lastLogTerm` (`3 > 2 > 1`) than `S2, S3, S4`, so `S5` can win Term 5 votes from `{S2, S3, S4, S5}` and overwrite `[2: T2]` with `[2: T3]`.
  - Raft prevents this by only committing **current-term** entries via majority counting, which then indirectly commits all prior entries via Log Matching.
- **Why main distractor fails:** `(a)` misunderstands Log Matching (which only constrains entries having the *same* index **and** *same* term); `(c)` is false (majority suffices once a current-term entry is replicated).
- **Review:** [03-content-election-raft-mutex.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/03-content-election-raft-mutex.md) (§2.4, Twist 2).

**12. Answer: `c`**
- **Proof/Analysis:** Statement `(c)` is **FALSE**. Raft's up-to-date check compares `lastLogTerm` **first**, and only uses `lastLogIndex` as a tie-breaker when terms are equal: `(4 > 3)` means the candidate's log IS more up-to-date despite being shorter, so the voter grants its vote (assuming `term >= currentTerm` and `votedFor` is free).
- **Why main distractor fails:** `(a)`, `(b)`, and `(d)` are exact textbook/paper Raft rules.
- **Review:** [03-content-election-raft-mutex.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/03-content-election-raft-mutex.md) (§2.2–2.3).

**13. Answer: `b`**
- **Proof/Analysis:** In Ricart–Agrawala, each CS entry sends $N - 1$ `Request`s and receives $N - 1$ `Reply`s (immediate or deferred) $= 2(N - 1) = 10$ unicast messages for $N = 6$; concurrency delays replies but adds zero extra messages. On `exit()`, sending the deferred `Reply` directly to the next winner gives a synchronization delay of **1 message time**.
- **Why main distractor fails:** `(a)` fails because Central Server breaks ME3 when a causally later request arrives over a faster network path; `(c)` is false (exact Practice Q1: using current clock $L_i$ breaks **Safety**!); `(d)` is false (Token Ring spins continuously when idle and has client delay $0$ to $N$).
- **Review:** [03-content-election-raft-mutex.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/03-content-election-raft-mutex.md) (Master Table 2, §3.2–3.3, Twist 4).

**14. Answer: `a`**
- **Proof/Analysis:**
  - **Safety (ME1):** Pairwise overlap ($V_i \cap V_j \neq \emptyset$) guarantees ME1 since every voter grants at most 1 vote at a time.
  - **Liveness (ME2):** If $P_1, P_2, P_3$ call `enter()` concurrently and each votes for itself first, circular wait $P_1 \to P_2 \to P_3 \to P_1$ **deadlocks**.
  - **Scaling & sync delay:** With optimal $K \approx \sqrt{N}$, bandwidth is $2\sqrt{N}$ enter (`Request` + `Reply`) + $\sqrt{N}$ exit (`Release`) $= 3\sqrt{N}$ total, and sync delay is **2** (`Release` to shared voter + `Reply` to next waiter).
- **Why main distractor fails:** `(b)` misses Basic Maekawa's deadlock; `(c)` confuses pairwise intersection with global intersection; `(d)` uses the wrong exit count ($2\sqrt{N}$) and wrong sync delay (1).
- **Review:** [03-content-election-raft-mutex.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/03-content-election-raft-mutex.md) (§3.4, Twist 5, Gotcha #2).

**15. Answer: `c`**
- **Proof/Trace:**
  - **Contradiction:** In any sequential order respecting `C2`'s program order (`R1(x)=2 < W(x=3) < R2(x)=2`), a single `C1: W(x=2)` must appear *before* `R1(x)=2` (to explain returning `2` instead of initial `0`), which puts it before `W(x=3)` and forces `R2(x)` to return `3` — contradiction. Thus **both Linearizability and Sequential Consistency** are violated.
  - **Mitigation & limit:** Server-side deduplication (**at-most-once**) prevents duplicate execution while the server stays up, though true **exactly-once** is impossible across arbitrary crashes + network loss.
- **Why main distractor fails:** `(a)` and `(b)` fall for the HW4 P5 trap of assuming `W(x=2)` stays safe under concurrent writers just because it is idempotent in isolation. *(corrected 2026-12-11: tightened distractor `(d)` from "whenever only reply packets are lost" — where `maybe` without request loss or duplication could execute once — to lost requests / pre-execution crashes; source T2, `04-content-concurrency-replication-2pc.md` §1.1)*
- **Review:** [04-content-concurrency-replication-2pc.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/04-content-concurrency-replication-2pc.md) (§1.1).

**16. Answer: `d`**
- **Proof/Trace:**
  - **Schedule I:** On `x`, `T1:R(x)` before `T2:W(x)` $\implies T_1 \to T_2$. On `y`, `T2:R(y)` before `T1:W(y)` $\implies T_2 \to T_1$. (`R–R` pairs never conflict.) Cycle $T_1 \leftrightarrow T_2 \implies$ **NOT serially equivalent**.
  - **Schedule II:** On `x`, `T2:R(x)` vs `T1:R(x)` is `R–R` (no conflict), and `T1:R(x)` precedes `T2:W(x)` $\implies T_1 \to T_2$. On `y`, `T1:W(y)` precedes `T2:R(y)` $\implies T_1 \to T_2$. Only edge is $T_1 \to T_2$ (acyclic!) $\implies$ **serially equivalent to `(T1; T2)`**.
- **Why main distractor fails:** `(c)` mistakenly treats `T2:R(x)` before `T1:R(x)` as a conflict edge $T_2 \to T_1$.
- **Review:** [04-content-concurrency-replication-2pc.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/04-content-concurrency-replication-2pc.md) (§1.3–1.4).

**17. Answer: `c`**
- **Proof/Analysis:** Two transactions can both hold shared `RL(x)` on a single object `x`; when both try to promote `RL(x) -> WL(x)`, each blocks waiting for the other to release `RL(x)` (forbidden by 2PL) $\implies$ instant lock-conversion deadlock.
- **Why main distractor fails:** `(a)` is false (Strict 2PL still deadlocks); `(b)` is false (Plain 2PL exposes dirty reads on shrinking-phase releases); `(d)` is false (Basic TO never blocks — it aborts $T_i$ immediately and restarts with a new, larger timestamp).
- **Review:** [04-content-concurrency-replication-2pc.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/04-content-concurrency-replication-2pc.md) (§2.3–2.4, §3.2).

**18. Answer: `a`**
- **Proof/Trace:** Under Kung–Robinson serial validation (Condition 2), validating $T_j$ against every overlapping earlier committed $T_i$ checks $WS(T_i) \cap RS(T_j) = \emptyset$:
  - **$T_2$ at `t=6`** (overlaps $T_1$, which committed at `t=4 > 2`): $WS(T_1) \cap RS(T_2) = \{B\} \cap \{A, C\} = \emptyset \implies$ **$T_2$ PASSES and commits at `t=6`**.
  - **$T_3$ at `t=7`** (overlaps $T_1$ and $T_2$): against $T_1$, $WS(T_1) \cap RS(T_3) = \{B\} \cap \{B, C\} = \{B\} \neq \emptyset \implies$ **$T_3$ FAILS and aborts** (no cascading aborts because writes stayed in private workspaces).
- **Why main distractor fails:** `(b)` reverses the check to $RS(T_1) \cap WS(T_2) = \{A\}$ — unnecessary because $T_1$ finished reading `A` before $T_2$ published its private write to `A` at `t=6`.
- **Review:** [04-content-concurrency-replication-2pc.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/04-content-concurrency-replication-2pc.md) (§3.1).

**19. Answer: `d`**
- **Proof/Analysis:** Statement `(d)` is **FALSE**. One major advantage of Passive Replication (when the primary executes requests and ships resulting state diffs to backups) is that **only the primary** executes the logic, so non-deterministic operations (`rand()`, local wall clock) do **not** cause backups to diverge. Strict determinism on every replica is required by **Active** Replication.
- **Why main distractor fails:** `(a)`, `(b)`, and `(c)` are core properties of Active and Passive Replication.
- **Review:** [04-content-concurrency-replication-2pc.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/04-content-concurrency-replication-2pc.md) (Table 3, §4.2).

**20. Answer: `b`**
- **Proof/Analysis:** Statement `(b)` is **FALSE**. By Herlihy & Wing's (1990) classic two-FIFO-queue counter-example, **Sequential Consistency is NOT local (composable)**: two individually SC FIFO queues $p$ and $q$ can combine to form a cycle across program orders and FIFO orders, making the global history non-SC. Only Linearizability is composable.
- **Why main distractor fails:** `(c)` is true (e.g., if $T_1$ updates $y$ on both replicas and $x$ on only replica A, then $T_2$ runs after $T_1$ on replica B reading $y=1, x=0$, violating 1SR).
- **Review:** [04-content-concurrency-replication-2pc.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/04-content-concurrency-replication-2pc.md) (§4.3).

**21. Answer: `d`**
- **Calculation:** Total votes $N = 2 + 2 + 1 + 1 + 0 = \mathbf{6}$ (not 5!). Gifford's two inequalities require $R + W > 6$ AND $2W > 6$ ($W \ge 4$):
  - `(a)` `R=4, W=3`: $2W = 6 \not> 6$ (fails write–write overlap: `{R1, R3}` vs `{R2, R4}`).
  - `(b)` `R=2, W=4`: $R + W = 6 \not> 6$ (fails read–write overlap).
  - `(c)` `R=1, W=5`: $R + W = 6 \not> 6$ (fails read–write overlap).
  - `(d)` **`R=3, W=4`**: $3 + 4 = 7 > 6$ AND $2(4) = 8 > 6$ $\implies$ **VALID!**
- **Why main distractor fails:** `(a)` traps students who mistake 5 replicas for $N = 5$ total votes (ignoring weights and weak representative `R5`).
- **Review:** [04-content-concurrency-replication-2pc.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/04-content-concurrency-replication-2pc.md) (§4.4).

**22. Answer: `b`**
- **Proof/Analysis:** Once `P1` replies `Vote-Yes`, it enters the `Uncertain (Prepared)` state and surrenders unilateral abort rights, because `C` may have already logged `<Commit>` and informed another participant before crashing. Thus `P1` **must block** (holding its locks) until `C` recovers or a peer that already received `C`'s decision tells `P1`.
- **Why main distractor fails:** `(a)` breaks Atomicity if `C` committed; `(c)` is Practice Q3 (majority quorum breaks 2PC atomicity across heterogeneous shards); `(d)` violates WAL durability (must fsync `<Prepared>` *before* sending `Vote-Yes`).
- **Review:** [04-content-concurrency-replication-2pc.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/04-content-concurrency-replication-2pc.md) (§5.2–5.4).

**23. Answer: `a`**
- **Proof/Trace:** Stateful word counting requires **Fields grouping** (so all occurrences of the same word land on the same Counter Bolt task). XOR trace with out-of-order acks:
  1. Spout: `ack_val = 0x5A`.
  2. `ack(C_1)`: `0x5A XOR 0x3C = 0x66` ($\neq 0$).
  3. Splitter `(0x5A XOR 0x3C XOR 0x65)`: `0x66 XOR 0x5A XOR 0x3C XOR 0x65 = 0x65` ($\neq 0$).
  4. `ack(C_2)`: `0x65 XOR 0x65 = 0` $\implies$ completes!
  Default Storm provides **at-least-once** delivery (replays on timeout can create duplicates).
- **Why main distractor fails:** `(b)` breaks stateful counting with Shuffle and forgets XOR commutativity; `(c)` confuses Storm with Storm Trident (exactly-once); `(d)` fails because unanchored emits are never XORed into `ack_val`.
- **Review:** [05-content-streams-graphs-networks-scheduling.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/05-content-streams-graphs-networks-scheduling.md) (§1).

**24. Answer: `c`**
- **Proof/Analysis:** Statement `(c)` is **FALSE**. Pregel Combiners are local worker-side optimizations with no guarantee on grouping or execution order, so they are safe **only** for **commutative and associative** operations (`sum`, `min`, `max`). `median` (like `mean`) is not associative.
- **Why main distractor fails:** `(a)`, `(b)`, and `(d)` are exact Pregel/BSP and PowerGraph rules.
- **Review:** [05-content-streams-graphs-networks-scheduling.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/05-content-streams-graphs-networks-scheduling.md) (§2, Twist 2).

**25. Answer: `b`**
- **Proof/Analysis:** Taking $\log$ of $P(k) = c \cdot k^{-\alpha}$ gives $\log P(k) = -\alpha \log k + \log c$ (straight line of slope $-\alpha$ on a log–log plot). Because most nodes have very low degree while a few hubs hold connectivity together, power-law networks survive random failures well but shatter under targeted hub attacks.
- **Why main distractor fails:** `(a)` conflates Small-World with Power-Law (Watts–Strogatz is peaked/light-tailed, no super-hubs); `(c)` flips $C(\beta)$ and $L(\beta)$ (small $\beta$ collapses $L$ while keeping $C$ high); `(d)` is wrong because Erdős–Rényi has low $C$ and low $L$.
- **Review:** [05-content-streams-graphs-networks-scheduling.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/05-content-streams-graphs-networks-scheduling.md) (§3).

**26. Answer: `b`**
- **Calculation:** Cluster capacity $= \langle 18\text{ CPUs}, 36\text{ GB} \rangle$:
  - **Job A** $\langle 2, 8 \rangle$: per-task shares $\langle \frac{2}{18} = \frac{1}{9},\; \frac{8}{36} = \frac{2}{9} \rangle \implies$ **RAM-dominant**, $s_A = \frac{2}{9} x$.
  - **Job B** $\langle 3, 2 \rangle$: per-task shares $\langle \frac{3}{18} = \frac{1}{6},\; \frac{2}{36} = \frac{1}{18} \rangle \implies$ **CPU-dominant**, $s_B = \frac{1}{6} y$.
  - Equalize dominant shares: $\frac{2}{9} x = \frac{1}{6} y \implies y = \frac{4}{3} x$.
  - CPU constraint: $2x + 3y \le 18 \implies 2x + 4x = 6x \le 18 \implies x \le 3$.
  - RAM constraint: $8x + 2y \le 36 \implies \frac{32}{3}x \le 36 \implies x \le 3.375$.
  - Tight bound is CPU: **$x = 3$ tasks for Job A** (`6 CPUs, 24 GB`, $s_A = 24/36 = 2/3$) and **$y = 4$ tasks for Job B** (`12 CPUs, 8 GB`, $s_B = 12/18 = 2/3$). Total used: `18/18 CPUs, 32/36 GB`.
- **Why main distractor fails:** `(a)` equalizes task counts (leaves 3 CPUs idle and unequal shares); `(c)` equalizes nothing ($s_A = 8/9 \neq s_B = 1/3$); `(d)` is not Pareto-efficient (2 CPUs left unused).
- **Review:** [05-content-streams-graphs-networks-scheduling.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/05-content-streams-graphs-networks-scheduling.md) (§4B).

**27. Answer: `c`**
- **Calculation:** NFS freshness rule: valid iff $(T - T_c < t)$ OR $(T_{m,\text{client}} = T_{m,\text{server}})$, checked in that order:
  - At $T = 35\text{ s}$: $T - T_c = 35 - 10 = 25 < 30 \implies$ **fresh**, served locally with 0 RPCs $\implies$ **`"v1"`** (`Tc` stays `10`).
  - At $T = 42\text{ s}$: $T - T_c = 42 - 10 = 32 \ge 30 \implies$ sends `getattr`, sees `Tm_client (5) != Tm_server (22)` $\implies$ fetches fresh block **`"v2"`**.
  - In **AFS**, `Vice` tracks stateful **callback promises** and breaks the first client's callback when the second client calls `close()`, so the first client sees `"v2"` on its next `open()` without `getattr` polling.
- **Why main distractor fails:** `(b)` forgets that NFS short-circuits on $T - T_c < t$ without checking `Tm_server`; `(d)` confuses AFS (stateful) with NFS (stateless).
- **Review:** [06-content-dfs-dsm-sensor-networks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/06-content-dfs-dsm-sensor-networks.md) (§1.2–1.4).

**28. Answer: `d`**
- **Proof/Analysis:** Statement `(d)` is **FALSE**. Under IVY Write-Invalidate, holding **ownership in `R` mode** does **not** mean `P1` is the sole holder! Because `P2` and `P3` still hold `R` copies, `P1` MUST first multicast invalidations to all members of `copySet` and collect ACKs before upgrading `R → W` to preserve SWMR.
- **Why main distractor fails:** `(a)`, `(b)`, and `(c)` accurately state the SWMR invariant, false sharing, and Release Consistency.
- **Review:** [06-content-dfs-dsm-sensor-networks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/06-content-dfs-dsm-sensor-networks.md) (§2.2 Case 4, §2.3).

**29. Answer: `a`**
- **Proof/Analysis:** Statement `(a)` is **FALSE** — it has duplicate sensitivity completely backwards! `MIN` and `MAX` are **duplicate-insensitive** (safe over redundant multi-path routing), whereas `SUM`, `COUNT`, and `AVG` are **duplicate-sensitive** (receiving a sensor's value along two tree paths double-counts it and corrupts the aggregate).
- **Why main distractor fails:** `(b)`, `(c)`, and `(d)` are exact core properties of WSN energy asymmetry, Directed Diffusion, and TAG's algebraic vs. holistic taxonomy.
- **Review:** [06-content-dfs-dsm-sensor-networks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/06-content-dfs-dsm-sensor-networks.md) (§3.1, §3.3–3.4, Twist 4).

**30. Answer: `c`**
- **Proof/Analysis:**
  - **Sign-then-encrypt:** The inner signature uses **Alice's private key** over the fast hash digest, $K_{A,\text{priv}}(H(M))$ (giving authentication, integrity, and non-repudiation), and outer encryption uses **Bob's public key**, $K_{B,\text{pub}}(\dots)$ (ensuring only Bob's private key can decrypt for confidentiality).
  - **Why symmetric MAC falls short:** A symmetric MAC uses shared $K_{AB}$, so Bob could compute `HMAC(K_AB, M')` himself — giving integrity + auth, **not non-repudiation**.
- **Why main distractor fails:** `(a)` puts $K_{A,\text{priv}}$ on the outside, giving zero confidentiality because anyone has $K_{A,\text{pub}}$; `(b)` uses $K_{B,\text{priv}}$ which Alice does not even possess.
- **Review:** [07-content-security-datacenter-outages.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/07-content-security-datacenter-outages.md) (§2.1–2.2, Traps 1 & 3).

**31. Answer: `a`**
- **Proof/Analysis:**
  - **Reflection attack on the 3-message handshake:**
    1. Eve opens Session 1 (`A, R_A`) and receives Bob's challenge `R_B`.
    2. Eve opens Session 2 (`A, R_B`), tricking Bob into returning `K_AB(R_B)` as his Session-2 reply.
    3. Eve replays `K_AB(R_B)` in Session 1 to impersonate Alice.
  - **Kerberos:** Prevents replaying old compromised Needham–Schroeder tickets by embedding **timestamps and lifetimes**.
- **Why main distractor fails:** `(c)` fails because omitting $B$ allows an intruder to substitute another principal $X$; `(d)` is Week 13 Quiz Q7 (a signature only protects fields actually included in `H(...)`).
- **Review:** [07-content-security-datacenter-outages.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/07-content-security-datacenter-outages.md) (§2.2–2.3, Traps 2 & 4).

**32. Answer: `d`**
- **Proof/Analysis:** Statement `(d)` is **FALSE** (exact Week 13 Quiz Q10 distinction). Frequent status updates and candid post-mortems preserve **customer trust**, but do **not** directly shorten active downtime. What directly cuts downtime are technical/operational preparations: pre-tested failover plans (American Eagle lesson), exponential backoff/circuit-breakers, upgrade fallbacks, and cross-DC Business Continuity Plans.
- **Why main distractor fails:** `(a)`, `(b)`, and `(c)` accurately summarize the AWS EBS 2011, Facebook 2010, and The Planet 2008 cascades.
- **Review:** [07-content-security-datacenter-outages.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/07-content-security-datacenter-outages.md) (§3.2–3.6, Trap 5).

---

#### Section B — Pre-Midterm Cumulative (Q33–Q45)

**33. Answer: `b`**
- **Proof/Analysis:** A MapReduce Combiner may execute 0, 1, or multiple times on arbitrary subsets, so its reduction must be **associative and commutative** and match the Map output type. Emitting `(city, (temp, 1))` lets the Combiner safely sum `(partial_sum, partial_count)` pairs locally on the Map node before Shuffle; the Reducer divides once at the end and writes to **HDFS**.
- **Why main distractor fails:** `(a)` and `(d)` fail because neither `mean` nor `median` is associative; `(c)` gets every YARN/I/O detail wrong (Map writes to local disk, Combiner runs on Map side, **RM** schedules containers).
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§1).

**34. Answer: `a`**
- **Proof/Analysis:**
  - **Completed Maps `M1`–`M4`:** Re-run on healthy nodes, because Map outputs lived on `W7`'s **local disk** and unfinished reducers still need their partitions.
  - **Completed Reduce `R2`:** **Not** re-run, because its output is already persisted and replicated in **HDFS**.
  - **In-progress Reduce `R5`:** Restarted on another worker.
  - **Straggler Reduce `R8`:** The **ApplicationMaster (AM)** launches a **speculative (backup) copy** and accepts whichever finishes first.
- **Why main distractor fails:** `(b)` and `(c)` confuse which phase writes to local disk vs. HDFS.
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§1).

**35. Answer: `c`**
- **Proof/Analysis:**
  - **Second half ($p_0 = 1/2 \to 0$):** Under Pull Gossip ($k = 1$), an uninfected node stays uninfected iff it is currently uninfected AND polls an uninfected peer $\implies p_{i+1} = p_i^2$. This quadratic convergence finishes the second half in **$O(\log \log N)$** rounds (beating Push on the tail).
  - **Overall latency:** The **first half** ($1 \to N/2$) still requires **$O(\log N)$** rounds, so end-to-end Pull latency is $O(\log N) + O(\log \log N) = O(\log N)$.
- **Why main distractor fails:** `(a)` is the classic HW1 Q6 trap (forgetting the $O(\log N)$ first half); `(b)` flips Push vs. Pull hit rates after 50% infected.
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§2).

**36. Answer: `d`**
- **Proof/Analysis:** Statement `(d)` is **FALSE**. Gossip-style heartbeating transmits an $O(N)$-sized membership table every $T_{\text{gossip}} \approx T / \log N$, giving per-process load **$O\!\left(\frac{N \log N}{T}\right)$** — which scales superlinearly with $N$, unlike SWIM's $O(1)$ per-node load.
- **Why main distractor fails:** `(a)`, `(b)`, and `(c)` are exact asynchronous failure-detection and gossip-heartbeating results (holding $T_{\text{fail}}$ fixed while decreasing $T_{\text{gossip}}$ gives more heartbeat chances before timeout, reducing false positives).
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§2).

**37. Answer: `a`**
- **Proof/Analysis:** SWIM's key insight — decoupling constant-rate probing (`Ping`/`Ack`/`Ping-Req`) from infection-style piggybacked dissemination — achieves **$O(1)$** per-node message load, **$\frac{e}{e-1} \approx 1.58$** expected periods to first detection, and **$O(\log N)$** dissemination time.
- **Why main distractor fails:** `(b)` is backwards (removing `Ping-Req` spikes false positives under direct-link loss); `(c)` violates two suspicion rules (only $p_j$ may increment its own incarnation number, and at equal `inc`, `Suspect` overrides `Alive`); `(d)` fails because pure random probing has unbounded worst-case detection time (round-robin permutation gives $2N - 1$).
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§2, Twist 3).

**38. Answer: `b`**
- **Calculation:** Ring $2^5 = 32$, peers `{2, 7, 14, 21, 27, 30}`, target `k = 1`, start at `7`:
  1. **At `7`:** Successor check `1 ∈ (7, 14]`? No. Fingers of `7` (`8, 9, 11, 15, 23`): `[14, 14, 14, 21, 27]`. Farthest clockwise finger strictly in `(7, 1)` is **`27`** $\implies$ forward to **`27`**.
  2. **At `27`:** Successor check `1 ∈ (27, 30]`? No. Fingers of `27` (`28, 29, 31, 3, 11`): `[30, 30, 2, 7, 14]`. Finger `2` **overshoots** `1` on `(27, 1)`! The farthest finger strictly preceding `1` is **`30`** $\implies$ forward to **`30`**.
  3. **At `30`:** Successor check `1 ∈ (30, 2]` (`{31, 0, 1, 2}`)? **YES!** Forward to **`2`**.
  - Exact path: **`7 → 27 → 30 → 2`**.
- **Why main distractor fails:** `(a)` (`7 → 27 → 2`) falls for the overshoot trap by jumping directly to finger `2` from `27`; `(c)` ignores finger tables; `(d)` miscomputes `succ(7 + 16 = 23)` as `30` instead of `27`.
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§3, Micro-Trace 1).

**39. Answer: `d`**
- **Proof/Analysis:** Statement `(d)` is **FALSE**. Chord's successor list of length $r = 2 \log N$ guarantees that even under 50% simultaneous crashes, the probability all $r$ successors fail is $(1/2)^{2\log N} = 1/N^2$ so lookups remain **correct** w.h.p. — it does **not** make lookups $O(1)$ hops (they remain $O(\log N)$ with fingers or $O(N)$ without).
- **Why main distractor fails:** `(a)`, `(b)`, and `(c)` are exact properties of Chord, Gnutella, and Kelips.
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§3, Twist 4).

**40. Answer: `b`**
- **Proof/Trace:**
  - **Replica placement:** Start at 1st replica **`N3`** (Rack A) and walk **clockwise** picking nodes in distinct racks: skip `N4` (Rack A), pick **`N5`** (Rack B), pick **`N6`** (Rack C) $\implies$ **`{N3, N5, N6}`**.
  - **Write path:** Each replica appends sequentially to its on-disk **Commit Log** and updates its in-memory **Memtable** (flushed later to immutable **SSTables**).
- **Why main distractor fails:** `(a)` ignores racks (`SimpleStrategy`); `(c)` walks counter-clockwise; `(d)` wrongly claims SSTables are mutated in place and Bloom-filter bits are cleared on delete (which causes false negatives).
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§4, Twist 2).

**41. Answer: `c`**
- **Calculation:**
  - **Strong-consistency quorums ($N = 8$):** Requires **both** $W + R > 8$ AND $W > N/2 = 4$ (so $W \ge 5$). `(W = 5, R = 4)` satisfies $5 + 4 = 9 > 8$ and $5 > 4$.
  - **Bloom filters:** Per-SSTable Bloom filters guarantee **0% false negatives** (any `0` bit proves the key is absent, skipping disk I/O) while allowing false positives.
- **Why main distractor fails:** `(a)` and `(d)` fail $W > N/2$ (two writes of size 4 can hit disjoint halves `{1..4}` and `{5..8}`); `(b)` fails $W + R > 8$ (`5 + 3 = 8`).
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§4, Twist 1).

**42. Answer: `d`**
- **Proof/Analysis:** Statement `(d)` is **FALSE**. Eventual consistency only guarantees that all replicas converge *once writes stop* and partitions heal — it permits stale reads by the same or other clients immediately after a write is acknowledged (especially during a partition).
- **Why main distractor fails:** `(a)`, `(b)`, and `(c)` accurately state CAP classifications (HBase = CP, Cassandra = AP), Causal Consistency, and the Consistency Spectrum.
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§4).

**43. Answer: `b`**
- **Calculation:** Using CS 425's parent-initiated NTP equations ($o_{\text{real}} = C_{\text{child}} - C_{\text{parent}}$):
  $$o = \frac{(t_{r1} - t_{s1}) + (t_{s2} - t_{r2})}{2} = \frac{(1055 - 1000) + (1065 - 1050)}{2} = \frac{55 + 15}{2} = +35\text{ ms}$$
  Child's clock is **35 ms ahead** of Parent, so Child must **subtract 35 ms** (slew slower).
  Network round-trip delay:
  $$\text{RTT} = L_1 + L_2 = (t_{r2} - t_{s1}) - (t_{s2} - t_{r1}) = (1050 - 1000) - (1065 - 1055) = 50 - 10 = 40\text{ ms}$$
  Maximum error bound:
  $$|o_{\text{real}} - o| = \frac{|L_2 - L_1|}{2} \le \frac{\text{RTT}}{2} = \frac{40}{2} = \mathbf{\pm 20\text{ ms}}$$
- **Why main distractor fails:** `(a)` flips the adjustment sign; `(c)` forgets to divide RTT by 2; `(d)` forgets to subtract Child's 10 ms processing time (`50 / 2 = 25`). *(corrected 2026-12-11: removed double-negative wording "subtracts $-35\text{ ms}$" in options `b`–`d`; source T2, `01-content-pre-midterm-review.md` §5)*
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§5, Micro-Trace 2).

**44. Answer: `d`**
- **Proof/Trace:**
  - **P1:** `a`: $L=1, V=(1,0,0)$; `b = Send(m1)`: $L=2, V=(2,0,0)$; `c`: $L=3, V=(3,0,0)$.
  - **P2:** `e`: $L=1, V=(0,1,0)$; `f = Recv(m1)`: $L=\max(1,2)+1=3,\; V=\max((0,1,0),(2,0,0))+(0,1,0)=(2,2,0)$; `g = Send(m2)`: $L=4, V=(2,3,0)$; `h`: $L=5, V=(2,4,0)$.
  - **P3:** `i`: $L=1, V=(0,0,1)$; `j = Recv(m2)`: $L=\max(1,4)+1=5,\; V=\max((0,0,1),(2,3,0))+(0,0,1)=(2,3,2)$; `k = Send(m3)`: $L=6, V=(2,3,3)$.
  - **P1:** `d = Recv(m3)`: $L(d) = \max(3, 6) + 1 = \mathbf{7}$; $V(d) = \max((3,0,0), (2,3,3)) + (1,0,0) = (3,3,3) + (1,0,0) = \mathbf{(4, 3, 3)}$.
- **Why main distractor fails:** `(a)` (`(3, 3, 3)`) is the classic trap of forgetting to increment `P1`'s own slot *after* taking the element-wise max; `(c)` mistakenly includes event `h` (which occurred *after* `g = Send(m2)`).
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§5, Micro-Trace 3).

**45. Answer: `c`**
- **Proof/Trace:** Compare $V(h) = (2, 4, 0)$ against all 10 other events:
  - **Causal predecessors ($V < V(h)$):** `a (1,0,0)`, `b (2,0,0)`, `e (0,1,0)`, `f (2,2,0)`, `g (2,3,0)` — 5 events.
  - **Causal successors ($V(h) < V$):** None (no message leaves $P_2$ after `h`).
  - **Concurrent ($V(h) \parallel V$):**
    - `c (3,0,0)`: $3 > 2, 0 < 4$ ✓
    - `d (4,3,3)`: $4 > 2, 3 < 4$ ✓ *(notice $L(h) = 5 < L(d) = 7$, yet `h || d` — classic Lamport converse trap!)*
    - `i (0,0,1)`: $0 < 2, 1 > 0$ ✓
    - `j (2,3,2)`: $3 < 4, 2 > 0$ ✓
    - `k (2,3,3)`: $3 < 4, 3 > 0$ ✓
  - Total concurrent events $= \mathbf{5}$ (`c, d, i, j, k`), and `h` and `d` are **concurrent**.
- **Why main distractor fails:** `(a)` and `(b)` fall for the Lamport converse trap ($L(h) < L(d) \not\implies h \to d$) or assume `h` happened before `Send(m2)`; `(d)` forgets that `b → f → g → h`. *(corrected 2026-12-11: removed leaked Q44 values `L(d) = 7` and `V(d) = (4, 3, 3)` from Q45 options above the spoiler barrier; source T1, `practice-mcqs.md` Q44–Q45)*
- **Review:** [01-content-pre-midterm-review.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/FinalPractice/docs/research/01-content-pre-midterm-review.md) (§5, Micro-Trace 3).
