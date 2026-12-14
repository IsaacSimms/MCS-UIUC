---
topic: "CS 425 Extended Long-Form Practice (Questions 31–34)"
questions: 4
created: 2026-12-13
source: "User-uploaded Section 4/4 Long Answer screenshots (Q31–Q34)"
---

# CS 425 — Extended Long-Form Practice (Q31–Q34)

> **Format:** Transcribed verbatim from Section 4/4 (*Long Answer — 10 marks each*). Attempt all four problems above the spoiler barrier before checking the worked solutions below.

---

## Problems

### Question 31 — Vector Timestamps *(10 total marks)*

Consider a system with three processes: $P_0, P_1, P_2$. The initial vector timestamp for all processes is $(0, 0, 0)$. The execution is as follows:

1. $P_0$ performs a local step $E_1$.
2. $P_0$ sends message $M_1$ to $P_1$.
3. $P_1$ receives $M_1$ and then performs local step $E_2$.
4. $P_1$ sends message $M_2$ to $P_2$.
5. $P_2$ receives $M_2$ and then sends message $M_3$ to $P_0$.
6. $P_0$ receives $M_3$.

*Note: Treat `Send` and `Receive` as distinct events.*

**A.** For the execution described, calculate the vector timestamp for every event at every process. List them clearly.

---

### Question 32 — Chord P2P Finger Table & Routing *(10 total marks)*

In a Chord P2P system with 1024 points (10-bit), the following nodes are present: `0, 1, 2, 5, 12, 29, 70, 169, 408, 985`. A node cannot have itself as a finger table entry; if the target is the node itself, the successor is chosen.

**A.** Determine all finger table entries for Node 70. Then, trace the routing of a request for Key 500 starting from Node 70.

---

### Question 33 — Serial Equivalence & Conflict Graph *(10 total marks)*

- Transaction $T$: `Read(x), Read(y), Write(x), Commit`
- Transaction $U$: `Read(y), Write(y), Read(x), Commit`

Interleaving:
1. `T: Read(x)`
2. `U: Read(y)`
3. `T: Read(y)`
4. `U: Write(y)`
5. `T: Write(x)`
6. `U: Read(x)`
7. `T: Commit`
8. `U: Commit`

**A.** Is the provided schedule serially equivalent? Draw or describe the conflict graph and justify your conclusion.

---

### Question 34 — MapReduce Chain Design *(10 marks)*

You are given a dataset of user posts: `(userid, postid, timestamp)`. You want to find the user with the highest average number of posts per day. Describe a MapReduce algorithm (or chain of algorithms) to solve this. Specify the `(Key, Value)` pairs for each stage.

---

<!-- SPOILER BARRIER -->
<br>

---

## Worked Solutions

### Solution — Question 31 (Vector Timestamps)

**Rules Applied:**
- Vector index order: `(P0, P1, P2)`, initialized to `(0, 0, 0)` at each process.
- **Local / Send event at $P_i$:** increment $V_i[i] \leftarrow V_i[i] + 1$ (and attach $V_i$ to the sent message).
- **Receive event of message with timestamp $V_m$ at $P_i$:** increment $V_i[i] \leftarrow V_i[i] + 1$ and update $V_i[k] \leftarrow \max(V_i[k], V_m[k])$ for all $k \neq i$.

#### Step-by-Step Execution Trace

| Step | Process | Event | Message TS Received | Resulting Vector Timestamp |
| :--- | :--- | :--- | :--- | :--- |
| 1 | $P_0$ | Local step `E1` | — | `(1, 0, 0)` |
| 2 | $P_0$ | `Send(M1)` to $P_1$ | — | `(2, 0, 0)` |
| 3a | $P_1$ | `Recv(M1)` from $P_0$ | `(2, 0, 0)` | `(2, 1, 0)` |
| 3b | $P_1$ | Local step `E2` | — | `(2, 2, 0)` |
| 4 | $P_1$ | `Send(M2)` to $P_2$ | — | `(2, 3, 0)` |
| 5a | $P_2$ | `Recv(M2)` from $P_1$ | `(2, 3, 0)` | `(2, 3, 1)` |
| 5b | $P_2$ | `Send(M3)` to $P_0$ | — | `(2, 3, 2)` |
| 6 | $P_0$ | `Recv(M3)` from $P_2$ | `(2, 3, 2)` | `(3, 3, 2)` |

#### Clean Exam Output (Grouped by Process)
```text
P0: E1=(1,0,0), Send(M1)=(2,0,0), Recv(M3)=(3,3,2)
P1: Recv(M1)=(2,1,0), E2=(2,2,0), Send(M2)=(2,3,0)
P2: Recv(M2)=(2,3,1), Send(M3)=(2,3,2)
```

---

### Solution — Question 32 (Chord P2P Finger Table & Routing)

**Ring Setup:** $m = 10$ bits ($2^{10} = 1024$ ring positions, `0..1023`).
Sorted live nodes: `0, 1, 2, 5, 12, 29, 70, 169, 408, 985`.

#### Part 1: Finger Table for Node 70
For row $i \in \{0, 1, \dots, 9\}$, $\text{start}(i) = (70 + 2^i) \bmod 1024$, and $\text{finger}[i] = \text{successor}(\text{start}(i))$ (the first live node $\ge \text{start}(i)$ clockwise around the ring):

| Row $i$ | $2^i$ | $\text{start}(i) = (70 + 2^i) \bmod 1024$ | Finger Entry $\text{succ}(\text{start}(i))$ |
| :---: | :---: | :---: | :---: |
| 0 | 1 | 71 | **169** |
| 1 | 2 | 72 | **169** |
| 2 | 4 | 74 | **169** |
| 3 | 8 | 78 | **169** |
| 4 | 16 | 86 | **169** |
| 5 | 32 | 102 | **169** |
| 6 | 64 | 134 | **169** |
| 7 | 128 | 198 | **408** |
| 8 | 256 | 326 | **408** |
| 9 | 512 | 582 | **985** |

*(None of the start targets map to Node 70 itself, so the self-entry rule is never triggered for Node 70.)*

#### Part 2: Routing Trace for Key 500 Starting from Node 70
Key 500 is owned by $\text{successor}(500) = \mathbf{985}$.

1. **At Node 70:**
   - **Successor check:** $\text{succ}(70) = 169$. Is $500 \in (70, 169]$? **No.**
   - **Finger table lookup:** Distinct fingers are `{169, 408, 985}`. The closest finger strictly preceding Key 500 clockwise from 70 (i.e., in `(70, 500)`) is **408** (985 overshoots 500).
   - **Action:** Forward request to **Node 408**.
2. **At Node 408:**
   - **Successor check:** $\text{succ}(408) = 985$. Is $500 \in (408, 985]$? **Yes.**
   - **Action:** Forward request directly to successor **Node 985**.
3. **At Node 985:**
   - Node 985 is the owner of Key 500 (owns `(408, 985]`). Lookup completes.

**Final Routing Path:** `70 -> 408 -> 985` (2 hops).

---

### Solution — Question 33 (Serial Equivalence & Conflict Graph)

**Verdict:** **YES — the schedule IS serially equivalent**, specifically equivalent to the serial order **$T \to U$** ($T$ executed completely before $U$).

#### Step 1: Identify All Conflicting Pairs
Two operations conflict iff they are from **different transactions**, access the **same object**, and **at least one is a Write**.

- **Operations on `x` (in schedule order):**
  1. Step 1: `T: Read(x)`
  2. Step 5: `T: Write(x)`
  3. Step 6: `U: Read(x)`
  - *Cross-transaction conflicts on `x`:*
    - `T: Write(x)` (step 5) precedes `U: Read(x)` (step 6) $\implies$ **WR conflict: $T \to U$**.
    - (`T: Read(x)` and `U: Read(x)` do not conflict.)

- **Operations on `y` (in schedule order):**
  1. Step 2: `U: Read(y)`
  2. Step 3: `T: Read(y)`
  3. Step 4: `U: Write(y)`
  - *Cross-transaction conflicts on `y`:*
    - `T: Read(y)` (step 3) precedes `U: Write(y)` (step 4) $\implies$ **RW conflict: $T \to U$**.
    - (`U: Read(y)` and `T: Read(y)` do not conflict.)

#### Step 2: Conflict (Precedence) Graph
- **Vertices:** $\{T, U\}$
- **Directed Edges:** $T \to U$ (no edge $U \to T$)

```text
  [ T ] ──────────▶ [ U ]
         (on x: W->R)
         (on y: R->W)
```

#### Step 3: Justification
- The conflict graph is **acyclic** (contains no cycle), which is the necessary and sufficient condition for conflict serializability (serial equivalence).
- Its unique topological ordering is **$T \to U$**:
  - `T: Read(x)` and `T: Read(y)` both observe initial values; `U: Read(y)` observes initial `y` (since $T$ never writes `y`); `U: Read(x)` observes the value written by `T: Write(x)`. Every read sees the exact same value and the final database state is identical to running $T$ to completion followed by $U$.
- *(Note on recoverability: if $T$ were to abort after step 6, `U: Read(x)` would be a dirty read; however, because both transactions commit in this schedule, serial equivalence holds.)*

---

### Solution — Question 34 (MapReduce Chain Design)

#### Assumptions (State Explicitly on Exam)
1. **Definition of "average posts per day" for a user $u$:**
   $$\text{avg\_posts\_per\_day}(u) = \frac{\text{total posts by } u}{\text{number of distinct active days on which } u \text{ made } \ge 1 \text{ post}}$$
   *(Alternative interpretation noted at the end if defined over a user's full calendar span `max_day - min_day + 1` or a fixed global window $D$.)*
2. Each input record `(userid, postid, timestamp)` represents a unique post (if duplicate records with the same `postid` exist, deduplicate on `postid` in Stage 1).
3. `extract_date(timestamp)` maps a timestamp to its calendar day `YYYY-MM-DD` (in UTC).
4. **Tie-breaking:** If multiple users tie for the highest average, output all tied winners (or break ties deterministically by smallest `userid`).

---

#### 3-Stage MapReduce Chain (Maximally Parallel & Memory-Safe)

##### Stage 1 — Count Posts per `(userid, date)`
*Goal: Aggregate daily post counts in parallel without forcing all records for a heavy user onto one reducer.*

- **Input:** Raw records `(userid, postid, timestamp)`
- **`Map1(_, (userid, postid, timestamp))`:**
  - `date = extract_date(timestamp)`
  - Emit `Key = (userid, date)`, `Value = 1`
- **`Combiner1((userid, date), [1, 1, ...])`:** *(optional optimization)*
  - Emit `Key = (userid, date)`, `Value = sum(values)`
- **`Reduce1((userid, date), [c1, c2, ...])`:**
  - `daily_count = sum(values)`
  - Emit `Key = (userid, date)`, `Value = daily_count`

##### Stage 2 — Compute Average Posts per Active Day per `userid`
*Goal: Because Stage 1 emits at most one record per unique `(userid, date)`, every record arriving for `userid` corresponds to exactly one distinct active day — allowing $O(1)$ streaming accumulation with no in-memory date set.*

- **Input:** `((userid, date), daily_count)` from Stage 1
- **`Map2((userid, date), daily_count)`:**
  - Emit `Key = userid`, `Value = (daily_count, 1)` *(tuple = `(posts, active_days)`)*
- **`Combiner2(userid, [(p1, d1), (p2, d2), ...])`:** *(optional optimization)*
  - Emit `Key = userid`, `Value = (sum(p_i), sum(d_i))`
- **`Reduce2(userid, [(p1, d1), (p2, d2), ...])`:**
  - `total_posts = sum(p_i)`
  - `active_days = sum(d_i)`
  - `avg = total_posts / active_days`
  - Emit `Key = userid`, `Value = avg`

##### Stage 3 — Find the Global Maximum User
*Goal: Collapse all `(userid, avg)` pairs to the global maximum while using a Combiner so only 1 winning pair per map split crosses the network to the single final reducer.*

- **Input:** `(userid, avg)` from Stage 2
- **`Map3(userid, avg)`:**
  - Emit `Key = "GLOBAL_MAX"`, `Value = (userid, avg)`
- **`Combiner3("GLOBAL_MAX", [(u1, a1), (u2, a2), ...])`:**
  - Find `local_max = max(a_i)` and keep only pairs `(u_i, a_i)` with `a_i == local_max`.
  - For each kept pair, emit `Key = "GLOBAL_MAX"`, `Value = (u_i, local_max)`.
- **`Reduce3("GLOBAL_MAX", [(u1, a1), (u2, a2), ...])`:** *(1 reducer)*
  - Find `global_max = max(a_i)` across all incoming pairs.
  - For each `u_i` with `a_i == global_max` (or the single winner under deterministic tie-breaking):
    - Emit `Key = u_i`, `Value = global_max`.

---

#### Summary of `(Key, Value)` Pairs by Stage

| Stage | Map Output `(K, V)` | Reduce Output `(K, V)` | Purpose |
| :--- | :--- | :--- | :--- |
| **Stage 1** | `((userid, date), 1)` | `((userid, date), daily_count)` | Count posts per user per day in parallel |
| **Stage 2** | `(userid, (daily_count, 1))` | `(userid, avg_posts_per_day)` | Sum total posts & active days per user, compute average |
| **Stage 3** | `("GLOBAL_MAX", (userid, avg))` | `(max_userid, max_avg)` | Find global argmax (with local-max Combiner) |

#### Notes on Alternative Interpretations
- **User calendar-span denominator (`max_date - min_date + 1`):** In Stage 2, have `Map2` emit `Key = userid`, `Value = (daily_count, date, date)`; `Combiner2`/`Reduce2` maintain `(sum_posts, min_date, max_date)` and compute `avg = sum_posts / (days_between(min_date, max_date) + 1)`.
- **Global fixed date-range denominator $D$:** Since $D$ is identical for every user, maximizing `total_posts / D` is equivalent to finding the user with the maximum `total_posts` (2 stages: sum per `userid`, then global max).
- **Why 3 stages beat a naive 2-stage design:** A 2-stage design emitting `(userid, date)` directly in Stage 1 must hold a `Set<date>` per user in Reduce1 (unbounded memory per user and poor parallelism for skewed power users), whereas Stage 1 above parallelizes across `(userid, date)` and keeps all reducers streaming/stateless.
