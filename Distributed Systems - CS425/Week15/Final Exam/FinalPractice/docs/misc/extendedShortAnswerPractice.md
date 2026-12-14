---
topic: "CS 425 Extended Fill-in-the-Blanks & Short Answer Practice (Sections 2/4 & 3/4, Questions 11–30)"
questions: 20
total_marks: 50
created: 2026-12-13
source: "User-uploaded Section 2/4 (Q11–Q20) and Section 3/4 (Q21–Q30) screenshots"
---

# CS 425 — Extended Fill-in-the-Blanks & Short Answer Practice (Q11–Q30)

> **Format:**
> - **Section 2/4 — Fill in the Blanks** (Q11–Q20, 2 marks each, 20 marks total)
> - **Section 3/4 — Short Answer** (Q21–Q30, 3 marks each, 30 marks total — answer concisely in 1–3 sentences)
>
> Attempt all 20 questions above the spoiler barrier before checking the answer key below.

---

## Section 2 / 4 — Fill in the Blanks *(20 total marks)*

**Question 11** *(2 marks)*
In the FLP impossibility proof, a state from which both decision values (0 and 1) are still reachable is known as a `_______________` state.

**Question 12** *(2 marks)*
A Bloom filter can produce `_______________` results but will never produce false negatives.

**Question 13** *(2 marks)*
According to the CAP theorem, in the presence of a network partition, a system must choose between Availability and `_______________`.

**Question 14** *(2 marks)*
In the SWIM failure detector, if a process does not receive an ack for a direct ping, it uses `_______________` pings to improve accuracy.

**Question 15** *(2 marks)*
In HDFS, the central server that manages file system metadata and block mapping is called the `_______________`.

**Question 16** *(2 marks)*
In a Chord DHT with an $m$-bit identifier space, each node maintains a finger table with at most `_______________` entries.

**Question 17** *(2 marks)*
In Maekawa's algorithm, the optimal size of a voting set for $N$ processes is approximately the `_______________` of $N$.

**Question 18** *(2 marks)*
In the Chandy–Lamport algorithm, a process that has already snapshotted its state and receives a marker on a channel will record the state of that channel as the set of messages received `_______________` the marker.

**Question 19** *(2 marks)*
To maintain strong consistency in a Cassandra cluster of $N$ replicas with read quorum $R$ and write quorum $W$, the condition $R + W >$ `_______________` must hold.

**Question 20** *(2 marks)*
The BitTorrent policy that encourages peers to download blocks that are least common in the neighborhood is known as `_______________`.

---

## Section 3 / 4 — Short Answer *(30 total marks)*

*Answer concisely in 1–3 sentences. Each question is worth 3 marks.*

**Question 21** *(3 marks)*
Explain the relationship between Causal Ordering and Total Ordering in multicast. Does one imply the other?

**Question 22** *(3 marks)*
Why do standard Bloom filters not support the deletion of items? Suggest a modification that would allow deletion.

**Question 23** *(3 marks)*
Briefly compare the consistency semantics of NFS and AFS regarding when updates by one client become visible to other clients.

**Question 24** *(3 marks)*
What is the primary difference between the Hadoop Capacity Scheduler and the Hadoop Fair Scheduler when a high-priority task needs a container currently held by a low-priority task?

**Question 25** *(3 marks)*
How does Spark's lineage-based fault tolerance differ from traditional checkpoint-based recovery?

**Question 26** *(3 marks)*
Does the FLP impossibility result apply to synchronous distributed systems? Explain why or why not.

**Question 27** *(3 marks)*
In a Chord system with $N$ nodes, what is the average message complexity for a lookup, and why is it logarithmic?

**Question 28** *(3 marks)*
Prove or explain why no two distinct events in a distributed system run can have identical vector timestamps.

**Question 29** *(3 marks)*
Describe a scenario where the Maekawa algorithm might deadlock and how it can be resolved.

**Question 30** *(3 marks)*
In 2-Phase Commit (2PC), if a participant has voted 'Yes' but has not yet received a 'Commit' or 'Abort' from the coordinator, can it unilaterally decide to abort? Why or why not?

---

<!-- SPOILER BARRIER -->
<br>

---

## Answer Key & Worked Solutions

### Section 2 / 4 — Fill in the Blanks (Q11–Q20)

| Q | Answer | Quick Note |
| :-: | :--- | :--- |
| **11** | **bivalent** | Contrast with *univalent* (0-valent or 1-valent), where only one decision value remains reachable. |
| **12** | **false positive** | Hash collisions can make all $k$ bits `1` for an absent key, but an inserted key's bits are never cleared. |
| **13** | **Consistency** | Specifically linearizability / strong consistency (CP vs. AP under a partition). |
| **14** | **indirect** *(or **ping-req**)* | Target is probed through $k$ randomly chosen peers to rule out a transient direct-link issue. |
| **15** | **NameNode** | DataNodes store the actual file blocks. |
| **16** | **$m$** | One finger for each distance $2^0, 2^1, \dots, 2^{m-1}$. |
| **17** | **square root** ($\sqrt{N}$) | Achieved via grid / projective-plane voting sets, giving $O(\sqrt{N})$ message complexity per CS entry. |
| **18** | **before** *(specifically: after taking its own local snapshot and **before** receiving)* | Channel recording starts when the process records its own state and stops when the marker arrives on that channel. |
| **19** | **$N$** | Guarantees every read quorum intersects every write quorum in at least one up-to-date replica (and $W > N/2$ for write–write overlap). |
| **20** | **local rarest first** *(or **rarest first**)* | Prevents rare pieces from disappearing if a seed leaves and maximizes piece diversity across the swarm. |

---

### Section 3 / 4 — Short Answer (Q21–Q30)

#### Question 21 — Causal Ordering vs. Total Ordering
**Neither implies the other** — they are independent guarantees:
- **Total $\nRightarrow$ Causal:** Every process can deliver messages in the exact same global order $(m_2, m_1)$ even if $m_1 \to m_2$ causally (e.g., a sequencer receives $m_2$ first and assigns it a lower sequence number).
- **Causal $\nRightarrow$ Total:** Two concurrent multicasts ($m_1 \parallel m_2$) have no causal order between them, so one process may deliver $(m_1, m_2)$ while another delivers $(m_2, m_1)$ without violating Causal Ordering, breaking Total Ordering.
*(Note: Causal Ordering does imply FIFO Ordering.)*

#### Question 22 — Bloom Filter Deletion
- **Why deletion is unsupported:** Multiple elements can hash to the same bit position in the bit array. Setting a bit back to `0` to delete one key can unset a bit shared by another inserted key, introducing **false negatives** and violating the Bloom filter's core guarantee.
- **Modification:** Use a **Counting Bloom Filter**, replacing each single bit with a small multi-bit counter that is incremented on insert and decremented on delete (membership holds if all $k$ counters are $> 0$).

#### Question 23 — NFS vs. AFS Consistency Semantics
- **NFS (NFSv3):** Uses client-side block caching with **time-based freshness validation** (`(T - T_c) < t`) and periodic/on-close write flushing. Other clients see updates only after the writer flushes to the server and their own cached blocks expire and revalidate via `GETATTR` (bounded-staleness / weak consistency).
- **AFS:** Uses **whole-file caching** with **server callbacks** and **session (close-to-open) semantics**. Updates are written back to the server only on `close()`, which triggers callback breaks to other caching clients so any *subsequent* `open()` fetches the updated file (clients with the file already open continue reading the old copy).

#### Question 24 — Hadoop Capacity Scheduler vs. Fair Scheduler
- **Capacity Scheduler does NOT preempt** running containers: it waits for low-priority tasks borrowing idle capacity to finish naturally before reassigning freed containers (no wasted work, slower reclamation).
- **Fair Scheduler DOES preempt**: when a pool/job is below its fair/minimum share past its timeout, it kills the **most recently started** low-priority containers to reclaim slots immediately (safe because Map/Reduce tasks are idempotent).

#### Question 25 — Spark Lineage vs. Traditional Checkpointing
- **Traditional checkpointing** periodically writes full partition/application state to persistent storage (e.g., HDFS), incurring continuous disk and replication overhead during normal execution and rolling back workers to the last checkpoint on failure.
- **Spark's lineage** records only the lightweight DAG of deterministic coarse-grained transformations that built each immutable RDD (near-zero normal-case overhead), and upon node failure **recomputes only the lost partitions in parallel** across surviving nodes.

#### Question 26 — FLP Impossibility in Synchronous Systems
**No**, FLP does **not** apply to synchronous systems. FLP relies on asynchrony (unbounded message delays and arbitrary process speeds), which makes it impossible to distinguish a crashed process from a merely slow one. In a synchronous system, known upper bounds on message delay and processing time allow timeouts to implement **perfect failure detection**, enabling deterministic consensus protocols (e.g., $(f+1)$-round consensus) to terminate.

#### Question 27 — Chord Lookup Complexity
- **Average message complexity:** **$O(\log N)$** hops (specifically $\frac{1}{2}\log_2 N$ on average; at most $\log_2 N$ hops).
- **Why logarithmic:** Each node's finger table stores shortcuts at exponentially spaced distances $2^0, 2^1, \dots, 2^{m-1}$ around the ring. Greedy forwarding to the closest preceding finger **at least halves the remaining clockwise distance** to the target key at each hop, yielding binary-search-like $O(\log N)$ scaling.

#### Question 28 — Uniqueness of Vector Timestamps
Consider any two distinct events $e_1$ (at $P_i$) and $e_2$ (at $P_j$):
1. **Same process ($i = j$):** Every event at $P_i$ strictly increments $V_i[i]$ by 1, so the later event has a strictly larger $i$-th component ($V(e_1)[i] \neq V(e_2)[i]$).
2. **Different processes ($i \neq j$):** Suppose for contradiction $V(e_1) = V(e_2)$. Since $V(e_2)[i] = V(e_1)[i] \ge 1$ and only $P_i$ can increment index $i$, a causal chain must reach $e_2$ from $e_1$ (or after $e_1$), so $e_1 \to e_2$. Symmetrically, $V(e_1)[j] = V(e_2)[j]$ implies $e_2 \to e_1$. This forms a causal cycle $e_1 \to e_2 \to e_1$ (and contradicts strict monotonicity along causal paths: $e_1 \to e_2 \implies V(e_1)[j] < V(e_2)[j]$). Hence $V(e_1) \neq V(e_2)$.

#### Question 29 — Maekawa Deadlock Scenario & Resolution
- **Deadlock scenario:** In basic Maekawa, voters grant votes on a first-come-first-served basis without yielding. Suppose $P_1, P_2, P_3$ have overlapping voting sets $V_1=\{P_1,P_2\}$, $V_2=\{P_2,P_3\}$, $V_3=\{P_3,P_1\}$ and all three request CS simultaneously: each grants its vote to itself while its request to the next process is queued, creating a circular wait ($P_1 \to P_2 \to P_3 \to P_1$) where none can gather a full voting set.
- **Resolution:** Timestamp requests with Lamport clocks `(TS, PID)` and add `FAILED`, `INQUIRE`, and `RELINQUISH` messages: a voter receiving a higher-priority (smaller-timestamp) request sends `INQUIRE` to its current vote holder, which replies `RELINQUISH` to yield its vote if it has received `FAILED` (cannot enter CS), breaking the cycle. *(Acquiring voting-set votes sequentially in a strict global ID order also eliminates circular wait.)*

#### Question 30 — 2PC Participant Blocking After Voting `Yes`
**No**, it cannot unilaterally abort — it must **block** until it learns the outcome from the coordinator (or via a termination protocol with other participants). By voting `Yes`, the participant entered the *Prepared/Uncertain* state and guaranteed its ability to commit; if all other participants also voted `Yes`, the coordinator may have already logged `Commit` and informed another participant before crashing or partitioning. Unilaterally aborting would risk one participant aborting while another commits, **violating Atomicity (Agreement)**.
