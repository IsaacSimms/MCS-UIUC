---
topic: "CS 425 Extended MCQ Practice (Section 1/4, Questions 1–10)"
questions: 10
total_marks: 20
created: 2026-12-13
source: "User-uploaded Section 1/4 Multiple Choice screenshots (Q1–Q10)"
---

# CS 425 — Extended MCQ Practice (Q1–Q10)

> **Format:** Section 1/4 — Multiple Choice (*20 total marks; 2 marks each; select the single best option*). Attempt all 10 questions above the spoiler barrier before checking the answer key and explanations below.

---

## Questions

### Question 1 *(2 marks)*
In the decentralized social network Mastodon, a user's account (e.g., `user@foo.com`) is tied to a specific server. If the server `foo.com` disappears, the account is lost. If the user moves to `bar.com`, their name must change to `user@bar.com`. Which principle of distributed systems does this primarily violate?

- **A.** Heterogeneity
- **B.** Consistency
- **C.** Location Transparency
- **D.** Fault Tolerance

---

### Question 2 *(2 marks)*
Which of the following data structures in a NoSQL or Big Data context is NOT immutable?

- **A.** SSTable
- **B.** Memtable
- **C.** Bloom Filter (for an existing SSTable)
- **D.** Resilient Distributed Dataset (RDD)

---

### Question 3 *(2 marks)*
In a run of Paxos, if a value $V$ was decided (reached consensus) in a previous round by a majority of processes, which statement is true for all future rounds?

- **A.** A different value $V'$ can be decided if a new leader is elected.
- **B.** At least one process in any future quorum will report $V$ to the leader.
- **C.** No value other than $V$ can ever be decided in future rounds.
- **D.** Both options (b) and (c) are true.

---

### Question 4 *(2 marks)*
In a heartbeating protocol, process $P_j$ sends a heartbeat to $P_i$ every 5 seconds. $P_i$ suspects $P_j$ if no heartbeat arrives for 10 seconds. If the heartbeat period is reduced to 2.5 seconds (leaving the timeout at 10s), which of the following occurs?

- **A.** Accuracy is violated.
- **B.** Failure detection time decreases.
- **C.** Network bandwidth usage increases and false positive rate decreases.
- **D.** Completeness is violated.

---

### Question 5 *(2 marks)*
A deadlock prevention strategy requires transactions to lock objects only in strictly decreasing order of their unique integer IDs. Which necessary condition for deadlock does this strategy specifically eliminate?

- **A.** No Preemption
- **B.** Hold and Wait
- **C.** Circular Wait
- **D.** Mutual Exclusion

---

### Question 6 *(2 marks)*
In an NFS setup with a freshness interval $t = 30$ seconds, a client accesses a cached block at time $T$. The block was last validated at $T - 40$ seconds. What is the client's next action?

- **A.** Perform a write-through of the local cache.
- **B.** Use the cached copy immediately without network communication.
- **C.** Send a GETATTR request to the server to check for modifications.
- **D.** Discard the cache and perform a full fetch from the server.

---

### Question 7 *(2 marks)*
Consider two events in a 4-process system. Event $e_1$ has vector timestamp $(20, 14, 18, 22)$ and event $e_2$ has vector timestamp $(22, 14, 18, 20)$. What is the relationship between $e_1$ and $e_2$?

- **A.** $e_1$ and $e_2$ are concurrent.
- **B.** $e_2$ happened before $e_1$.
- **C.** $e_1$ happened before $e_2$.
- **D.** $e_1$ and $e_2$ are the same event.

---

### Question 8 *(2 marks)*
Which of the following statements regarding the MapReduce shuffle phase is TRUE?

- **A.** Map outputs are sorted by key before being transmitted to Reducers.
- **B.** Reduce tasks must wait for all Map tasks to finish before they can begin fetching data.
- **C.** Reduce functions are invoked before the merge-sort of inputs is complete.
- **D.** The shuffle phase involves transmitting data from Reducers to Mappers.

---

### Question 9 *(2 marks)*
In Gnutella, if a peer receives a QueryHit message with a Descriptor ID it has seen before, it should:

- **A.** Store it in the local SSTable.
- **B.** Route it back along the same path as the original Query.
- **C.** Drop the message to prevent loops and redundancy.
- **D.** Flood it to all its neighbors except the sender.

---

### Question 10 *(2 marks)*
A data center consumes 5000 kWh of total energy. 4500 kWh is used directly by IT equipment (servers, networking), while 500 kWh is used for cooling and lighting. What is the Power Usage Effectiveness (PUE)?

- **A.** 10.0
- **B.** 1.11
- **C.** 0.9
- **D.** 1.25

---

<!-- SPOILER BARRIER -->
<br>

---

## Answer Key & Explanations

| Q | Answer | Key Concept |
| :-: | :-: | :--- |
| **1** | **C** | Location Transparency |
| **2** | **B** | Memtable vs. immutable LSM/Spark structures |
| **3** | **D** | Paxos quorum intersection & Safety |
| **4** | **C** | Heartbeat period vs. timeout tradeoff |
| **5** | **C** | Ordered locking breaks Circular Wait |
| **6** | **C** | NFS freshness TTL expired → `GETATTR` revalidation |
| **7** | **A** | Vector clock concurrency (incomparable entries) |
| **8** | **A** | MapReduce local sort before shuffle |
| **9** | **B** | Gnutella `QueryHit` reverse-path routing (vs. `Query` drop) |
| **10** | **B** | $\text{PUE} = \text{Total} / \text{IT} = 5000 / 4500 = 1.11$ |

### Detailed Explanations

1. **Q1 — C (Location Transparency):**
   Location transparency requires that a resource/user name be independent of the physical server hosting it. Requiring a user's handle to change from `user@foo.com` to `user@bar.com` when migrating servers directly exposes physical location in the name.

2. **Q2 — B (Memtable):**
   In Cassandra / LSM-tree storage, incoming writes mutate the in-memory **Memtable**. Once flushed to disk, an **SSTable** is immutable, its associated **Bloom Filter** is immutable, and Spark **RDDs** are immutable by design.

3. **Q3 — D (Both options (b) and (c) are true):**
   By quorum intersection, any future majority quorum overlaps the deciding majority in at least one acceptor, guaranteeing at least one process reports $V$ (option B). Because Phase 2a forces a leader to propose the value with the highest accepted ballot, no value other than $V$ can ever be proposed or decided in future rounds (option C).

4. **Q4 — C (Network bandwidth usage increases and false positive rate decreases):**
   Halving the heartbeat interval from 5 s to 2.5 s doubles message rate (higher bandwidth). With the suspicion timeout unchanged at 10 s, ~4 consecutive heartbeats must now be dropped/delayed instead of ~2 before $P_i$ suspects $P_j$, reducing false positives (improving accuracy). Failure detection time remains governed by the 10 s timeout.

5. **Q5 — C (Circular Wait):**
   Enforcing any strict total ordering on lock acquisition (strictly increasing or strictly decreasing) makes a cycle $T_1 \to T_2 \to \dots \to T_1$ in the wait-for graph impossible (which would imply $id(O_1) > \dots > id(O_1)$), specifically eliminating **Circular Wait**.

6. **Q6 — C (Send a GETATTR request to the server to check for modifications):**
   Freshness condition: $(T - T_c) < t$. Here $T - (T - 40) = 40 \not< 30$, so the entry has expired. Rather than blindly re-fetching the data block, NFS sends `GETATTR` to compare $T_{m,\text{client}}$ with $T_{m,\text{server}}$, re-fetching only if the file changed.

7. **Q7 — A ($e_1$ and $e_2$ are concurrent):**
   Comparing `(20, 14, 18, 22)` and `(22, 14, 18, 20)` elementwise: $20 < 22$ at index 0, but $22 > 20$ at index 3. Neither timestamp is $\le$ the other across all components, so $e_1 \parallel e_2$.

8. **Q8 — A (Map outputs are sorted by key before being transmitted to Reducers):**
   - **A is true:** Mappers partition and sort their local outputs by key before spilling/serving them to Reducers.
   - **B is false:** Reducers begin fetching/copying map outputs as soon as individual map tasks complete (they only wait for all maps to finish before invoking `reduce()`).
   - **C is false:** `reduce()` is invoked only *after* all fetched partitions are merge-sorted by key.
   - **D is false:** Data flows from Mappers to Reducers, not vice versa.

9. **Q9 — B (Route it back along the same path as the original Query):**
   **Classic trap:** Duplicate **`Query`** messages with an already-seen Descriptor ID are *dropped* to prevent flooding loops. A **`QueryHit`** carries the **same Descriptor ID as the original `Query`** so intermediate peers look up that seen Descriptor ID in their routing table and forward the `QueryHit` back along the reverse path toward the querying peer.

10. **Q10 — B (1.11):**
    $$\text{PUE} = \frac{\text{Total Facility Energy}}{\text{IT Equipment Energy}} = \frac{5000\text{ kWh}}{4500\text{ kWh}} = \frac{10}{9} \approx 1.11$$
    *(PUE is always $\ge 1.0$; `0.9` is the inverted ratio trap.)*
