---
topic: "Concurrency Control, Replication Control, and Distributed Atomic Commit (2PC)"
weeks: [10]
exam_weight_tier: primary-high-roi (post-midterm)
researched: 2026-12-11
confidence: high
sources:
  - "Week10/Gen/cs425-w10-concurrency-replication-control.md"
  - "Week10/Gen/QuizNotes.md"
  - "Week10/Lesson 1 Concurrency Control/Lec1RPCs.md"
  - "Week10/Lesson 1 Concurrency Control/Lec2Transactions.md"
  - "Week10/Lesson 1 Concurrency Control/Lec3SerialEquivalence.md"
  - "Week10/Lesson 1 Concurrency Control/Lec4&Lec5PessimisticAndOptimisticConcurrency.md"
  - "Week10/Lesson 2 Replication Control/Lec1Replication.md"
  - "Week10/Lesson 2 Replication Control/Lec2Two-PhaseCommit.md"
  - "Week12/Homework4/Instructions.md & Research_and_Example_Answers.md (P2–P6)"
  - "Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md (Q2, Q3)"
  - "Coulouris, Dollimore, Kindberg & Blair, Distributed Systems: Concepts and Design, 5th ed. (§4.3, §16.1–16.6, §17.1–17.5, §18.1–18.5)"
  - "Bernstein, Hadzilacos & Goodman, Concurrency Control and Recovery in Database Systems (1987) (Ch. 3, 4, 7, 8)"
  - "Kung & Robinson, 'On Optimistic Methods for Concurrency Control,' ACM TODS 6(2), 1981"
  - "Herlihy & Wing, 'Linearizability: A Correctness Condition for Concurrent Objects,' ACM TOPLAS 12(3), 1990"
  - "Gifford, 'Weighted Voting for Replicated Data,' SOSP 1979"
  - "Eswaran et al., 'The Notions of Consistency and Predicate Locks in a Database System,' CACM 19(11), 1976"
---

# Week 10 Deep Study Guide: Concurrency Control, Replication Control & 2PC

> **Why this unit is Top-ROI for the CS 425 Final:** Post-midterm material carries heavy exam weight, and Week 10 is the primary source of **proof / counter-example** and **schedule-trace** questions. Two of the four official practice questions (`ProvidedPracticeQuestions.md` Q2: "limited-greedy" 2PL; Q3: quorum-modified 2PC vs. Raft/Paxos) and five of the ten HW4 problems (`Week12/Homework4` P2–P6) come directly from Week 10. Use CS 425's exact term **"serial equivalence"** (not just "serializability") on exam write-ups.

---

## Exam ROI & Master Comparison Tables

### 1. RPC Call Semantics

| Semantic | Retransmit on Timeout? | Duplicate Filtering at Server? | Execution Count (under failures) | Safe Workload | Canonical System |
| :--- | :---: | :---: | :--- | :--- | :--- |
| **Maybe** | No | No | $0$ or $1$ (or $>1$ if network duplicates) | Best-effort / idempotent notifications where loss is tolerable | CORBA (default), UDP-style calls |
| **At-least-once** | Yes | No (re-executes every copy) | $\ge 1$ (if server stays up/recovers) | **Idempotent** ops *without* conflicting concurrent writers (see HW4 P5!) | Sun RPC (ONC RPC) |
| **At-most-once** | Yes | Yes (replays cached reply) | $0$ or $1$ | **Non-idempotent** ops (`x = x + 1`), concurrent writes | Java RMI |
| *Exactly-once* | *Impossible in general* | — | *Cannot be guaranteed under arbitrary crashes + network loss* | — | *(Requires distributed transactions / end-to-end idempotency)* |

*Sources: `Lec1RPCs.md`, `cs425-w10-concurrency-replication-control.md`, Coulouris §4.3 & §5.3.*

---

### 2. Concurrency Control Protocols

| Protocol | Guarantees Serial Equivalence? | Prevents Dirty Reads / Cascading Aborts? | Deadlock-Free? | Abort Cause | Best Workload |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **Plain 2PL** | Yes | **No** (shrinking-phase release exposes uncommitted writes) | **No** (including lock-conversion deadlocks) | Deadlock victim / timeout | Theoretical baseline (rarely shipped raw) |
| **Strict 2PL** | Yes | **Yes** (holds write locks—or all locks in Rigorous 2PL—until commit/abort) | **No** | Deadlock victim / timeout | General-purpose OLTP; high-contention workloads |
| **OCC (Kung–Robinson)** | Yes | **Yes** (writes go to private working copies; published only after validation)* | **Yes** (no locks held during execution) | Validation conflict at commit | Low-contention, read-heavy workloads (high TPS) |
| **Timestamp Ordering (TO)** | Yes (fixed by start TS order) | **No** in basic TO unless reads wait for uncommitted writers (strict TO) | **Yes** (never waits; aborts immediately on conflict) | Out-of-order R/W timestamp violation | Low-conflict workloads where locking overhead hurts; distributed non-blocking |

*\*Note: The lecture's "first-cut" OCC (writing in-place and validating at commit) DOES suffer cascading aborts (`Lec4&Lec5PessimisticAndOptimisticConcurrency.md`); Kung–Robinson's private-workspace OCC eliminates them (`cs425-w10-concurrency-replication-control.md`, Kung & Robinson 1981).*

---

### 3. Replication Architectures & Consistency Models

#### Passive vs. Active Replication

| Dimension | Passive (Primary–Backup) | Active (Replicated State Machine) |
| :--- | :--- | :--- |
| **Request routing** | Front end sends updates to **one primary**; primary executes and forwards state/updates to backups | Front end multicasts every operation to **all replicas** symmetrically |
| **Ordering mechanism** | Primary's local execution order | **Total-order multicast** (e.g., sequencer / ISIS / Paxos / Raft) |
| **Determinism required** | Only at the primary (if state diffs are shipped); backups just apply state | **Every replica must be strictly deterministic** (no wall-clock reads, RNG, unordered iteration) |
| **Failure handling** | Detect primary crash $\to$ **leader election** for new primary | **Virtual synchrony** delivers membership view changes in the same total order as messages |
| **Crash masking latency** | Pause during failover / election | Seamless (surviving replicas already have identical state) |

#### Consistency Models: Linearizability vs. Sequential Consistency vs. 1SR

| Model | Scope | Order Requirement | Respects Real-Time Order? | Local / Composable? |
| :--- | :--- | :--- | :---: | :---: |
| **Linearizability** (Herlihy & Wing 1990) | Single-object operations (reads/writes/methods) | Single global total order; each op takes effect atomically at a point between its invocation and response | **Yes** (if $op_1$ finishes before $op_2$ starts, $op_1 < op_2$) | **Yes** (if every object is linearizable, the whole system is) |
| **Sequential Consistency** (Lamport 1979) | Single-object / multi-object register or method ops | *Some* global total order consistent with **each process's program order** | **No** (ops from different processes can be reordered even if non-overlapping in wall time) | **No** (Herlihy & Wing two-FIFO-queue counter-example!) |
| **One-Copy Serializability (1SR)** (BHG Ch. 8) | **Multi-operation transactions** over replicated objects | Committed replicated execution is equivalent to a **serial execution on a single logical copy** | **No** (unless Strict Serializability / External Consistency is added) | N/A (defined globally across transactions) |

*Sources: `cs425-w10-concurrency-replication-control.md`, `Lec1Replication.md`, Coulouris §18.2–18.5, Herlihy & Wing (1990), Bernstein–Hadzilacos–Goodman Ch. 8.*

---

## Section 1: RPCs, Transactions & Serial Equivalence

### 1.1 RPC Mechanics, Marshalling & Impossibility of Exactly-Once

- **LPC vs. RPC boundary:** A call within the **same process (address space)** is an LPC; a call crossing a **process boundary**—even on the **same physical host**—is an RPC/RMI (`QuizNotes.md` Q1; `Lec1RPCs.md`). Raw pointers fail across address spaces, so callees are addressed by global reference (IP + port + procedure ID).
- **Marshalling & Endianness:** Stubs serialize arguments into a platform-independent **Common Data Representation (CDR)** so caller and callee endianness mismatches don't corrupt multi-byte integers (`Lec1RPCs.md`; Coulouris §4.3).
  - *Quick trap (`QuizNotes.md` Q2):* A little-endian x86 machine stores `0x78563412` from lowest to highest address as `12-34-56-78` (MSB = `78` at highest address). Marshalled into **big-endian** wire format, **`78` goes in the lowest-addressed byte**.
- **Why Exactly-Once RPC is impossible in general:** When a caller times out without a reply, **four distinct events are indistinguishable** to the caller (`Lec1RPCs.md`):
  1. Request message was lost in the network (0 executions).
  2. Server crashed *before* executing (0 executions).
  3. Server crashed *after* executing, before replying (1 execution).
  4. Reply message was lost in the network (1 execution).
  - Because the caller cannot tell cases (1–2) apart from (3–4), retransmitting risks executing $\ge 2$ times (**at-least-once**), not retransmitting risks 0 executions (**maybe**), and server-side deduplication caches still cannot recover if the server crashes and loses its reply cache (**at-most-once**).
- **Idempotency subtle trap (HW4 Problem 5):**
  - *Definition:* An operation $f$ is *idempotent* if $f(f(s)) = f(s)$ (`x = 1`, `x = y` are idempotent; `x = x + 1` is not).
  - *Concurrent-writer warning:* `W(x = 2)` is idempotent *only in isolation*. Under concurrent writers, an **at-least-once** retransmission of `C1: W(x = 2)` can execute *after* `C2: W(x = 3)`, making one logical write appear to take effect twice (`C2` reads `2`, writes `3`, then reads `2` again) — breaking **both linearizability and sequential consistency** (`Week12/Homework4` P5).

### 1.2 ACID & Classic Concurrency Anomalies

A **transaction** is an indivisible sequence of client RPCs on server objects that either **commits** (all effects durable) or **aborts** (no effects visible).

- **A — Atomicity:** All-or-nothing under crashes and aborts.
- **C — Consistency:** Transforms server data from one invariant-preserving state to another.
- **I — Isolation:** Concurrent transactions neither observe intermediate states nor interfere with each other.
- **D — Durability:** Once committed, updates survive crashes (written to stable storage / WAL).

Two classic isolation failures (`Lec2Transactions.md`; Coulouris §16.1–16.2):
1. **Lost Update:** Initial `seats = 10`. $T_1$ reads `10`, $T_2$ reads `10`; $T_1$ writes `9`, $T_2$ writes `9`. Final `seats = 9` instead of `8` — one decrement was lost.
2. **Inconsistent Retrieval (Dirty/Non-Atomic Read):** Initial `A = 10, B = 15` (sum = `25`). $T_1$ transfers 5 from `A` to `B`: writes `A = 5`, then $T_2$ reads `A = 5` and `B = 15` (sum = **`20`**!), then $T_1$ writes `B = 20`. Final DB state is valid (`A = 5, B = 20`), yet $T_2$ observed an impossible intermediate state (`20`).

### 1.3 Serial Equivalence: Exact Definition & Graph Test

> **Definition (CS 425 / Coulouris §16.2):** An interleaving of transactions $T_1, \dots, T_n$ is **serially equivalent** if there exists some serial (one-at-a-time) ordering of $T_1, \dots, T_n$ that produces **both** (1) the same final value for every object **and** (2) the same return value for every read operation.

**Conflicting Operations Table** (must be on the **same object** $x$, from **different transactions** $T_i \neq T_j$):

| Operation Pair on Same Object $x$ | Conflicts? | Directed Edge if $T_i$'s op precedes $T_j$'s op |
| :--- | :---: | :--- |
| `Read(x)` — `Read(x)` | **No** | *(None — order doesn't matter)* |
| `Read(x)` — `Write(x)` | **Yes** (RW) | $T_i \to T_j$ |
| `Write(x)` — `Read(x)` | **Yes** (WR) | $T_i \to T_j$ |
| `Write(x)` — `Write(x)` | **Yes** (WW) | $T_i \to T_j$ |

Operations on **different objects** never conflict.

**Exact Test (Theorem — Conflict Serializability / Serial Equivalence; BHG Theorem 4.1; Coulouris §16.2):**
- **For 2 transactions ($T_1, T_2$):** Serially equivalent **iff** *all* conflicting operation pairs between $T_1$ and $T_2$ occur in the same relative order (all $(T_1, T_2)$ or all $(T_2, T_1)$).
- **For $n \ge 2$ transactions:** Construct the **Conflict / Serialization Graph (SG)** with vertices $\{T_1, \dots, T_n\}$ and a directed edge $T_i \to T_j$ whenever an operation of $T_i$ precedes a conflicting operation of $T_j$.
  - The interleaving is **serially equivalent iff the SG is acyclic (a DAG)**.
  - Any topological sort of the acyclic SG gives an equivalent serial schedule.
  - **Exam trap:** Checking pairwise consistency alone is NOT sufficient for $n \ge 3$! You can have $T_1 \to T_2$, $T_2 \to T_3$, and $T_3 \to T_1$ — every pair is consistent, yet the 3-cycle breaks serial equivalence!

### 1.4 Worked Schedule Checks

#### Example A: 3-Transaction Schedule (Exposes a 3-Cycle!)
Suppose three transactions execute on objects `x, y, z`:
- $T_1$: `R(x)`, `W(y)`
- $T_2$: `R(y)`, `W(z)`
- $T_3$: `R(z)`, `W(x)`

**Interleaving:** `T1:R(x)` $\to$ `T2:R(y)` $\to$ `T3:R(z)` $\to$ `T1:W(y)` $\to$ `T2:W(z)` $\to$ `T3:W(x)`

**Step-by-step conflict scan:**
1. **Object `x`:** `T1:R(x)` precedes `T3:W(x)` (RW conflict) $\implies$ edge **$T_1 \to T_3$**.
2. **Object `y`:** `T2:R(y)` precedes `T1:W(y)` (RW conflict) $\implies$ edge **$T_2 \to T_1$**.
3. **Object `z`:** `T3:R(z)` precedes `T2:W(z)` (RW conflict) $\implies$ edge **$T_3 \to T_2$**.

**Serialization Graph:** $T_1 \to T_3 \to T_2 \to T_1$ (**cycle of length 3**).
- **Verdict:** **NOT serially equivalent** (even though every individual pair of transactions has only a single conflict edge between them!).

#### Example B: Valid 2-Transaction Schedule (`QuizNotes.md` Q15)
- $T_1$: `W(a, foo); R(b); R(a)`
- $T_2$: `R(b); W(b, bar); W(a, baz)`
- **Interleaving:** `T2:R(b)` $\to$ `T1:W(a)` $\to$ `T1:R(b)` $\to$ `T1:R(a)` $\to$ `T2:W(b)` $\to$ `T2:W(a)`
- **Conflict scan:**
  - Object `a`: `T1:W(a)` before `T2:W(a)` ($T_1 \to T_2$); `T1:R(a)` before `T2:W(a)` ($T_1 \to T_2$).
  - Object `b`: `T2:R(b)` vs `T1:R(b)` = **R–R (NO conflict!)**; `T1:R(b)` before `T2:W(b)` ($T_1 \to T_2$).
- **Verdict:** Only edge is $T_1 \to T_2$ (acyclic) $\implies$ **Serially equivalent to $(T_1; T_2)$**. *(Notice that $T_2$ started first, yet the equivalent serial order is $T_1$ before $T_2$!)*

---

## Section 2: Pessimistic Concurrency Control (2PL, Strict 2PL, Deadlocks)

### 2.1 Read–Write Locks & Lock Promotion

Instead of coarse exclusive-only locks, **Read–Write (Shared/Exclusive) locks** exploit the fact that `R–R` pairs never conflict:

| Lock Currently Held by Another Tx $U \neq T$ | Can $T$ Acquire `Read (S)`? | Can $T$ Acquire `Write (X)`? | Can $T$ Promote its `Read` $\to$ `Write`? |
| :--- | :---: | :---: | :---: |
| None | Yes | Yes | Yes |
| `Read (S)` held by $U$ | **Yes** (shared) | No (blocks) | **No** (blocks until $U$ releases) |
| `Write (X)` held by $U$ | No (blocks) | No (blocks) | N/A ($T$ couldn't hold `R`) |

- **Scope rule (`QuizNotes.md` Q7):** Lock compatibility and promotion depend **strictly on the same object $O$**. A write lock held by $U$ on a different object $O_2$ never blocks $T$'s promotion on $O$.

### 2.2 Two-Phase Locking (2PL) & Proof of Serial Equivalence

**Rule (Eswaran et al. 1976; Coulouris §16.4):** Each transaction is divided into two phases:
1. **Growing phase:** May acquire new locks and promote `Read` $\to$ `Write` locks; may **not** release any lock.
2. **Shrinking phase:** Begins upon releasing the **first** lock; may release locks, but may **never acquire or promote** any lock thereafter.

The instant a transaction holds all locks it will ever need (just before its first release) is its **lock point** $LP(T)$.

> **Proof Sketch — 2PL Guarantees Serial Equivalence (by Contradiction):**
> Suppose a 2PL schedule is *not* serially equivalent. Then its serialization graph has a cycle $T_1 \to T_2 \to \dots \to T_k \to T_1$.
> - For any edge $T_i \to T_j$, there is a conflicting operation pair on some object $x$ where $T_i$ executes before $T_j$.
> - Because conflicting operations require incompatible locks on $x$, $T_i$ must **release** its lock on $x$ *before* $T_j$ **acquires** (or promotes to) a conflicting lock on $x$.
> - By 2PL, $T_i$ cannot release any lock before its lock point $LP(T_i)$, and $T_j$ cannot acquire/promote any lock after its lock point $LP(T_j)$.
> - Therefore, $T_i \to T_j \implies LP(T_i) < LP(T_j)$ in real time.
> - Chaining around the cycle yields $LP(T_1) < LP(T_2) < \dots < LP(T_k) < LP(T_1)$ — **contradiction!**
> - Hence the SG is acyclic, and the schedule is serially equivalent to the transactions ordered by their **lock points**. $\blacksquare$

*(Note: Just-in-time lock acquisition with immediate release after an object's last access violates 2PL and breaks serial equivalence — see HW4 P4!)*

### 2.3 Why Plain 2PL Fails in Practice: Cascading Aborts & Strict 2PL

Plain 2PL guarantees serial equivalence for **committed** transactions, but fails under **aborts**:
- **Dirty Read & Cascading Abort under Plain 2PL:**
  1. $T_1$ acquires `WL(x)`, writes `x = 99`, enters shrinking phase, and **releases `WL(x)` before committing**.
  2. $T_2$ acquires `RL(x)`, reads the uncommitted **dirty value** `x = 99`, and computes with it (or even commits!).
  3. $T_1$ **aborts** and rolls `x` back to its old value. Now $T_2$ read a phantom value and **must also abort** (cascading abort — or worse, if $T_2$ already committed, **unrecoverable**!).

**Strict 2PL Fix:**
- **BHG Ch. 3 formal definition (Strict 2PL):** Follow 2PL **and** hold all **write (exclusive) locks** until the transaction commits or aborts.
- **Coulouris §16.4 / CS 425 common usage (formally *Rigorous 2PL* / *Strong Strict 2PL*):** Hold **all locks (both read and write)** until commit or abort.
- **Why Strict 2PL ships everywhere:**
  1. **No dirty reads / no cascading aborts** (strict schedules are recoverable and ACA; abort simply restores before-images).
  2. **Practical scheduling:** A database server rarely knows in advance when a client transaction won't issue another RPC needing a lock—commit/abort is the earliest safe release point (`cs425-w10-concurrency-replication-control.md`, BHG Ch. 3).
  3. **Still CAN deadlock!** Holding locks longer actually *increases* deadlock likelihood.

### 2.4 Deadlocks (Including Lock-Conversion & Distributed Deadlocks)

Deadlock occurs when all four Coffman conditions hold: **mutual exclusion**, **hold-and-wait**, **no preemption**, and **circular wait** (a cycle in the **Wait-For Graph (WFG)**, where $T_i \to T_j$ means $T_i$ waits for a lock held by $T_j$).

- **Lock-Conversion Deadlock (1 object is enough!):**
  1. $T_1$ acquires `RL(x)` and $T_2$ acquires `RL(x)` (both succeed).
  2. $T_1$ tries to **promote** `RL(x)` $\to$ `WL(x)` $\implies$ blocks waiting for $T_2$ to release `RL(x)`.
  3. $T_2$ tries to **promote** `RL(x)` $\to$ `WL(x)` $\implies$ blocks waiting for $T_1$ to release `RL(x)`.
  4. 2PL forbids either from releasing its read lock $\implies$ **instant deadlock on a single object!**
- **Distributed Deadlocks (Coulouris §17.5):** Each server maintains only its *local* WFG. A cycle can span multiple servers even when **every local WFG is acyclic** (e.g., at Server 1, $T_1 \to T_2$; at Server 2, $T_2 \to T_1$).
  - **Detection requires a global view:** Use a **Chandy–Lamport global snapshot** (or distributed edge-chasing / probe algorithms) to construct a consistent global WFG. *(Warning: naive uncoordinated polling of local WFGs can report **phantom deadlocks** from stale edges!)*

**Three Deadlock Handling Strategies:**

| Strategy | Mechanism | Pros / Cons |
| :--- | :--- | :--- |
| **1. Timeouts** | Abort a tx if a lock request waits longer than $\Delta$ | Simple, zero cross-server coordination; hard to tune $\Delta$ (too short $\to$ false aborts of slow txs; too long $\to$ wasted wait time) |
| **2. Detection & Recovery** | Maintain WFG (global snapshot in distributed case), find cycles, abort a **victim** tx | High concurrency, no false aborts; overhead of cycle detection + choosing victim |
| **3. Prevention** | Break one Coffman condition structurally | Zero deadlocks by construction; may lower concurrency or cause extra aborts |

**Key Prevention Mechanisms (High Exam Value — see HW4 P3!):**
1. **Conservative 2PL (Lock All Upfront):** Acquire *all* needed locks atomically at transaction start (breaks hold-and-wait). Requires knowing read/write sets ahead of time.
2. **Global Strict Lock Ordering:** Assign every object a **globally unique, immutable total order** (e.g., object ID, or `creation_UTC || unique_salt` as in HW4 P3c — *even with clock skew!*). Every transaction acquires locks in strictly increasing order (breaks circular wait: a cycle implies $id(O_1) < \dots < id(O_k) < id(O_1)$, contradiction). *Per-transaction access order fails (HW4 P3a)!*
3. **Timestamp-Based Prevention (Rosenkrantz et al.; BHG Ch. 3):** Assign each transaction a unique start timestamp $TS(T)$ (smaller $TS$ = **older**). When $T_{\text{req}}$ requests a conflicting lock held by $T_{\text{hold}}$:
   - **Wait-Die (Non-preemptive):** **Older waits, younger dies.** If $TS(T_{\text{req}}) < TS(T_{\text{hold}})$, $T_{\text{req}}$ waits; else $T_{\text{req}}$ aborts ("dies").
   - **Wound-Wait (Preemptive):** **Older wounds, younger waits.** If $TS(T_{\text{req}}) < TS(T_{\text{hold}})$, $T_{\text{req}}$ aborts ("wounds") $T_{\text{hold}}$; else $T_{\text{req}}$ waits.
   - **Starvation-freedom rule:** Aborted transactions restart with their **ORIGINAL (old) timestamp** so they eventually become the oldest transaction and cannot starve! *(Contrast with Timestamp Ordering CC below, which restarts with a NEW larger timestamp!)*

---

## Section 3: Optimistic CC (OCC) & Timestamp Ordering

### 3.1 Optimistic Concurrency Control (Kung & Robinson 1981; Coulouris §16.5)

OCC assumes conflicts are rare, acquires **no locks** during execution, and checks serial equivalence at commit time.

**Why "First-Cut" OCC Fails:** If transactions write *in place* to shared objects during execution and validate only at commit (`Lec4&Lec5PessimisticAndOptimisticConcurrency.md`), an aborting transaction exposes dirty writes to readers $\implies$ **cascading aborts**.

**Kung–Robinson Three-Phase OCC (Eliminates Cascading Aborts):**
1. **Read (Working) Phase:** Transaction reads committed objects, performs all writes only to **private tentative copies**, and records its Read Set $RS(T)$ and Write Set $WS(T)$.
2. **Validation Phase:** At commit request, assign a serial transaction number $t(T_j)$ (or check against overlapping transactions in timestamp order) and test whether $T_j$'s reads/writes conflict with concurrent transactions.
3. **Write Phase:** If validation succeeds, atomically publish private writes to the database; if it fails, discard private copies and abort/restart (zero cascading aborts because nobody saw $T_j$'s private copies!).

**Exact Kung–Robinson Validation Conditions:**
For every earlier transaction $T_i$ with $t(T_i) < t(T_j)$ (so the required serial order is $T_i \to T_j$), validation passes iff **at least one** of the following holds:

1. **Non-overlapping (strictly serial):** $T_i$ finishes its **write** phase *before* $T_j$ starts its **read** phase.
2. **Serial validation (writes don't overlap):** $T_i$ finishes its **write** phase *before* $T_j$ starts its **write** phase, **AND**
   $$WS(T_i) \cap RS(T_j) = \emptyset$$
   *(Ensures $T_j$ never read stale data that $T_i$ overwrote; $T_i$'s reads never see $T_j$'s writes because $T_j$ hasn't written yet.)*
3. **Parallel validation (write phases may overlap):** $T_i$ finishes its **read** phase *before* $T_j$ finishes its **read** phase, **AND**
   $$WS(T_i) \cap (RS(T_j) \cup WS(T_j)) = \emptyset$$
   *(Also forbids write–write races during concurrent write phases.)*

**Backward vs. Forward Validation (Coulouris §16.5):**

| Style | Validates $T_v$ Against | Exact Check | On Conflict |
| :--- | :--- | :--- | :--- |
| **Backward Validation** | Transactions $T_i$ that **already committed** after $T_v$ started | $RS(T_v) \cap WS(T_i) \stackrel{?}{=} \emptyset$ | **Must abort $T_v$** (only choice; $T_i$ already committed) |
| **Forward Validation** | Transactions $T_a$ that are **currently active** (still in read phase) | $WS(T_v) \cap RS(T_a) \stackrel{?}{=} \emptyset$ | **Flexible:** can abort $T_v$, defer $T_v$, or abort active $T_a$ |

**Worked OCC Trace (HW4 Problem 6 pattern):**

| Tx | $TS$ | Read Set ($RS$) | Write Set ($WS$) | Read Phase | Validate | Write / Commit |
| :--- | :---: | :--- | :--- | :---: | :---: | :---: |
| $T_1$ | $1$ | $\{A, B\}$ | $\{A\}$ | `t=1..3` | `t=4..5` | `t=6` |
| $T_2$ | $2$ | $\{B, C\}$ | $\{B\}$ | `t=2..5` | `t=7` | `t=8` *(after pass)* |
| $T_3$ | $3$ | $\{A, D\}$ | $\{D\}$ | `t=3..6` | `t=9` | — *(aborts)* |

- **Validate $T_2$ at `t=7` against $T_1$:**
  - Overlaps ($6 > 2$, Cond 1 fails).
  - Check Cond 2: $T_1$ finished writing at `t=6` before $T_2$ writes (`t=8`), AND $WS(T_1) \cap RS(T_2) = \{A\} \cap \{B,C\} = \emptyset$ $\implies$ **$T_2$ PASSES** (commits at `t=8`). *(Note: $T_1$'s `Read(B)` vs $T_2$'s `Write(B)` is fine because $T_2$'s write is private until `t=8`, matching $T_1 \to T_2$!)*
- **Validate $T_3$ at `t=9` against $T_1, T_2$:**
  - Against $T_2$: $WS(T_2) \cap RS(T_3) = \{B\} \cap \{A,D\} = \emptyset$ (OK).
  - Against $T_1$: $WS(T_1) \cap RS(T_3) = \{A\} \cap \{A,D\} = \{A\} \neq \emptyset$ $\implies$ **$T_3$ FAILS & ABORTS** ($T_3$ read stale `A` at `t=3` before $T_1$ committed `A` at `t=6`).

### 3.2 Timestamp Ordering (TO) Concurrency Control

Assign every transaction $T_i$ a unique timestamp $TS(T_i)$ at start. **Serialization order is fixed up front to match timestamp order** ($T_i \to T_j \iff TS(T_i) < TS(T_j)$). Each object $O$ tracks:
- `read-TS(O)`: largest timestamp of any transaction that successfully read $O$.
- `write-TS(O)`: largest timestamp of any transaction that successfully wrote $O$.

**Exact TO Rules (Coulouris §16.6; BHG Ch. 4; `cs425-w10-concurrency-replication-control.md`):**
1. **$T_i$ requests `Read(O)`:**
   - **Allow iff** $\text{write-TS}(O) \le TS(T_i)$.
   - If allowed: execute read and update $\text{read-TS}(O) \leftarrow \max(\text{read-TS}(O), TS(T_i))$.
   - If $\text{write-TS}(O) > TS(T_i)$: a younger transaction already overwrote $O$ $\implies$ **abort $T_i$** and restart with a **new, larger timestamp**.
2. **$T_i$ requests `Write(O)`:**
   - **Allow iff** $\max(\text{read-TS}(O), \text{write-TS}(O)) \le TS(T_i)$ (i.e., **both** $\text{read-TS}(O) \le TS(T_i)$ **and** $\text{write-TS}(O) \le TS(T_i)$).
   - If allowed: execute write and update $\text{write-TS}(O) \leftarrow TS(T_i)$.
   - Otherwise: a younger transaction already read or wrote $O$ $\implies$ **abort $T_i$** and restart with a **new, larger timestamp**.

**Key Properties & Variants:**
- **Deadlock-free!** Basic TO never waits on locks; it immediately rejects/aborts out-of-order operations. (Tradeoff: can suffer **livelock / starvation** if a long transaction keeps getting aborted and restarted, though restarting with a larger TS helps it avoid prior conflicts.)
- **Thomas' Write Rule (BHG Ch. 4):** If $T_i$ wants to `Write(O)` and $\text{read-TS}(O) \le TS(T_i)$ holds, **but** $\text{write-TS}(O) > TS(T_i)$, instead of aborting $T_i$, simply **ignore (drop) $T_i$'s obsolete write**! A younger transaction's write already supersedes $T_i$'s write, and no younger transaction read $O$ in between.
- **Multiversion CC (MVCC / MVTO):** Maintain multiple timestamped versions of each object (committed + per-transaction tentative versions). A read by $T_i$ is routed to the latest version with $\text{write-TS} \le TS(T_i)$, so **reads rarely abort** and don't block writers (`Lec4&Lec5PessimisticAndOptimisticConcurrency.md`; Coulouris §16.6).
- **NoSQL connection (`cs425-w10-concurrency-replication-control.md`):** Last-Write-Wins (Cassandra/DynamoDB) uses physical timestamps (unsafe under clock skew — an older write with a fast clock overwrites a newer write); Riak uses **vector clocks** to detect concurrent writes and preserve siblings.

---

## Section 4: Replication Control & Quorums

### 4.1 Availability Math & Replication Goals

- **Availability with $k$ independent replicas**, each independently unavailable a fraction $f$ of the time (available $1 - f$):
  $$\text{Availability} = 1 - f^k$$
  - *"Nines" conversion (`QuizNotes.md` Q8):* $m$ nines means availability $1 - 10^{-m}$ (unavailability $10^{-m}$). If each replica has 1 nine ($f = 0.1$), achieving 5 nines ($f^k \le 10^{-5}$) requires **$k = 5$ replicas** ($1 - 0.1^5 = 0.99999$).
  - *Caveat:* $1 - f^k$ assumes **read-any / write-any** availability and **independent failures** (no correlated rack/power failures). Under majority quorums ($W > N/2$), availability requires at least $\lfloor N/2 \rfloor + 1$ replicas up, not just 1!
- **Two Core Properties (`Lec1Replication.md`):**
  1. **Replication transparency:** Clients interact with a **Front End (FE)** and remain unaware of multiple physical copies.
  2. **Replication consistency:** Clients observe behavior consistent with a single logical copy (Linearizability / SC / 1SR).

### 4.2 Passive vs. Active Replication (Replicated State Machine)

Both rest on the **Replicated State Machine (RSM)** theorem (Schneider 1990): *identical deterministic state machines initialized to the same state and fed the same inputs in the same order produce identical states and outputs.*

- **Passive (Primary–Backup):** FE $\to$ Primary $\to$ Primary executes, totally orders updates, propagates state/log to Backups $\to$ Backups ACK $\to$ Primary replies to FE. On primary crash, run leader election; a backup takes over.
- **Active Replication:** FE multicasts every request to **all** replicas via **Total-Order Multicast** + **Virtual Synchrony** (so joins/crashes/view changes are ordered identically relative to messages at every replica).
  - **Determinism requirement:** Any non-determinism (local wall clock, `rand()`, thread scheduling, unordered hash map iteration) silently diverges replica states!

### 4.3 Consistency Models & Proof Counter-Examples

#### Linearizability vs. Sequential Consistency — Locality Proof (Herlihy & Wing 1990)
- **Linearizability is LOCAL (composable):** A history $H$ over objects $\{x_1, \dots, x_m\}$ is linearizable **iff** for every object $x_i$, the projection $H|x_i$ is linearizable. *(Proof intuition: real-time order across objects is a single shared partial order, so per-object linearization points merge cleanly without cycles.)*
- **Sequential Consistency is NOT local!**
  - **Counter-example (Two FIFO queues $p, q$; Processes $A, B$):**
    - Process $A$: `p.Enq(x)` $\to$ `q.Enq(y)` $\to$ `p.Deq() = y`
    - Process $B$: `q.Enq(x)` $\to$ `p.Enq(y)` $\to$ `q.Deq() = y`
  - **Projection $H|p$ is SC:** Legal order `B:p.Enq(y) < A:p.Enq(x) < A:p.Deq()=y` (respects program order + FIFO). Forces **`B:p.Enq(y) < A:p.Enq(x)`**.
  - **Projection $H|q$ is SC:** Legal order `A:q.Enq(y) < B:q.Enq(x) < B:q.Deq()=y` (respects program order + FIFO). Forces **`A:q.Enq(y) < B:q.Enq(x)`**.
  - **Global history $H$ is NOT SC:** Combining program orders and FIFO constraints creates a cycle:
    $$\text{A:p.Enq(x)} \xrightarrow{\text{PO}_A} \text{A:q.Enq(y)} \xrightarrow{\text{FIFO}_q} \text{B:q.Enq(x)} \xrightarrow{\text{PO}_B} \text{B:p.Enq(y)} \xrightarrow{\text{FIFO}_p} \text{A:p.Enq(x)}$$
    Contradiction! No global sequential order exists. $\blacksquare$

#### One-Copy Serializability (1SR) — A Serial Replicated History Can Violate 1SR!
- **Definition (BHG Ch. 8; Coulouris §18.5):** A replicated transaction history is **1SR** iff it is equivalent to a **serial** execution on a **single logical copy** of the database.
- **Counter-example (Serial over replicas, yet NOT 1SR):**
  - Objects $x, y$ each replicated at servers $A, B$ (initially $x_A = x_B = 0$, $y_A = y_B = 0$).
  - Suppose $T_1$ runs **completely to completion** first (while $B$ misses $x$'s update): `w1(x_A = 1); w1(y_A = 1); w1(y_B = 1); commit1`.
  - Then $T_2$ runs **completely to completion** second: `r2(y_B) -> 1; r2(x_B) -> 0; commit2`.
  - The physical schedule is **strictly serial** ($T_1$ then $T_2$), yet **violates 1SR**: reading $y=1$ forces $T_1 \to T_2$ in any 1-copy serial order, which requires $T_2$ to read $x=1$, contradicting $r_2(x)=0$!
  - **Partition / available-copies variant:** $T_1$ does `r1(x_A)=0; w1(y_A=1)` while $B$ is unreachable; then $T_2$ does `r2(y_B)=0; w2(x_B=1)` while $A$ is unreachable. Both read `0`, forcing $T_1 \to T_2$ AND $T_2 \to T_1$!

### 4.4 Gifford's Quorum Consensus (Gifford 1979; BHG Ch. 8; Coulouris §18.5)

Assign each replica $i$ a non-negative integer vote weight $v_i$, with total votes $N = \sum v_i$.
- A **read quorum** collects at least $R$ votes; a **write quorum** collects at least $W$ votes.
- **Two Required Inequalities:**
  $$R + W > N \quad \text{(Read–Write overlap: every read sees at least one replica with the latest write)}$$
  $$2W > N \;\; (\text{i.e., } W > N/2) \quad \text{(Write–Write overlap: every two writes overlap, totally ordering versions)}$$
- **Protocol with Version Numbers:**
  - **Read:** Contact a read quorum ($\ge R$ votes), fetch `(value, version)` from each, and return the value with the **highest version number** (guaranteed to be the latest committed write because $R + W > N$).
  - **Write:** Contact a write quorum ($\ge W$ votes), read their current version numbers, compute $v_{\text{new}} = \max(\text{versions}) + 1$, and write `(new_value, v_new)` to all replicas in the write quorum.
- **Tradeoffs & Special Cases:**
  - **ROWA (Read-One Write-All):** $R = 1, W = N$. Fast reads, zero write fault tolerance!
  - **Majority Quorums:** $R = W = \lfloor N/2 \rfloor + 1$ (e.g., $N=3 \implies R=W=2$, tolerates 1 failure).
  - **Weak Representatives (0 votes):** Replicas with $v_i = 0$ act as read caches/mirrors that can serve data once a read quorum confirms the current version number, without changing $N, R, W$ or affecting correctness (Gifford 1979).

---

## Section 5: Distributed Atomic Commit (2PC)

### 5.1 Why One-Phase Commit (1PC) Fails

In **1PC**, the coordinator simply sends `Commit` to all participants once operations finish. It breaks **Atomicity** because:
1. A participant has **no veto** — if its local concurrency check fails, a constraint breaks, or its data is corrupted, it must abort while other participants already committed.
2. A participant may **crash** after receiving `Commit` (or before persisting updates) with no way to recover tentative state.

### 5.2 Two-Phase Commit (2PC): State Machine & WAL Logging Points

2PC solves **Atomic Commit** across $n$ participant servers (shards/partitions) coordinated by a Coordinator $C$ (`Lec2Two-PhaseCommit.md`; Coulouris §17.3; BHG Ch. 7).

```text
COORDINATOR (C)                                PARTICIPANTS (P_1 ... P_n)
===============                                ==========================
[Working]                                      [Working]
   |                                              |
   |-- Phase 1: send Prepare(tx) ---------------->|
   |   (start vote timeout)                       | (decide local commitability)
   |                                              |-- If NO:  log <Abort>, reply Vote-No --> [ABORTED] (unilateral!)
   |                                              |-- If YES: WAL-log <Prepared + tentative writes> (fsync!)
   |<-- Vote-Yes / Vote-No -----------------------|           reply Vote-Yes --> [UNCERTAIN / PREPARED] (BLOCKED!)
   |                                              |
   |-- Decision (Phase 2):                        |
   |   ALL Yes before timeout?                    |
   |     YES -> WAL-log <Commit> (fsync!)         |
   |            send Commit(tx) ----------------->|--> WAL-log <Commit>, apply updates, release locks -> [COMMITTED]
   |     ANY No or timeout?                       |
   |     NO  -> WAL-log <Abort>                   |
   |            send Abort(tx) ------------------>|--> WAL-log <Abort>, discard tentative, release locks -> [ABORTED]
   |                                              |
   |<-- HaveCommitted / Ack ----------------------|
   |-- WAL-log <Done>                             |
```

**Critical WAL (`fsync`) Ordering Rules:**
1. Participant MUST force-write `<Prepared + tentative data>` to stable storage **BEFORE** sending `Vote-Yes` (otherwise a crash after sending `Yes` loses the updates it promised to commit!).
2. Coordinator MUST force-write `<Commit>` to stable storage **BEFORE** sending `Commit` (the **commit point** of the transaction; ensures recovery replays `Commit` rather than flipping to `Abort`).
3. Every message (`Commit(tx)`, `Abort(tx)`) must be **idempotent** on `txid`.

### 5.3 Complete 2PC Failure & Timeout Matrix (High Exam ROI!)

| Failure / Timeout Scenario | Who Detects It | Exact Correct Action | Blocking? |
| :--- | :--- | :--- | :---: |
| **1. `Prepare` message lost** | Participant (idle timeout) | Participant has NOT voted `Yes` $\implies$ **unilaterally aborts** (if `Prepare` arrives later, replies `No`). Coordinator times out waiting for vote and sends `Abort`. | No |
| **2. Participant votes `No`** | Participant | Logs `<Abort>`, replies `Vote-No`, and **aborts immediately unilaterally** (no need to wait for Phase 2). | No |
| **3. Participant votes `Yes`, then crashes before Phase 2** | Participant (upon reboot) | Reads `<Prepared>` from its WAL $\implies$ knows it is **uncertain**, polls Coordinator (or peers via cooperative termination) for decision, then commits or aborts. | Until $C$ replies |
| **4. `Vote-Yes` / `Vote-No` message lost** | Coordinator (vote timeout) | Coordinator assumes failure, logs `<Abort>`, and sends `Abort` to all participants. | No |
| **5. `Commit` / `Abort` message lost** | Participant (in `Uncertain` state) | **CANNOT decide unilaterally!** Repeatedly polls Coordinator (e.g., `GetDecision(tx)`) until decision arrives. | Until reply |
| **6. Coordinator crashes AFTER participants vote `Yes`, BEFORE sending decision** | Uncertain Participants | **2PC BLOCKS!** Yes-voters hold locks and **cannot unilaterally abort OR commit** (coordinator might have logged `Commit` and told another server, or logged `Abort`). Must wait for Coordinator recovery! | **YES — Blocking!** |

> **Why 2PC is inherently blocking (BHG Ch. 7, Prop. 7.1–7.2):** Even with timeouts or cooperative termination (asking peers), if the coordinator crashes and all reachable peers are in the `Uncertain` state, no participant knows whether the coordinator logged `<Commit>` or `<Abort>` before crashing. **Standard CS 425 fix:** Replace the single coordinator with a **Paxos/Raft-replicated coordinator** so the commit decision survives coordinator crashes—while *still* requiring unanimous `Yes` votes in Phase 1!

### 5.4 Crucial Exam Distinction: 2PC vs. Paxos / Raft (`ProvidedPracticeQuestions.md` Q3!)

| Property | Two-Phase Commit (2PC) | Paxos / Raft (Consensus) |
| :--- | :--- | :--- |
| **Problem solved** | **Atomic Commit** across heterogeneous shards/partitions | **State-Machine Replication** across homogeneous replicas |
| **Participant state** | Each server holds **different objects/partitions** (e.g., Bank A vs. Bank B) | Every replica holds an **identical copy** of the same log/state |
| **Agreement threshold** | **UNANIMOUS `Yes`** ($n$ of $n$); **every participant has a veto!** | **Majority quorum** ($\lfloor n/2 \rfloor + 1$ of $n$) |
| **Why quorum works / fails** | **Quorum FAILS in 2PC!** A non-quorum server might have local corruption, a failed integrity check, or a lock/validation abort (voted `No`) — committing anyway leaves Bank A debited and Bank B aborted (**breaks Atomicity!**) | **Quorum SUCCEEDS in Paxos/Raft** because replicas are interchangeable copies of the same state; any two majorities intersect ($Q_1 \cap Q_2 \neq \emptyset$), guaranteeing safety, and minority lagging replicas simply catch up from the majority log! |
| **Liveness under 1 crash** | **Blocks** if coordinator crashes while participants are uncertain (and aborts if any participant is down in Phase 1) | **Non-blocking** as long as a majority ($\ge \lfloor n/2 \rfloor + 1$) are alive and reachable |

---

## How Indy Could Twist This on the Final ("Algorithm Twists" & Proof Traps)

CS 425 Final questions systematically modify one line of a classic algorithm and ask: *"Does it still satisfy [Safety/Serial Equivalence/Atomicity/Deadlock-freedom]? Prove or give a counter-example."* Master these 5 twists (plus the 2 official practice twists):

### Twist 1: Releasing Read Locks Early While Holding Write Locks Until Commit
- **Question:** Suppose a 2PL system holds all write locks until commit/abort, but releases read locks early. Is it still Strict 2PL? Does it preserve serial equivalence? Does it prevent cascading aborts?
- **Answer (Distinguish the TWO exact cases!):**
  - **Case A — Read locks released ONLY in the shrinking phase (strictly obeys 2PL: no lock acquired/promoted after any read lock is released):**
    - **Strict 2PL?** **Yes** by BHG Ch. 3's formal definition (Strict 2PL requires holding *write* locks to commit; holding *all* locks is formally **Rigorous 2PL**, though CS 425 slides often informally say "Strict 2PL = hold all locks").
    - **Serial equivalence?** **Yes** — 2PL's lock-point proof still holds.
    - **Prevents cascading aborts?** **Yes** — dirty reads only happen when $T_2$ reads $T_1$'s uncommitted *write*; holding write locks until commit/abort makes dirty reads impossible. Releasing $T_1$'s read lock only lets $T_2$ write after $T_1$ read ($T_1 \to T_2$), which never depends on $T_1$ committing.
  - **Case B — Read locks released immediately after each read, BEFORE acquiring later locks (violates 2PL; i.e., SQL *Read Committed*):**
    - **Strict 2PL?** **No** (violates 2PL). **Prevents cascading aborts?** **Yes** (write locks still held to commit).
    - **Serial equivalence?** **NO!** *Counter-example:* Initial $A = 10, B = 10$. $T_1$: `R(A); R(B)`. $T_2$: `W(A,20); W(B,20); commit`.
      1. $T_1$ locks `RL(A)`, reads $A = 10$, **releases `RL(A)`**.
      2. $T_2$ locks `WL(A), WL(B)`, writes $A = 20, B = 20$, **commits** and releases locks.
      3. $T_1$ locks `RL(B)`, reads $B = 20$, commits.
      - Conflicts: on $A$, $T_1 \to T_2$; on $B$, $T_2 \to T_1$ (**cycle**). $T_1$ reads $(10, 20)$, impossible in any serial schedule!

### Twist 2: 2PL Allowing Lock Promotion During the Shrinking Phase
- **Question:** A 2PL variant forbids acquiring *new* locks during the shrinking phase, but allows **promoting** an already-held `Read` lock to a `Write` lock during the shrinking phase. Does it preserve serial equivalence?
- **Answer:** **NO.** Promoting `RL(B)` $\to$ `WL(B)` grants exclusive write access *after* another lock was already released, breaking the lock-point ordering proof.
- **Counter-example:** Initial $A = 0, B = 0$.
  - $T_1$: `R(A); W(B, 1)` $\qquad$ $T_2$: `W(A, 2); R(B)`
  - Schedule:
    1. $T_1$ acquires `RL(A)` and `RL(B)`, runs `R(A)` $\to 0$.
    2. $T_1$ enters shrinking phase: **releases `RL(A)`** (retains `RL(B)`).
    3. $T_2$ acquires `WL(A)`, runs `W(A, 2)` *(Conflict on $A$: **$T_1 \to T_2$**)*.
    4. $T_2$ acquires `RL(B)` (allowed—shared with $T_1$'s `RL(B)`!), runs `R(B)` $\to 0$, releases `WL(A), RL(B)`, commits.
    5. $T_1$ (in shrinking phase!) **promotes `RL(B)` $\to$ `WL(B)`** (now uncontested!), runs `W(B, 1)`, releases `WL(B)`, commits *(Conflict on $B$: **$T_2 \to T_1$**)*.
  - **Cycle $T_1 \xrightarrow{A} T_2 \xrightarrow{B} T_1$:** Both $T_1$ read $A=0$ and $T_2$ read $B=0$, which matches neither $(T_1; T_2)$ ($T_2$ reads $B=1$) nor $(T_2; T_1)$ ($T_1$ reads $A=2$). $\blacksquare$

### Twist 3: Timestamp Ordering Checking Only `write-TS` on Writes (Ignoring `read-TS`)
- **Question:** In Timestamp Ordering, suppose `Write(O)` by $T_i$ checks only $\text{write-TS}(O) \le TS(T_i)$ and ignores $\text{read-TS}(O)$. Does it still guarantee serial equivalence?
- **Answer:** **NO.** A late write from an older transaction can sneak *between* two reads of a younger transaction (or overwrite an object a younger transaction already read), creating a cycle.
- **Counter-example (3 steps, 1 object!):** Initial $O = 0$, `W-TS(O) = 0`, `R-TS(O) = 0`.
  - $T_1$ ($TS = 1$): `W(O, 10)` $\qquad$ $T_2$ ($TS = 2$): `R(O); R(O)`
  - Schedule:
    1. $T_2$ (`TS=2`): `R(O)` — `W-TS(O) = 0 <= 2` ✓ $\implies$ returns **`0`**. *(Sets `R-TS(O) = 2`.)*
    2. $T_1$ (`TS=1`): `W(O, 10)` — buggy rule checks only `W-TS(O) = 0 <= 1` ✓ (ignores `R-TS(O) = 2 > 1`!) $\implies$ writes $O = 10$, sets `W-TS(O) = 1`.
    3. $T_2$ (`TS=2`): `R(O)` — `W-TS(O) = 1 <= 2` ✓ $\implies$ returns **`10`**!
  - **Cycle $T_2 \to T_1 \to T_2$:** $T_2$'s first `R(O)` precedes $T_1$'s `W(O)` ($T_2 \to T_1$), while $T_1$'s `W(O)` precedes $T_2$'s second `R(O)` ($T_1 \to T_2$). $T_2$ observed `0` then `10` with no local write—impossible in any serial schedule! *(Two-object variant: $T_1$ writes $A=1$, $T_2$ reads $B=0$, $T_1$ writes $B=1$ [buggy!], $T_2$ reads $A=1$ $\implies$ $T_1 \xrightarrow{A} T_2 \xrightarrow{B} T_1$.)* $\blacksquare$

### Twist 4: 2PC Where an Uncertain (`Vote-Yes`) Participant Unilaterally Aborts on Timeout
- **Question:** To make 2PC non-blocking, suppose a participant that voted `Yes` starts a timer; if it doesn't receive `Commit`/`Abort` before timeout, it unilaterally aborts. Is this correct?
- **Answer:** **NO — violates Atomicity!**
- **Counter-example:** Coordinator $C$, participants $P_1, P_2$.
  1. $C$ sends `Prepare` to $P_1, P_2$; both log `<Prepared>` and reply `Vote-Yes`.
  2. $C$ receives both `Yes` votes, logs `<Commit>`, and sends `Commit` to $P_1$ and $P_2$.
  3. $P_1$ receives `Commit` and **permanently commits**.
  4. The `Commit` message to $P_2$ is dropped/delayed (or $C$ crashes after sending to $P_1$ and before sending to $P_2$).
  5. $P_2$'s timer expires $\implies$ $P_2$ unilaterally **aborts**.
  - **Result:** $P_1$ committed while $P_2$ aborted $\implies$ **Atomicity violated!** (Similarly, unilaterally *committing* on timeout fails if $P_1$ voted `No` and $C$'s `Abort` to $P_2$ was delayed.) $\blacksquare$

### Twist 5: Quorum Replication with $R + W > N$ Satisfied, But $2W \le N$
- **Question:** Suppose a replicated key-value store with $N$ replicas uses version-numbered quorums with $R + W > N$ but $2W \le N$ (no external write lock). Is it safe (linearizable / conflict-free)?
- **Answer:** **NO — concurrent writes on disjoint quorums produce conflicting values with identical version numbers (and lost updates)!**
- **Counter-example:** $N = 4$ replicas $\{S_1, S_2, S_3, S_4\}$, $W = 2$, $R = 3$. Check: $R + W = 5 > 4$ ✓, but $2W = 4 \not> 4$ ✗. Initial state at all replicas: `(val = 0, ver = 0)`.
  1. Writer $W_1$ contacts write quorum $\{S_1, S_2\}$, sees max version `0`, writes `(val = 10, ver = 1)` to $S_1, S_2$.
  2. Concurrently, Writer $W_2$ contacts disjoint write quorum $\{S_3, S_4\}$, also sees max version `0`, writes `(val = 20, ver = 1)` to $S_3, S_4$.
  - **Result:** Replicas now hold **two distinct committed values (`10` and `20`) with the exact same highest version `ver = 1`!** A subsequent read quorum $R = 3$ (e.g., $\{S_1, S_2, S_3\}$) sees both `(10, v1)` and `(20, v1)` with no total order; two readers picking different tie-breakers (or different quorums) see divergent values, and concurrent RMW updates lose an update! $\blacksquare$

> **Official Practice Twists Checklist (`ProvidedPracticeQuestions.md`):**
> - **Q2 ("Limited-Greedy" 2PL — re-acquiring 1 previously released lock in shrinking phase):**
>   - **Breaks serial equivalence:** $T_1$ locks $A$, reads $A$, releases $A$; $T_2$ locks $A$, writes $A$, locks $B$, writes $B$, releases $A, B$; $T_1$ re-acquires $A$ and reads $A$ again $\implies T_1 \to T_2 \to T_1$ (or $T_1$ locks $A, B$, releases $A$, $T_2$ writes $A$, then $T_1$ re-acquires $A$!).
>   - **Still deadlocks:** Standard growing-phase cycle on $A, B$.
> - **Q3 (Quorum-Modified 2PC):** **Incorrect** — breaks Atomicity (see Section 5.4 above: a minority server may vote `No`/abort due to local corruption/constraint while a majority votes `Yes` and commits; contrast with Raft/Paxos where replicas hold identical state so majority intersection guarantees safety).

---

## Local Note Gaps & Gotchas

Audit of the Week 10 lecture notes (`Week10/Lesson 1...`, `Week10/Lesson 2...`) against Coulouris 5th ed., BHG (1987), and the Final Exam practice problems:

1. **`Lec3SerialEquivalence.md` (Lines 9–21) — Incomplete & Incorrect Definition:**
   - Defines serial equivalence solely via *"identical final system state"*, **omitting identical return values to clients (reads)**. (An inconsistent retrieval leaves the final database state identical to serial order, yet fails serial equivalence!)
   - Line 21 writes *"must produce the same final system state as a **different interleaving**"* — **WRONG!** Must match a **serial** execution, not just another interleaving.
2. **`Lec2Two-PhaseCommit.md` (Lines 2–4, 24–25) — Dangerous Conflation & Missing Blocking Point:**
   - Frames 2PC as coordinating **"replicas"** — dangerous for `ProvidedPracticeQuestions.md` Q3! 2PC coordinates **heterogeneous shards/servers** in a distributed transaction (every participant has a veto), whereas **homogeneous replicas** use consensus (Paxos/Raft) or quorums.
   - Line 24 glosses over the **uncertainty / blocking period**: when the coordinator crashes after participants vote `Yes`, Yes-voters **block** until recovery (they cannot unilaterally commit or abort).
   - Line 25 says on lost `Prepare`, the server *"times out and votes No"* — more accurately, a server that hasn't received `Prepare` **unilaterally aborts locally** on timeout (and replies `No` only if a delayed `Prepare` arrives later).
3. **`Lec4&Lec5PessimisticAndOptimisticConcurrency.md` — Major Omissions:**
   - **Omits Strict 2PL entirely** (and never notes that plain 2PL suffers dirty reads / cascading aborts).
   - **Omits lock promotion & lock-conversion deadlock** (2 transactions holding `RL(x)` both trying to upgrade to `WL(x)`).
   - **Omits distributed deadlocks** (global snapshot / edge-chasing for cross-server WFG cycles) and **Wait-Die / Wound-Wait** deadlock prevention.
   - **Omits Kung–Robinson's 3-phase OCC (private workspace + 3 validation conditions + backward vs. forward validation)** — only describes the naive in-place-write version that causes cascading aborts.
   - **Timestamp Ordering** omits the restart rule (must restart with a **new, larger** timestamp — opposite of Wait-Die/Wound-Wait!), omits deadlock-freedom, and omits Thomas' Write Rule.
4. **`Lec1Replication.md` — Major Omissions & Two Overstatements:**
   - **Completely omits** Linearizability, Sequential Consistency, 1SR, Gifford's Quorums ($R+W>N$, $2W>N$), and the determinism requirement for Active Replication!
   - Line 12 (*"$k$ replicas tolerate failure of any $k-1$ servers"*) holds only for read-any availability ($1-f^k$), **not** for quorum/consensus replication (which tolerates $< k/2$ crashes).
   - Line 13 (*"lowering per-replica load by roughly a factor of $k$"*) holds for **reads**, **not writes** (writes must propagate to all replicas or a write quorum $W$).
5. **`Lec1RPCs.md` (Lines 38, 40) — Two Subtle Imprecisions:**
   - Line 38 says `Maybe` has *"no retransmission on duplicate messages"* — should say **no retransmission on timeout/loss** (and no duplicate filtering).
   - Line 40 implies idempotent operations are always safe under **at-least-once** RPC — remember **HW4 Problem 5**: even `W(x = 2)` breaks linearizability and sequential consistency under at-least-once RPC when **concurrent writers** exist!
6. **Terminology Gotcha (`Strict 2PL` vs. `Rigorous 2PL`):**
   - Bernstein–Hadzilacos–Goodman (Ch. 3) define **Strict 2PL** as holding **write locks** until commit/abort (and **Rigorous 2PL** as holding *all* locks until commit/abort). CS 425 / Coulouris often informally say "Strict 2PL holds all locks until commit/abort." On an exam twist about releasing read locks early, explicitly state both the 2PL rule and why holding write locks alone suffices to prevent dirty reads/cascading aborts!
