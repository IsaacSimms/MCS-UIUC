# CS425 Fall 2026 — Homework 4: Research, Context & Example Answers

> **Quick Checklist (`Instructions.md`):** Attempt **any 8 of 10** problems (only the first 8 are graded; 10 pts each). Start each problem on a fresh page, justify all answers, and cite URLs for Problem 9 (≤ 1 page). Due **Thu Dec 3, 2026, 11:59 pm CT** on Gradescope.
>
> *All 10 problems are covered below so you can pick the 8 you feel strongest on (easiest/most mechanical picks: **P2, P3, P4, P6, P7, P8, P10** + one of **P1 / P5 / P9**).*

## At-a-Glance Map

| # | Topic | UIUC CS425 Lecture | Primary Source |
| --- | --- | --- | --- |
| 1 | Ordered Maekawa Mutex | L19 (Mutual Exclusion) | Maekawa (1985); Coulouris §15.2 |
| 2 | Serial Equivalence | L20–21 (Concurrency Control) | Coulouris §16.2; Bernstein et al. (1987) |
| 3 | Conservative 2PL & Lock Ordering | L21 (Concurrency Control) | Coulouris §16.4, §17.5; Coffman et al. (1971) |
| 4 | Just-in-Time Locking (Non-2PL) | L21 (Concurrency Control) | Eswaran et al. (1976); Coulouris §16.4 |
| 5 | Linearizability vs. Seq. Consistency | L20 (RPC), L22 (Replication) | Herlihy & Wing (1990); Lamport (1979) |
| 6 | OCC with Timestamp Ordering | L21 (Concurrency Control) | Kung & Robinson (1981); Coulouris §16.5 |
| 7 | Dominant Resource Fairness (DRF) | L23 (Scheduling) | Ghodsi et al. (NSDI 2011, §4–4.1) |
| 8 | DSM Invalidate Protocol | L25 (Distributed Shared Memory) | Li & Hudak (1989); Coulouris §6.5 |
| 9 | DNNs vs. Storm, Pipeline Parallelism, FT | L23 (Storm), L26 (ML) | Abadi et al. (2016); Huang et al. (2019); Narayanan et al. (2019); PyTorch Docs |
| 10 | NFSv3 Client & Server Caching | L24 (Distributed File Systems) | RFC 1813; Sandberg et al. (1985); Coulouris §12.3 |

---

## Problem 1 — Lexicographically Ordered Maekawa's Algorithm

### Context & Research
- **Standard Maekawa (CS425 L19; Maekawa 1985; Coulouris §15.2):** Each process $P_i$ has a voting set $V_i$ where $\forall i, j: V_i \cap V_j \neq \emptyset$. Each voter grants at most one vote at a time (`voted` flag) and queues extra `Request`s in a **FIFO** queue until `Release`.
- **Why basic Maekawa deadlocks:** Multicast requests arrive in arbitrary orders, letting processes form a circular wait in the wait-for graph. Requesting votes sequentially in a **global strict total order** breaks circular wait (the same principle as ordered lock acquisition).

### Example Answer
- **(a) Safe (Mutual Exclusion)? — Yes.**
  - A process enters the critical section (CS) only after receiving `Reply` from **all** members of $V_i$.
  - Changing the request order does not alter quorum intersection: for any two processes $P_i, P_j$, there exists a shared voter $P_k \in V_i \cap V_j$.
  - Because $P_k$ sets `voted = true` upon replying and does not reply to another requester until receiving `Release`, $P_k$ cannot simultaneously vote for both $P_i$ and $P_j$. Thus at most one process can hold all votes of its voting set at once.
- **(b) Deadlock-Free? — Yes.**
  - Suppose for contradiction a deadlock cycle exists: $P_{a_1} \to P_{a_2} \to \dots \to P_{a_m} \to P_{a_1}$, where $P_{a_r}$ waits for voter $v_r$ whose vote is currently held by $P_{a_{r+1}}$ (indices mod $m$).
  - Because $P_{a_{r+1}}$ holds $v_r$'s vote and is blocked requesting $v_{r+1}$ in strictly increasing lexicographical order, we must have $v_r < v_{r+1}$ for all $r$.
  - Chaining around the cycle yields $v_1 < v_2 < \dots < v_m < v_1$, a contradiction. Hence no circular wait (and no deadlock) can occur.
- **(c) Starvation-Free? — Yes** *(assuming standard FIFO request queues at each voter, reliable channels, no crashes, and finite CS duration)*.
  - Proof by backward induction on voter IDs ($v_{\max}$ down to $v_{\min}$):
    - **Base case ($v_{\max}$):** Any process $Q$ holding $v_{\max}$'s vote has already acquired all its lower-ID votes (since $v_{\max}$ is last in its sorted $V_Q$), so $Q$ immediately enters the CS, exits in finite time, and sends `Release` to $v_{\max}$. Because $v_{\max}$'s queue is FIFO and there are finitely many ($N$) processes, any queued request by $P_i$ has at most $N-1$ requests ahead of it (new requests from re-entering processes go to the back) and receives `Reply` in finite time.
    - **Inductive step ($v$):** Assume every voter $u > v$ grants every request in finite time. Whoever holds $v$'s vote only needs replies from finitely many voters $u > v$, so it enters/exits the CS and releases $v$ in finite time. By FIFO queueing at $v$, $P_i$ receives `Reply` from $v$ in finite time.
  - Thus $P_i$ obtains all votes in $V_i$ in finite time and cannot starve. *(Note: if a voter used a non-FIFO/arbitrary queue instead of FIFO, a process could be bypassed forever and starve.)*

---

## Problem 2 — Serial Equivalence

### Context & Research
- **CS425 L20–21; Coulouris §16.2:** Two operations from different transactions **conflict** iff they access the **same object** and **at least one is a write** (`R–W`, `W–R`, `W–W`). `R–R` never conflicts.
- **Criterion:** An interleaving of $T_1, T_2$ is serially equivalent iff **all** conflicting pairs are ordered identically—either all $(T_1, T_2)$ or all $(T_2, T_1)$.

### Example Answer
Given $T_1$: `write(a, caz); read(b); write(c, foo);` and $T_2$: `write(a, bar); read(b); write(c, baz);`.  
Conflicting pairs: `(T1:write(a), T2:write(a))` and `(T1:write(c), T2:write(c))`. (`read(b)` vs. `read(b)` does **not** conflict.)

- **(a) Alternating interleaving:** `T1:W(a), T2:W(a), T1:R(b), T2:R(b), T1:W(c), T2:W(c)`.
  - **Yes, serially equivalent** (equivalent to $T_1$ then $T_2$).
  - On `a`: $T_1$ precedes $T_2$. On `c`: $T_1$ precedes $T_2$. All conflicting pairs follow $(T_1, T_2)$, yielding `a = bar`, `c = baz`, and original `b` for both reads.
- **(b) Is *every* interleaving serially equivalent? — Disagree (False).**
  - **Counterexample:** `T1:W(a, caz), T2:W(a, bar), T2:R(b), T2:W(c, baz), T1:R(b), T1:W(c, foo)`.
  - Conflicting pairs disagree: on `a`, order is $(T_1, T_2)$ (final `a = bar`); on `c`, order is $(T_2, T_1)$ (final `c = foo`). Neither serial order ($T_1;T_2 \Rightarrow$ `a=bar, c=baz`; $T_2;T_1 \Rightarrow$ `a=caz, c=foo`) produces `a = bar, c = foo`.
- **(c) Truncated $T_1', T_2'$ (dropping `write(c)`): All 6 are serially equivalent, 0 are not.**
  - There is only **one** conflicting pair remaining: `T1':W(a)` vs. `T2':W(a)` (since `read(b)`–`read(b)` does not conflict). A single conflicting pair can never contradict itself:
    - 3 interleavings with `T1':W(a)` before `T2':W(a)` $\equiv (T_1'; T_2')$: `(W1,R1,W2,R2)`, `(W1,W2,R1,R2)`, `(W1,W2,R2,R1)`.
    - 3 interleavings with `T2':W(a)` before `T1':W(a)` $\equiv (T_2'; T_1')$: `(W2,R2,W1,R1)`, `(W2,W1,R2,R1)`, `(W2,W1,R1,R2)`.

---

## Problem 3 — Conservative 2PL with Ordered Lock Acquisition

### Context & Research
- **CS425 L21; Coulouris §16.4, §17.5; Coffman et al. (1971):** Deadlock requires mutual exclusion, hold-and-wait, no preemption, and **circular wait**.
- Acquiring locks strictly in a **globally consistent, immutable strict total order** breaks circular wait—even if the underlying order does not match real-time clock order.

### Example Answer
- **(a) Special field = per-transaction access order — WILL DEADLOCK.**
  - Access order is local to each transaction, not a global order across objects.
  - **Counterexample:** $T_1$ accesses `A` then `B`; $T_2$ accesses `B` then `A`. At startup, $T_1$ acquires `lock(A)` and $T_2$ acquires `lock(B)`. Next, $T_1$ blocks requesting `lock(B)` (held by $T_2$) and $T_2$ blocks requesting `lock(A)` (held by $T_1$), forming cycle $T_1 \to T_2 \to T_1$.
- **(b) Special field = globally unique object ID — WILL NOT DEADLOCK.**
  - **Proof:** Globally unique IDs form a single strict total order `<` shared by all transactions. Suppose a deadlock cycle exists: $T_1 \to T_2 \to \dots \to T_k \to T_1$, where $T_i$ waits for object $O_i$ held by $T_{i+1}$ (mod $k$). Because all needed locks are acquired serially up front in strictly increasing ID order, $T_{i+1}$ holding $O_i$ while requesting $O_{i+1}$ implies $\text{id}(O_i) < \text{id}(O_{i+1})$ for all $i$. Chaining gives $\text{id}(O_1) < \dots < \text{id}(O_k) < \text{id}(O_1)$, a contradiction.
- **(c) Special field = first creation UTC time + unique random salt/nonce — WILL NOT DEADLOCK.**
  - **Proof:** Each object's *first* creation time + unique salt is **immutable** and **globally unique**. Even if servers have clock skew (so timestamps aren't accurate real time or two objects share the same UTC time), the unique salt guarantees distinct strings, and lexicographical comparison over distinct immutable strings defines a single **strict global total order** `<` seen identically by all transactions. By the exact same contradiction proof as (b), no wait-for cycle can form.

---

## Problem 4 — Just-in-Time Lock Acquisition & Immediate Release

### Context & Research
- **CS425 L21; Eswaran et al. (1976); Coulouris §16.4:** Locks alone do not guarantee serial equivalence; **Two-Phase Locking (2PL)** requires that once a transaction releases *any* lock, it may never acquire another. Releasing early violates 2PL, while still holding one lock during a later access permits hold-and-wait cycles.

### Example Answer
- **(a) Satisfies serial equivalence? — No.**
  - Releasing `lock(A)` immediately after the last access to `A` and then acquiring `lock(B)` violates 2PL.
  - **Counterexample:**
    - $T_1$: `write(A, 1); write(B, 1);`
    - $T_2$: `write(A, 2); write(B, 2);`
    - Interleaving: (1) $T_1$ locks `A`, runs `write(A, 1)`, releases `A`; (2) $T_2$ locks `A`, runs `write(A, 2)`, releases `A`; (3) $T_2$ locks `B`, runs `write(B, 2)`, releases `B`; (4) $T_1$ locks `B`, runs `write(B, 1)`, releases `B`.
    - Conflicts: on `A`, $(T_1, T_2)$; on `B`, $(T_2, T_1)$. Final state `A=2, B=1` matches neither serial execution (`T1;T2` $\to$ `2,2`; `T2;T1` $\to$ `1,1`).
- **(b) Deadlock-free? — No.**
  - A transaction holds `lock(A)` across intermediate operations if it accesses `A` again later, enabling circular hold-and-wait.
  - **Counterexample:**
    - $T_1$: `read(A); write(B, 1); write(A, 1);`
    - $T_2$: `read(B); write(A, 2); write(B, 2);`
    - Interleaving: (1) $T_1$ locks `A` and executes `read(A)` (must retain `lock(A)` until its final `write(A, 1)`); (2) $T_2$ locks `B` and executes `read(B)` (must retain `lock(B)` until its final `write(B, 2)`); (3) $T_1$ requests `lock(B)` (blocks on $T_2$); (4) $T_2$ requests `lock(A)` (blocks on $T_1$). Cycle $T_1 \to T_2 \to T_1 \Rightarrow$ **deadlock**.

---

## Problem 5 — Linearizability & Sequential Consistency Under Retried Writes

### Context & Research
- **CS425 L20 (RPCs), L22 (Replication); Herlihy & Wing (1990); Lamport (1979):**
  - **Sequential consistency:** There exists a single global total order of all *logical* client operations that preserves each client's program order and respects object semantics.
  - **Linearizability:** Sequential consistency **plus** real-time ordering (if op $A$ finishes before op $B$ starts, $A$ precedes $B$ in the total order).
  - **Why Lex Luthor is wrong:** `W(x=2)` is idempotent only when re-executed *in isolation*. With concurrent writers, at-least-once RPC re-execution can overwrite a newer write, making one logical write appear to take effect **twice** (fix: at-most-once RPC with duplicate filtering).

### Example Answer
Assume initial value $x = 0$ ($\neq 2$). Logically, $C_1$ issues **one** operation `W(x=2)`, and $C_2$ issues three in program order: `R1(x)` $\to$ `W(x=3)` $\to$ `R2(x)`.

- **(a) Interleaving violating linearizability:**
  1. `C1: W(x=2)` *(1st execution; $x \leftarrow 2$; ACK to $C_1$ lost)*
  2. `C2: R1(x)` $\to$ returns **`2`**
  3. `C2: W(x=3)` *($x \leftarrow 3$)*
  4. `C1: W(x=2)` *(re-execution; $x \leftarrow 2$; ACK reaches $C_1$)*
  5. `C2: R2(x)` $\to$ returns **`2`**
  - **Why it violates linearizability:** $C_1$ invoked only a single logical write `W(x=2)`, so it can have only **one** linearization point. Because `C2: R1(x)` returns `2` (and initial $x=0$), `C1: W(x=2)` must linearize **before** `C2: R1(x)`—and therefore before `C2: W(x=3)`. Yet `C2: R2(x)` executes after `C2: W(x=3)` and returns `2`, which would require `C1: W(x=2)` to also linearize **after** `C2: W(x=3)`. Impossible.
- **(b) Are all interleavings sequentially consistent? — No.**
  - The **exact same interleaving** from (a) violates sequential consistency:
    - Any valid sequential order must keep $C_2$'s program order: `R1(x) < W(x=3) < R2(x)`.
    - For `R1(x)` to return `2` (initial $x=0$), the single logical `C1: W(x=2)` must appear **before** `R1(x)`: `C1: W(x=2) < C2: R1(x) < C2: W(x=3) < C2: R2(x)`.
    - In that order, `C2: R2(x)` **must** return `3`, contradicting the observed return value `2`. Since no legal placement of `C1: W(x=2)` exists, sequential consistency is violated.

---

## Problem 6 — OCC with Timestamp Ordering

### Context & Research
- **CS425 L21; Kung & Robinson (1981); Coulouris §16.5:** In OCC, transactions execute in three phases—**Read** (writes go to private/tentative copies), **Validation**, and **Write** (commit tentative writes publicly).
- Under serial/backward validation, a validating transaction $T_j$ passes against an earlier committed transaction $T_i$ ($TS(T_i) < TS(T_j)$) if **at least one** Kung–Robinson condition holds:
  1. $T_i$ finished its write phase **before** $T_j$ started its read phase; **or**
  2. $T_i$ finished its write phase **before** $T_j$ starts its write phase, **and** $WS(T_i) \cap RS(T_j) = \emptyset$; **or**
  3. $T_i$ finished its read phase before $T_j$ finished its read phase, **and** $WS(T_i) \cap (RS(T_j) \cup WS(T_j)) = \emptyset$.

### Example Answer
Read/Write sets and timelines from the table:
- **$T_1$ ($TS=1$):** $RS(T_1) = \{A, B\}$, $WS(T_1) = \{A\}$, Read: `t=1..3`, Validate: `t=4..5`, Commit: `t=6`.
- **$T_2$ ($TS=2$):** $RS(T_2) = \{B, C\}$, $WS(T_2) = \{B\}$, Read: `t=2..5`, Validate: `t=7`.
- **$T_3$ ($TS=3$):** $RS(T_3) = \{A, D\}$, $WS(T_3) = \{D\}$, Read: `t=3..6`, Validate: `t=9`.

- **(a) Does $T_2$ pass or fail validation at `t=7` against $T_1$? — PASS.**
  - $T_1$ and $T_2$ overlap ($T_1$ commits at `t=6` after $T_2$ starts at `t=2`, so Condition 1 fails).
  - Check **Condition 2:** $T_1$ completes its write phase at `t=6`, strictly before $T_2$'s write phase (`t=8` after validation at `t=7`), **and**
    $$WS(T_1) \cap RS(T_2) = \{A\} \cap \{B, C\} = \emptyset.$$
  - *(Note: $T_1$'s `Read(B)` at `t=2` does not conflict with $T_2$'s `Write(B)` because $T_2$'s write is private until `t=8`, so `Read(B)` precedes `Write(B)`, matching $T_1 \to T_2$.)* Thus $T_2$ **passes** and commits at `t=8`.
- **(b) Does $T_3$ pass or fail validation at `t=9` against $T_1$ and $T_2$? — FAIL.**
  - **Against $T_2$:** $T_2$ committed at `t=8` before $T_3$ validates at `t=9`, and $WS(T_2) \cap RS(T_3) = \{B\} \cap \{A, D\} = \emptyset$ (passes Condition 2 against $T_2$).
  - **Against $T_1$:** $T_1$ and $T_3$ overlap ($T_1$ commits at `t=6` > $T_3$ start at `t=3`, Condition 1 fails), **and**
    $$WS(T_1) \cap RS(T_3) = \{A\} \cap \{A, D\} = \{A\} \neq \emptyset$$
    (so both Condition 2 and Condition 3 fail). Intuitively, $T_3$ read a stale value of `A` at `t=3` before $T_1$ committed its update to `A` at `t=6`, violating $T_1 \to T_3$. Thus $T_3$ **fails** validation and aborts.

---

## Problem 7 — Dominant Resource Fairness (DRF)

### Context & Research
- **CS425 L23; Ghodsi et al., NSDI 2011 (§4 & §4.1):** For a cluster with capacity $\langle C_{\text{CPU}}, C_{\text{RAM}} \rangle$, a job's **dominant resource** is the resource for which each task demands the largest fraction of total cluster capacity.
- **Section 4.1 Optimization Problem:** Let $x, y$ be the tasks allocated to Job 1 and Job 2. Maximize $(x, y)$ subject to:
  1. CPU capacity constraint: $c_1 x + c_2 y \le C_{\text{CPU}}$
  2. RAM capacity constraint: $m_1 x + m_2 y \le C_{\text{RAM}}$
  3. Equalize dominant shares: $s_1(x) = s_2(y)$

### Example Answer
Cluster capacity: **40 CPUs, 80 GB RAM**.

- **(a) Job 1: $\langle 2\text{ CPU}, 2\text{ GB}\rangle$; Job 2: $\langle 4\text{ CPU}, 4\text{ GB}\rangle$**
  - Shares per task: J1 = $\langle \frac{2}{40}, \frac{2}{80} \rangle = \langle \frac{1}{20}, \frac{1}{40} \rangle \Rightarrow$ dominant = **CPU** ($s_1 = \frac{x}{20}$). J2 = $\langle \frac{4}{40}, \frac{4}{80} \rangle = \langle \frac{1}{10}, \frac{1}{20} \rangle \Rightarrow$ dominant = **CPU** ($s_2 = \frac{y}{10}$).
  - Equalize: $\frac{x}{20} = \frac{y}{10} \Rightarrow x = 2y$.
  - Constraints: $2x + 4y \le 40 \Rightarrow 8y \le 40 \Rightarrow y = 5, x = 10$. Check RAM: $2(10) + 4(5) = 40 \le 80$ GB. ✓
  - **Allocation:** **Job 1:** `10 tasks` (`20 CPUs, 20 GB`); **Job 2:** `5 tasks` (`20 CPUs, 20 GB`). *(Dominant share = 50% each.)*

- **(b) Job 1: $\langle 4\text{ CPU}, 8\text{ GB}\rangle$; Job 2: $\langle 4\text{ CPU}, 8\text{ GB}\rangle$**
  - Shares per task: J1 = $\langle \frac{4}{40}, \frac{8}{80} \rangle = \langle \frac{1}{10}, \frac{1}{10} \rangle$ (tie; $s_1 = \frac{x}{10}$). J2 = $\langle \frac{1}{10}, \frac{1}{10} \rangle$ (tie; $s_2 = \frac{y}{10}$).
  - Equalize: $\frac{x}{10} = \frac{y}{10} \Rightarrow x = y$.
  - Constraints: $4x + 4y \le 40$ and $8x + 8y \le 80 \Rightarrow 2x \le 10 \Rightarrow x = 5, y = 5$. ✓
  - **Allocation:** **Job 1:** `5 tasks` (`20 CPUs, 40 GB`); **Job 2:** `5 tasks` (`20 CPUs, 40 GB`). *(Dominant share = 50% each.)*

- **(c) Job 1: $\langle 4\text{ CPU}, 2\text{ GB}\rangle$; Job 2: $\langle 8\text{ CPU}, 8\text{ GB}\rangle$**
  - Shares per task: J1 = $\langle \frac{4}{40}, \frac{2}{80} \rangle = \langle \frac{1}{10}, \frac{1}{40} \rangle \Rightarrow$ dominant = **CPU** ($s_1 = \frac{x}{10}$). J2 = $\langle \frac{8}{40}, \frac{8}{80} \rangle = \langle \frac{1}{5}, \frac{1}{10} \rangle \Rightarrow$ dominant = **CPU** ($s_2 = \frac{y}{5}$).
  - Equalize: $\frac{x}{10} = \frac{y}{5} \Rightarrow x = 2y$.
  - Constraints: $4x + 8y \le 40 \Rightarrow 16y \le 40 \Rightarrow y = 2.5, x = 5$. Check RAM: $2(5) + 8(2.5) = 30 \le 80$ GB. ✓
  - **Section 4.1 LP Allocation:** **Job 1:** `5 tasks` (`20 CPUs, 10 GB`); **Job 2:** `2.5 tasks` (`20 CPUs, 20 GB`, where the 0.5 task uses an integral `4 CPUs` and `4 GB`). *(Dominant share = 50% each.)*
  - *(Discrete-task note: if whole tasks only are enforced so Job 2 cannot run 0.5 of a task, flooring $y = 2$ gives Job 2 `2 tasks (16 CPUs, 16 GB)` and leaves 24 CPUs for Job 1 = `6 tasks (24 CPUs, 12 GB)`, or `5 tasks (20 CPUs, 10 GB)` if stopping once Job 2's next task no longer fits.)*

---

## Problem 8 — DSM Invalidate Protocol

### Context & Research
- **CS425 L25; Li & Hudak (1989, IVY); Coulouris §6.5:** The page-based invalidate protocol maintains two invariants:
  1. **SWMR (Single-Writer / Multiple-Reader):** Either $\ge 1$ processes hold the page in **R** mode (0 writers), **or** exactly 1 process holds it in **W** mode (0 other holders).
  2. **Single Owner:** Exactly one process is the **owner** (holds the latest valid copy). If any process holds **W** mode, it **must** be the owner.

### Example Answer
Process **P3** wants to write page **X**.

- **(a) P3 holds X in R, P4 holds X in W, P4 is owner — INVALID STATE.**
  - **Error:** Violates SWMR—a page cannot simultaneously be held in **Write** mode (P4) and **Read** mode (P3). Before P4 could hold X in W mode, all other copies (including P3's) must have been invalidated.
- **(b) P4 is owner and holds X in W — VALID STATE.**
  1. **Page fault at P3:** P3 attempts to write X without W access and traps to DSM software.
  2. **Write-fault request:** P3 sends a write/invalidation request for X to owner **P4** (via multicast/manager/owner hints).
  3. **Invalidate & transfer at P4:** P4 invalidates its own local W copy of X, sends the latest page X to P3, and transfers **ownership** to P3.
  4. **Write at P3:** P3 installs X, becomes the new **owner**, sets page X to **W** mode, and executes its write.
- **(c) P1 and P2 each hold X in W, P4 is owner — INVALID STATE (2 errors).**
  - **Error 1 (Multiple writers):** Both P1 and P2 hold X in **W** mode simultaneously, violating SWMR (at most one writer allowed).
  - **Error 2 (Owner mismatch / owner lacks valid W copy):** P4 is listed as the **owner**, yet P4 is neither holding X in W mode nor listed as holding a valid copy at all; under invalidate, the sole W holder **must** be the owner.
- **(d) P4 and P5 each hold X in R, P4 is owner — VALID STATE.**
  1. **Page fault at P3:** P3 attempts to write X without W access and traps to DSM software.
  2. **Request & invalidate:** P3 requests X + write access from owner **P4** (or multicasts a write/invalidation request).
  3. **Invalidate all R copies:** Both **P4** and **P5** invalidate their local R copies of X (P5 acknowledges invalidation).
  4. **Transfer page & ownership:** P4 sends the latest copy of X and transfers **ownership** to P3.
  5. **Write at P3:** Once P3 holds X and all other copies are invalidated, P3 becomes the **owner**, sets page X to **W** mode, and executes its write.

---

## Problem 9 — DNNs vs. Storm, Pipeline Parallelism & Training Fault Tolerance

### Context & Research
- **CS425 L23 (Storm) & L26 (ML); Abadi et al. (TensorFlow, OSDI 2016); Huang et al. (GPipe, NeurIPS 2019); Narayanan et al. (PipeDream, SOSP 2019); PyTorch Elastic Docs.**
- *Keep your submitted PDF answer to **≤ 1 page** and include your URLs/citations.*

### Example Answer
- **(a) Two similarities between DNNs (TensorFlow/PyTorch) and stream processing DAGs (Apache Storm):**
  1. **Directed Dataflow Graph Abstraction:** Both represent computation as a directed graph (DAG in forward passes / acyclic topologies) where vertices are operators (neural layers/tensor ops in TensorFlow/PyTorch; spouts and bolts in Storm) and edges carry flowing structured data (tensors vs. streams of tuples) ([Abadi et al. 2016](https://www.usenix.org/conference/osdi16/technical-sessions/presentation/abadi); [Apache Storm Concepts](https://storm.apache.org/releases/current/Concepts.html)).
  2. **Distributed Operator Placement & Parallelism:** Both partition and schedule graph nodes across distributed workers/devices (GPUs/CPUs/TPUs vs. Storm executors/tasks) and scale throughput by replicating operators across partitioned inputs (data-parallel mini-batches vs. bolt task parallelism via shuffle/fields groupings) while pipelining outputs from upstream to downstream nodes.

- **(b) Pipeline parallelism vs. data & model parallelism:**
  - **Pipeline Parallelism:** Partitions a DNN **inter-layer** into sequential stages assigned to different devices, then splits each mini-batch into smaller **micro-batches** that stream through the stages concurrently (like an assembly line) so devices overlap forward/backward passes instead of sitting idle ([GPipe, Huang et al. 2019](https://arxiv.org/abs/1811.06965); [PipeDream, Narayanan et al. 2019](https://people.eecs.berkeley.edu/~matei/papers/2019/sosp_pipedream.pdf)).
  - **Comparison:**
    - *Data Parallelism:* Replicates the **entire model** on every worker and shards input batches, synchronizing gradients via AllReduce—fails when the model exceeds single-device memory and incurs high gradient bandwidth.
    - *Model (Tensor/Intra-Layer) Parallelism:* Splits **individual layers/tensors** across devices, requiring tight, high-bandwidth collective sync *within* every layer (and naive inter-layer splitting without micro-batching leaves all but one device idle).
    - *Pipeline Parallelism* fits huge models across devices with only coarse point-to-point activation/gradient transfers at stage boundaries, trading small pipeline bubbles (GPipe) or weight versioning (PipeDream) for much higher utilization and lower communication overhead.

- **(c) Fault tolerance in large-scale distributed training (System: PyTorch Distributed Elastic / `torchrun`):**
  - Practical training clusters suffer frequent GPU/node failures and preemptions, so systems rely on **periodic/asynchronous checkpointing** (saving weights, optimizer state, and step/RNG state to shared storage or peer host memory, as in [Gemini, Wang et al. SOSP 2023](https://www.cs.rice.edu/~eugeneng/papers/SOSP23.pdf)) paired with **automated failure detection and elastic restart**.
  - **PyTorch Elastic (`torchrun`)** ([PyTorch Elastic Docs](https://docs.pytorch.org/docs/stable/distributed.elastic.html); [Fault-Tolerant `torchrun` Tutorial](https://docs.pytorch.org/tutorials/beginner/ddp_series_fault_tolerance.html)):
    1. Workers coordinate membership through a **rendezvous** backend (e.g., `c10d`/etcd) and periodically persist training **snapshots** (model + optimizer + epoch/step) to shared storage (e.g., via PyTorch Distributed Checkpoint).
    2. When any worker crashes or a node is preempted, `torchrun`'s agent detects the failure, terminates the remaining ranks, and runs a fresh **rendezvous** to reform a healthy process group (replacing failed nodes or shrinking/growing elastically within `[min_nodes, max_nodes]`).
    3. Restarted ranks automatically reload the latest snapshot and resume training without manual intervention, bounding lost work to the interval since the last checkpoint.

---

## Problem 10 — NFSv3 Client & Server Caching

### Context & Research
- **CS425 L24; Sandberg et al. (1985); RFC 1813 (NFSv3); Coulouris §12.3:**
  - **Client cache freshness rule:** A cached block (validated at $T_c$ with modification time $T_{m,\text{client}}$) is treated as valid at time $T$ if $(T - T_c < \text{TTL})$ **or** $(T_{m,\text{client}} = T_{m,\text{server}})$.
  - **Close-to-open & writes:** On `close(fd1)` at `t=4`, C1 flushes `"CLIENT1_DATA"` to server S.
    - **Server write-through (Config A):** S writes straight to persistent disk at `t=4` $\Rightarrow$ **survives** the `t=39` crash.
    - **Server delayed writes, unflushed before `t=39` (Configs B & C):** `"CLIENT1_DATA"` sits only in S's volatile page cache from `t=4..38` (visible to clients contacting S before `t=39`), then is **lost** on power failure at `t=39`, reverting S's disk to `"ORIGINAL"`.

### Example Answer

| Config | `t = 5s` | `t = 37s` | `t = 70s` |
| --- | --- | --- | --- |
| **(A)** Client cache (`TTL=30s`), Server write-through | `"ORIGINAL"` | `"CLIENT1_DATA"` | `"CLIENT1_DATA"` |
| **(B)** No client cache, Server delayed writes (unflushed) | `"CLIENT1_DATA"` | `"CLIENT1_DATA"` | `"ORIGINAL"` |
| **(C)** Client cache (`TTL=30s`), Server delayed writes (unflushed) | `"ORIGINAL"` | `"CLIENT1_DATA"` | `"ORIGINAL"` |

**Step-by-step justification:**
- **`t = 5s`** *(C2 cached `"ORIGINAL"` at $T_c = 1$; `fd2` is NOT reopened)*:
  - **(A) & (C):** Cache age is $5 - 1 = 4\text{s} < 30\text{s}$ (fresh), so C2 reads locally without contacting S $\Rightarrow$ **`"ORIGINAL"`**.
  - **(B):** Client caching is disabled, so C2 reads directly from S, which already received C1's flushed write at `t=4` in its page cache $\Rightarrow$ **`"CLIENT1_DATA"`**.
- **`t = 37s`** *(C2 opens & reads; S has NOT crashed yet)*:
  - **(A), (B), (C):** For (A) and (C), C2's cache is expired ($37 - 1 = 36\text{s} > 30\text{s}$, and `open()` also revalidates), so C2 checks $T_{m,\text{server}}$ at S, sees the file changed at `t=4`, fetches **`"CLIENT1_DATA"`**, and updates $T_c = 37$. For (B), C2 reads directly from S's page cache $\Rightarrow$ **`"CLIENT1_DATA"`**.
- **`t = 70s`** *(S crashed at `t=39`, rebooted at `t=49`; C2 opens & reads)*:
  - For (A) and (C), C2's cache from `t=37` is expired ($70 - 37 = 33\text{s} > 30\text{s}$), so C2 contacts S to revalidate/read.
  - **(A):** Write-through persisted `"CLIENT1_DATA"` to disk at `t=4`, surviving the crash $\Rightarrow$ **`"CLIENT1_DATA"`**.
  - **(B):** No client cache; S lost its unflushed page cache at `t=39`, so disk holds **`"ORIGINAL"`**.
  - **(C):** Cache expired ($33\text{s} > 30\text{s}$); S rebooted with persistent `"ORIGINAL"` whose $T_{m,\text{server}}$ (from `t=0`) $\neq T_{m,\text{client}}$ (from `t=4`). C2 invalidates its cached entry and fetches from S $\Rightarrow$ **`"ORIGINAL"`**.

---

## Sources

### UIUC CS425 Course Materials
- [CS425 Fall 2026 Lectures Schedule](https://courses.grainger.illinois.edu/cs425/fa2026/lectures.html) (L19 Mutual Exclusion, L20–21 RPC & Concurrency Control, L22 Replication Control, L23 Scheduling & Storm, L24 DFS, L25 DSM, L26 Graphs & ML)
- [CS425 L19 Mutual Exclusion (FA26)](https://courses.grainger.illinois.edu/cs425/fa2026/L19.FA26.pdf)
- CS425 Lecture Decks (FA25 reference copies): [L19–20 Concurrency](https://courses.grainger.illinois.edu/cs425/fa2025/L19-20.FA25.pdf), [L21 Replication](https://courses.grainger.illinois.edu/cs425/fa2025/L21.FA25.pdf), [L22.B Storm](https://courses.grainger.illinois.edu/cs425/fa2025/L22.B.FA25.pdf), [L23 Scheduling](https://courses.grainger.illinois.edu/cs425/fa2025/L23.FA25.pdf), [L24.A DFS](https://courses.grainger.illinois.edu/cs425/fa2025/L24.A.FA25.pdf), [L25.A DSM](https://courses.grainger.illinois.edu/cs425/fa2025/L25.A.FA25.pdf)
- Coulouris, Dollimore, Kindberg & Blair, *Distributed Systems: Concepts and Design*, 5th ed. (§6.5, §12.3, §15.2, §16.1–16.5, §17.5, §18.1–18.3)

### Primary Papers, RFCs & Official Docs
- **P1:** M. Maekawa, *"A $\sqrt{N}$ Algorithm for Mutual Exclusion in Decentralized Systems,"* ACM TOCS 3(2), 1985 ([CS425 copy](https://courses.grainger.illinois.edu/cs425/fa2022/p145-maekawa.pdf))
- **P2–P4:** K. P. Eswaran et al., *"The Notions of Consistency and Predicate Locks in a Database System,"* CACM 19(11), 1976; P. A. Bernstein, V. Hadzilacos & N. Goodman, *Concurrency Control and Recovery in Database Systems* (1987) ([MSR book](https://www.microsoft.com/en-us/research/people/philbe/book/)); E. G. Coffman et al., *"System Deadlocks,"* ACM Computing Surveys 3(2), 1971
- **P5:** M. P. Herlihy & J. M. Wing, *"Linearizability: A Correctness Condition for Concurrent Objects,"* ACM TOPLAS 12(3), 1990 ([PDF](https://www.cs.cmu.edu/~wing/publications/HerlihyWing90.pdf)); L. Lamport, *"How to Make a Multiprocessor Computer That Correctly Executes Multiprocess Programs,"* IEEE Trans. Computers, 1979
- **P6:** H. T. Kung & J. T. Robinson, *"On Optimistic Methods for Concurrency Control,"* ACM TODS 6(2), 1981 ([PDF](https://www.cs.cmu.edu/~15721-f24/papers/OCC.pdf))
- **P7:** A. Ghodsi et al., *"Dominant Resource Fairness: Fair Allocation of Multiple Resource Types,"* USENIX NSDI 2011 ([CS425 copy](https://courses.engr.illinois.edu/cs425/fa2026/nsdi_drf.pdf), [USENIX PDF](https://static.usenix.org/events/nsdi11/tech/full_papers/Ghodsi.pdf))
- **P8:** K. Li & P. Hudak, *"Memory Coherence in Shared Virtual Memory Systems,"* ACM TOCS 7(4), 1989 ([PDF](https://people.eecs.berkeley.edu/~prabal/resources/osprelim/LH89.pdf))
- **P9:** M. Abadi et al., *"TensorFlow: A System for Large-Scale Machine Learning,"* USENIX OSDI 2016 ([USENIX](https://www.usenix.org/conference/osdi16/technical-sessions/presentation/abadi)); [Apache Storm Concepts](https://storm.apache.org/releases/current/Concepts.html); Y. Huang et al., *"GPipe: Efficient Training of Giant Neural Networks using Pipeline Parallelism,"* NeurIPS 2019 ([arXiv](https://arxiv.org/abs/1811.06965)); D. Narayanan et al., *"PipeDream: Generalized Pipeline Parallelism for DNN Training,"* SOSP 2019 ([PDF](https://people.eecs.berkeley.edu/~matei/papers/2019/sosp_pipedream.pdf)); Z. Wang et al., *"Gemini: Fast Failure Recovery in Distributed Training with In-Memory Checkpoints,"* SOSP 2023 ([PDF](https://www.cs.rice.edu/~eugeneng/papers/SOSP23.pdf)); [PyTorch Distributed Elastic Docs](https://docs.pytorch.org/docs/stable/distributed.elastic.html) & [Fault-Tolerant `torchrun` Tutorial](https://docs.pytorch.org/tutorials/beginner/ddp_series_fault_tolerance.html)
- **P10:** B. Callaghan, B. Pawlowski & P. Staubach, *NFS Version 3 Protocol Specification*, [RFC 1813](https://www.rfc-editor.org/rfc/rfc1813.html) (1995); R. Sandberg et al., *"Design and Implementation of the Sun Network Filesystem,"* USENIX 1985 ([PDF](https://www.cs.ucf.edu/~eurip/papers/sandbergnfs.pdf))
