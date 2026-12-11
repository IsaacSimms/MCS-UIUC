---
topic: "Week 11: Stream Processing (Storm), Distributed Graph Processing (Pregel/BSP), Structure of Networks & Cluster Scheduling"
weeks: [11]
exam_weight_tier: primary-conceptual (post-midterm)
researched: 2026-12-11
reconciled: 2026-12-11
confidence: high
sources:
  - "Local: Week11/Gen/cs425-w11-streams-graphs-networks-scheduling.md"
  - "Local: Week11/Lesson 1 Stream Processing/Lec1StreamProcessingInStorm.md"
  - "Local: Week11/Lesson 2 Distributed Graph Processing/Lec1DistributedGraphProcessing.md"
  - "Local: Week11/Lesson 3 Structure of Networks/Lec1StructOfNetworks.md"
  - "Local: Week11/Lesson 4 Scheduling/Lec1SingleProcessorScheduling.md"
  - "Local: Week11/Lesson 4 Scheduling/Lec2HadoopScheduling.md"
  - "Local: Week12/Homework4/Instructions.md & Research_and_Example_Answers.md (Problems 7 & 9)"
  - "Apache Storm Docs: Concepts & Guaranteeing Message Processing"
  - "Malewicz et al., 'Pregel: A System for Large-Scale Graph Processing,' SIGMOD 2010"
  - "Gonzalez et al., 'PowerGraph: Distributed Graph-Parallel Computation on Natural Graphs,' OSDI 2012"
  - "Hoque & Gupta, 'LFGraph: Simpler is Better for Distributed Graph Analytics,' TRIOS 2013"
  - "Watts & Strogatz, 'Collective Dynamics of Small-World Networks,' Nature 1998"
  - "Barabási & Albert, 'Emergence of Scaling in Random Networks,' Science 1999"
  - "Zaharia et al., 'Delay Scheduling: A Simple Technique for Achieving Locality and Fairness in Cluster Scheduling,' EuroSys 2010"
  - "Ghodsi et al., 'Dominant Resource Fairness: Fair Allocation of Multiple Resource Types,' NSDI 2011"
  - "Zaharia et al., 'Discretized Streams: Fault-Tolerant Streaming Computation at Scale,' SOSP 2013 / UC Berkeley EECS-2012-259"
---

# Week 11 High-Yield Study Guide: Streams, Graphs, Networks & Scheduling

> **Big-Picture Theme:** MapReduce is built for finite batch jobs on flat files. Week 11 covers four post-midterm pillars that go beyond MapReduce: **(1) unbounded low-latency streams** (Storm), **(2) iterative graph analytics** (Pregel/BSP, PowerGraph, LFGraph), **(3) real-world network topology & resilience** (Small-World & Power-Law), and **(4) single-node & multi-tenant cluster scheduling** (FIFO/STF/STCF/RR/MLFQ, Capacity, Fair + Delay Scheduling, DRF, Speculative Execution).

---

## Exam ROI & Quick-Reference Matrix

| Pillar | Core Abstractions | Must-Know Formulas / Rules | #1 Exam Trap |
| :--- | :--- | :--- | :--- |
| **Stream Processing (Apache Storm)** | Spout, Bolt, Tuple, Stream, Topology, Nimbus, Supervisor, ZooKeeper, Acker | `ack_val` $= \bigoplus \text{ID}_{\text{created}} \oplus \bigoplus \text{ID}_{\text{acked}} = 0$ ($\approx 20\text{ B}$/root tuple); default timeout `30s` | Storm gives **at-least-once** (NOT exactly-once — need Trident); **Shuffle** breaks stateful counting (need **Fields**) |
| **Distributed Graphs (Pregel / BSP)** | Think like a vertex, GAS, Supersteps, Barrier, Combiner, Aggregator, Vertex-cut vs Edge-cut | Halt iff **all vertices inactive AND 0 messages in flight**; default partition `hash(ID) mod N` | Messages sent in superstep $S$ arrive in **$S+1$** (never $S$); Combiners are **off by default** and require **commutative + associative** ops |
| **Structure of Networks** | Clustering Coeff $C$, Avg Path Length $L$, Ring Lattice, Erdős–Rényi, Watts–Strogatz, Barabási–Albert | Lattice: $C \to \frac{3}{4},\; L \approx \frac{N}{2k}$; ER: $C \approx \frac{k}{N},\; L \approx \frac{\ln N}{\ln k}$; Power-Law: $P(k) \propto k^{-\alpha}$ | **Small-World $\neq$ Power-Law** (independent properties!); power-law graphs survive **random** failures but collapse under **targeted hub** attacks |
| **Scheduling (OS & Hadoop/DRF)** | FIFO, SJF/STF, STCF, RR, MLFQ; Capacity, Fair + Delay Scheduling, DRF, Speculative Execution | Turnaround $= T_{\text{comp}} - T_{\text{arr}}$; Response $= T_{\text{first}} - T_{\text{arr}}$; DRF: equalize $s_i = \max_r \frac{u_{i,r}}{C_r}$ | **Capacity** does **NOT** preempt; **Fair** **DOES** preempt (kills newest tasks); DRF equalizes **dominant shares**, NOT raw CPU/RAM |

---

## Section 1: Stream Processing (Apache Storm)

### Why Not MapReduce?
MapReduce is a **batch** engine: it reads finite datasets from disk (HDFS), runs to completion, and writes results back to disk. It cannot serve **unbounded, continuously arriving streams** requiring **sub-second latency** (trending topics, fraud/intrusion detection, real-time site analytics) ([Lec1StreamProcessingInStorm.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Lesson%201%20Stream%20Processing/Lec1StreamProcessingInStorm.md#L6-L9); [cs425-w11](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Gen/cs425-w11-streams-graphs-networks-scheduling.md#L7)).

### Core Abstractions & Cluster Architecture
* **Tuple:** Ordered list of named values, e.g., `(username, tweet)` or `(URL, IP, timestamp)`.
* **Stream:** Unbounded sequence of tuples.
* **Spout:** Source of streams (reads from Kafka/queues, DBs, crawlers) and emits root tuples.
* **Bolt:** Processing stage that consumes input stream(s), runs user logic (filter, aggregate, join, transform), and emits output stream(s).
* **Topology:** Directed graph of spouts and bolts (typically a DAG, though **cycles are allowed** if needed; runs indefinitely until killed) ([Apache Storm Concepts](https://storm.apache.org/releases/current/Concepts.html)).
  * *HW4 P9a link:* Storm topologies and Deep Neural Nets (TensorFlow/PyTorch) are both **directed dataflow graphs** of operators (bolts vs layers) passing structured data (tuples vs tensors), scaled via operator replication and pipelining ([Homework4 Research](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Research_and_Example_Answers.md#L232-L234)).

| Component | Role & Statefulness | Failure Behavior |
| :--- | :--- | :--- |
| **Nimbus** (Leader/Master) | Distributes code, assigns tasks to worker nodes, monitors failures | **Fail-fast & stateless** — cluster state lives in ZooKeeper; restarting Nimbus doesn't kill running topologies |
| **Supervisor** (Worker daemon) | Runs on each worker machine; listens to Nimbus and starts/stops worker JVM processes | **Fail-fast & stateless** — restarts cleanly from ZooKeeper state |
| **Worker $\to$ Executor $\to$ Task** | Worker = JVM process; Executor = thread inside a worker; Task = actual spout/bolt instance executing tuples | Nimbus reassigns failed worker's tasks to healthy Supervisors |
| **ZooKeeper** | Coordinates Nimbus and Supervisors; stores all cluster metadata/assignments | Replicated ensemble (ZAB — ZooKeeper Atomic Broadcast, not Paxos) (corrected 2026-12-11: was Paxos/ZAB; source T2, Apache ZooKeeper / CS 425 FinalQuizNotes Q10, Week13/Gen/FinalQuizNotes.md#L85-L91); single source of truth |

### Stream Groupings (How Parallel Bolt Tasks Receive Tuples)
Parallelizing a bolt runs multiple **tasks**; a **stream grouping** defines how each emitted tuple is routed to downstream tasks:

| Grouping | Routing Rule | Primary Use Case | Gotcha |
| :--- | :--- | :--- | :--- |
| **Shuffle** | Random / uniform round-robin across downstream tasks | Stateless ops (parsing, filtering) needing even load balance | **Breaks stateful aggregation** (e.g., word count scatters `"the"` across tasks) |
| **Fields** | Hash-partitioned by specified field subset (`hash(key) mod T`) | Stateful ops (word count, per-user windowing, stream joins by key) | Susceptible to **hot-key skew** (Zipfian keys overload one task) |
| **All** | Broadcasts every tuple to **every** downstream task | Small control/signal streams, broadcast joins | High network & CPU fan-out ($O(T)$ duplication) |
| **Global** | Routes **every** tuple to a single task (lowest task ID) | Global counters, single-point aggregation | Severe scalability bottleneck (no parallelism) |
| **Direct** | Producer explicitly specifies the exact target task ID (`emitDirect`) | Custom routing logic | Requires explicit task-ID tracking by upstream emitter |

### Fault Tolerance & The 64-Bit XOR Tuple-Tree Acking Algorithm
Every tuple emitted by a Spout roots a **tuple tree (DAG)** of descendant tuples emitted by downstream bolts. A root tuple **fails** if its entire tree is not completed within `TOPOLOGY_MESSAGE_TIMEOUT_SECS` (default **30 s**), or if any bolt explicitly calls `fail()`, triggering the Spout to **replay** the root tuple ([Storm Guaranteeing Message Processing](https://storm.apache.org/releases/current/Guaranteeing-message-processing.html); [cs425-w11](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Gen/cs425-w11-streams-graphs-networks-scheduling.md#L13-L15)).

* **`OutputCollector` API:**
  * `emit(inputTuple, newValues)` — **anchors** the child tuple to one or more input tuples (linking it into the root's tree; multi-anchoring links a child to multiple roots so failure replays all linked roots).
  * `ack(inputTuple)` — notifies the acker that this bolt finished processing `inputTuple`.
  * `fail(inputTuple)` — immediately fails the root tuple (faster replay than waiting 30 s for timeout).
  * **Memory-leak trap:** Every pending tuple occupies memory until acked or failed; forgetting `ack`/`fail` leaks memory!

#### Exact XOR Bit-Tracking Mechanism
Storing an explicit DAG per root tuple would explode memory. Instead, Storm uses dedicated **Acker tasks** (selected via `hash(root_id) mod num_ackers`) storing **constant state ($\approx 20\text{ bytes}$)** per root tuple:
$$\text{Root-Tuple-ID} \longmapsto \langle \text{Spout-Task-ID},\; \text{ack\_val (64-bit int)} \rangle$$

1. **Random 64-bit IDs:** Every tuple edge (root emit and every anchored child emit) gets a fresh random 64-bit ID.
2. **Initialize at Spout:** Spout emits root tuple $T_0$ and sends $T_0$ to the acker $\implies \text{ack\_val} \leftarrow 0 \oplus T_0 = T_0$.
3. **Bolt Emit + Ack:** When a bolt finishes input $T_{\text{in}}$ after emitting anchored children $C_1, C_2, \dots, C_k$, it sends $(T_{\text{in}} \oplus C_1 \oplus \dots \oplus C_k)$ to the acker, which XORs it into `ack_val`.
4. **Leaf Bolt Ack:** A terminal bolt (emits nothing) simply sends $T_{\text{in}}$ to the acker.
5. **Completion Criterion:** Because XOR is **commutative**, **associative**, and **self-inverse** ($x \oplus x = 0$), every tuple ID is XORed **exactly twice** (once on creation, once on ack) regardless of message arrival order:
   $$\text{ack\_val} = 0 \iff \text{entire tuple tree is completely processed!}$$
   When `ack_val == 0`, the acker sends a completion message to `Spout-Task-ID`. *(Probability of accidental 64-bit collision to 0: at 10,000 acks/s, $\sim 50\text{ million years}$.)*

#### Worked Micro-Trace (3-Tuple Tree)
Spout emits $T_0$ (`0xA1`) $\to$ Bolt 1 emits anchored $C_1$ (`0xB2`), $C_2$ (`0xC3`) and acks $T_0$ $\to$ Bolt 2 acks $C_1$ $\to$ Bolt 3 acks $C_2$:
1. Spout registers $T_0$: `ack_val = 0xA1`
2. Bolt 1 acks $T_0$ with children $C_1, C_2$: `ack_val = 0xA1 XOR (0xA1 XOR 0xB2 XOR 0xC3) = 0xB2 XOR 0xC3`
3. Bolt 2 acks $C_1$: `ack_val = (0xB2 XOR 0xC3) XOR 0xB2 = 0xC3`
4. Bolt 3 acks $C_2$: `ack_val = 0xC3 XOR 0xC3 = 0` $\implies$ **Acker notifies Spout: DONE!**

*(Notice: even if step 3 arrives at the acker **before** step 2, commutativity yields `0xA1 XOR 0xB2` $\neq 0$, then step 2 yields `0xC3`, then step 4 yields `0`!)*

#### Delivery Semantics & Alternatives

| System / Mode | Guarantee | How It Works | Tradeoff |
| :--- | :--- | :--- | :--- |
| **Storm (unanchored / 0 ackers)** | **At-most-once** | Fire-and-forget; no replays | Lowest overhead, silent data loss on failure |
| **Storm (default anchored + ackers)** | **At-least-once** | XOR acking + timeout replay from Spout | Sub-second per-tuple latency; **bolts must handle duplicates** (idempotency) |
| **Storm Trident** | **Exactly-once** | Groups tuples into ordered **micro-batches** with transactional state IDs | Higher latency, stateful DB/store coordination required |
| **Spark Streaming (D-Streams)** | **Exactly-once** | Discretizes stream into short batches ($0.5\text{–}2\text{ s}$) of deterministic **RDDs**; recovers lost partitions in parallel via **lineage** ([Zaharia et al., EECS-2012-259](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2012/EECS-2012-259.pdf)) | Batch-interval latency instead of per-tuple, but parallel recovery + speculative execution for stragglers |
| **Twitter Heron** | **At-least-once** (w/ backpressure) | Replaces Storm's acker-choking overload with **backpressure** (congested downstream tells upstream to slow down) | Predictable latency under bursty load |

---

## Section 2: Distributed Graph Processing (Pregel & BSP)

### Why MapReduce Fails on Iterative Graph Algorithms
Algorithms like PageRank, Shortest Paths, and Connected Components require dozens/hundreds of iterations. In MapReduce:
1. **No persistent memory across iterations:** Every iteration must serialize and write the **entire static graph structure** + vertex values to HDFS (disk + 3x replication) and reload it in the next stage.
2. **Massive network shuffle:** Every vertex and its adjacency list must be re-shuffled over the network on every single iteration ([cs425-w11](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Gen/cs425-w11-streams-graphs-networks-scheduling.md#L23)).

### Pregel & Bulk Synchronous Parallel (BSP)
Google's **Pregel** ([Malewicz et al., SIGMOD 2010](https://dl.acm.org/doi/10.1145/1807167.1807184)) adopts Valiant's **Bulk Synchronous Parallel (BSP)** model with the **"Think Like a Vertex"** abstraction (also framed as **Gather–Apply–Scatter / GAS**):

1. **Supersteps ($S = 0, 1, 2, \dots$):** In superstep $S$, every **active** vertex executes user-defined `Compute(messages)`:
   * **Gather:** Reads messages sent to it during superstep $S - 1$ (unordered, guaranteed delivered **once**, no duplicates).
   * **Apply:** Updates its own vertex value (and optionally edge values or topology).
   * **Scatter:** Sends messages along outgoing edges (or to any known vertex ID) — these messages are buffered and **delivered only at the start of superstep $S + 1$** (never in $S$!).
2. **Global Barrier:** No worker may start superstep $S + 1$ until **all** workers finish superstep $S$ and all messages are delivered.
   * *BSP tradeoff:* Eliminates data races and deadlocks, but **stragglers** slow down the entire cluster at every barrier.

#### Vertex State Machine & Termination Rule
```text
           [Start: Superstep 0]
                    │
                    ▼
              ┌───────────┐
   Message    │  ACTIVE   │ ──▶ calls VoteToHalt()
   arrives ──▶│           │ ──────────────────────┐
   in S+1     └───────────┘                       ▼
                    ▲                       ┌───────────┐
                    └───────────────────────│ INACTIVE  │
                                            └───────────┘
```
* **Algorithm terminates** at the end of a superstep **iff BOTH hold**:
  1. **Every vertex is `Inactive`** (has called `VoteToHalt()`), **AND**
  2. **Zero messages are in transit** for the next superstep.

*(If even one message is in flight to an `Inactive` vertex, that vertex wakes up in $S+1$ and computation continues!)*

### Key Pregel Optimizations & Graph Partitioning

* **Combiners:** Local worker-side reduction that merges multiple messages targeting the **same destination vertex** into a single message before sending across the network (e.g., `min()` for SSSP, `sum()` for PageRank).
  * **Exam Rules:** **Off by default**; **safe ONLY if the operation is commutative AND associative** (Pregel gives zero guarantees on grouping or order of combination).
* **Aggregators:** Global communication/reduction mechanism. Each vertex provides a value in superstep $S$; Pregel reduces all values (sum, min, max, OR) and makes the **global result available to all vertices in superstep $S+1$** (ideal for global convergence checks, e.g., max PageRank delta $< \epsilon$, or dangling-node mass).
* **Topology Mutations:** Vertices can request vertex/edge additions or removals during a superstep; conflicts are resolved deterministically with **removals executed before additions** (edge removal $\to$ vertex removal $\to$ vertex addition $\to$ edge addition).

#### Partitioning & Systems Comparison: Pregel vs PowerGraph vs LFGraph

| System | Partitioning Strategy | How It Handles Power-Law Graphs & Communication | Tradeoff |
| :--- | :--- | :--- | :--- |
| **Pregel** (Google, SIGMOD 2010) | **Edge-cut:** Assigns vertices via `hash(ID) mod N` (custom range/locality override optional) | High-degree hubs live on 1 worker $\implies$ severe compute/network hot-spots on natural power-law graphs | Simple, balanced vertex count, but poor load balance on skewed graphs; locality partitioning often costs more up front than it saves |
| **PowerGraph / GraphLab** (CMU, OSDI 2012) | **Vertex-cut:** Assigns **edges** evenly across workers; splits high-degree vertices into **1 Master + $k$ Mirrors** | Parallelizes GAS across mirrors: mirrors run local Gather $\to$ send partial sums to Master $\to$ Master runs Apply & syncs Mirrors $\to$ mirrors run Scatter ([Gonzalez et al., OSDI 2012](https://www.usenix.org/conference/osdi12/technical-sessions/presentation/gonzalez)) | Dramatically cuts communication & balances load on power-law graphs; higher partitioning & mirror-sync complexity |
| **LFGraph** (UIUC — Hoque & Gupta, TRIOS 2013) | **Cheap hash-based** vertex partitioning (explicitly avoids expensive up-front partitioning!) | **Lightweight Publish-Subscribe (fetch-once):** Preprocessing builds in-neighbor Subscribe/Publish lists so each server fetches each remote vertex's value **at most once** per iteration; lock-free Real/Shadow value stores | Beats complex partitioners by skipping preprocessing overhead and eliminating duplicate push messages |

### Pregel Fault Tolerance
* **Failure Detection:** Master sends periodic **pings** to workers; if a worker misses a heartbeat interval (or worker fails to hear from master), it is marked failed.
* **Checkpointing (Default Recovery):** Master periodically instructs all workers to persist partition state (vertex values, edge values, incoming messages) to distributed storage (GFS/BigTable) at the **start of a superstep** (frequency tuned via MTTF model).
  * On worker failure, Master reassigns lost partitions and **rolls back ALL workers** to the latest complete checkpoint superstep $S_{\text{ckpt}}$.
* **Confined Recovery (Optimization):** If workers also log **outgoing messages** during graph loading and supersteps, only the **lost partitions** need to roll back and recompute (healthy workers replay their logged outgoing messages to the recovering partitions) (corrected 2026-12-11: was "during checkpointed supersteps" and "replaying logged incoming messages from healthy workers"; source T1, Malewicz et al., Pregel SIGMOD 2010 §4.2, https://dl.acm.org/doi/10.1145/1807167.1807184), provided `Compute()` is **deterministic** ([Pregel §4.2](https://dl.acm.org/doi/10.1145/1807167.1807184)).
* *Scale benchmarks from lecture:* SSSP on a 1B-vertex binary tree: **180 s** (50 workers) $\to$ **20 s** (800 workers); 50B-vertex graph: **~700 s (~12 min)** on 800 workers ([cs425-w11](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Gen/cs425-w11-streams-graphs-networks-scheduling.md#L29)).

### Worked Micro-Trace: Single-Source Shortest Path (SSSP) in Pregel
**Graph:** Directed weighted graph with source $A$: $A \xrightarrow{2} B$, $A \xrightarrow{5} C$, $B \xrightarrow{1} C$, $C \xrightarrow{4} D$. Initial distances: $d(v) = \infty\;\forall v$.

| Superstep | Active Vertices | Incoming Messages | Updated $d(v)$ | Outgoing Messages (for $S+1$) | Post-Step State |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **S0** | $A, B, C, D$ (all start active) | None | $A: 0$ (source); $B, C, D: \infty$ | $A \to B(2),\; A \to C(5)$ | All call `VoteToHalt()` $\to$ all Inactive, **2 msgs in flight** |
| **S1** | $B, C$ (woken by msgs) | $B \leftarrow [2]$; $C \leftarrow [5]$ | $B: 2$; $C: 5$ | $B \to C(2+1=3)$; $C \to D(5+4=9)$ | $B, C$ halt $\to$ all Inactive, **2 msgs in flight** |
| **S2** | $C, D$ (woken by msgs) | $C \leftarrow [3]$; $D \leftarrow [9]$ | $C: \min(5,3)=3$ (improved!); $D: 9$ | $C \to D(3+4=7)$; $D$ has no out-edges | $C, D$ halt $\to$ all Inactive, **1 msg in flight** |
| **S3** | $D$ (woken by msg) | $D \leftarrow [7]$ | $D: \min(9,7)=7$ | None | $D$ halts $\to$ **ALL Inactive & 0 msgs $\implies$ TERMINATE!** |

*(Final result: $A=0, B=2, C=3, D=7$. If a combiner runs `min()` on incoming messages per destination, network traffic drops dramatically when multiple paths hit the same vertex in the same superstep.)*

#### Quick PageRank Update Formula (Pregel)
In superstep $S$, each vertex $v$:
* **Gather:** Sums incoming rank shares $s = \sum_{u \to v} m_u$.
* **Apply:** Updates $PR(v) = \frac{1-d}{N} + d \cdot s$ (damping $d = 0.85$).
* **Scatter & Stop:** Sends $PR(v) / \text{outdeg}(v)$ to each out-neighbor until $S = 30$ (or an aggregator confirms max delta $< \epsilon$).

---

## Section 3: Structure of Networks

> Note: "Networks" here means **graph topology** (social graphs, WWW, P2P overlays, power grids), NOT TCP/IP networking.

### Core Graph Metrics
1. **Degree $k_i$ & Degree Distribution $P(k)$:** $k_i$ = number of neighbors of vertex $i$; $P(k)$ = fraction/probability of vertices with degree $k$.
   * **Tail:** Right side of $P(k)$ (large $k$). *Light tail* = exponential drop-off (no hubs); *heavy tail* = polynomial drop-off (hubs exist).
2. **Average (Characteristic) Path Length $L$:** Mean shortest-path hop count over all pairs of vertices $(u, v)$:
   $$L = \frac{1}{\binom{N}{2}} \sum_{u < v} d(u, v)$$
3. **Clustering Coefficient $C$:** Measures "cliquishness" — the probability that two neighbors $A, B$ of node $C$ are themselves connected:
   $$C = P(A\text{--}B \text{ edge} \mid A\text{--}C \text{ edge} \land C\text{--}B \text{ edge}), \qquad C_i = \frac{2 e_i}{k_i(k_i - 1)}$$
   where $e_i$ is the number of edges among node $i$'s $k_i$ neighbors (out of $\binom{k_i}{2}$ possible pairs). Global $C = \frac{1}{N} \sum_i C_i$.

### Network Models Comparison Matrix

| Model | Construction | Clustering $C$ | Avg Path Length $L$ | Degree Distribution $P(k)$ | Real-World Examples |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Regular Ring Lattice** ($\beta = 0$) | $N$ nodes on a ring, each connected to $k$ nearest neighbors ($k/2$ each side) | **High:** $C(0) = \frac{3(k-2)}{4(k-1)} \to \frac{3}{4}$ | **High (Linear):** $L(0) \approx \frac{N}{2k}$ | **Delta spike** (every node has exact degree $k$) | 1D/2D grids, structured meshes |
| **Random Graph / Erdős–Rényi** $G(N, p)$ ($\beta = 1$) | Connect each pair independently w.p. $p$ (or rewire all edges randomly) | **Low:** $C(1) \approx \frac{k}{N} \ll 1$ | **Low (Log):** $L(1) \approx \frac{\ln N}{\ln k}$ | **Binomial / Poisson** $\frac{\lambda^k e^{-\lambda}}{k!}$ (**light tail**, no hubs) | Theoretical baseline |
| **Small-World (Watts–Strogatz, 1998)** ($0 < \beta \ll 1$) | Start with ring lattice; randomly rewire each edge w.p. $\beta$ (creating few long-range shortcuts) | **High** ($\approx C(0)$; local triangles survive small $\beta$) | **Low** ($\approx \frac{\ln N}{\ln k}$; a few shortcuts collapse $L$!) | **Peaked / light-tailed** (narrow around $k$; **NOT power-law!**) | Co-author graphs, neural networks (*C. elegans*), power grids |
| **Scale-Free / Power-Law (Barabási–Albert, 1999)** | **Incremental growth** + **Preferential Attachment** ("rich get richer"): new node links to $v_i$ w.p. $\Pi(v_i) = \frac{k_i}{\sum_j k_j}$ | Varies (often moderate/high in real graphs, low in pure BA) | Very short ($O(\ln \ln N)$ for $2 < \alpha < 3$; $O(\frac{\ln N}{\ln \ln N})$ at $\alpha = 3$ for pure BA) (corrected 2026-12-11: was "$O(\frac{\ln N}{\ln \ln N})$ for $2 < \alpha < 3$"; source T1, Cohen & Havlin PRL 2003 / Bollobás & Riordan Combinatorica 2004) | **Power-Law (Heavy tail):** $P(k) \propto k^{-\alpha}$ | WWW ($\alpha \approx 2.1\text{–}2.4$), Internet AS graph, Twitter/social graphs, Gnutella ($\bar{k} \approx 3.4$) |

### Power-Law Properties & Resilience (High-Yield!)
* **Log-Log Signature:** Taking $\log$ of $P(k) = c \cdot k^{-\alpha}$ gives:
  $$\log P(k) = -\alpha \log k + \log c$$
  which is a **straight line with slope $-\alpha$ on a log-log plot** (unlike exponential/Poisson tails, which curve steeply downward).
* **Scale-Free Meaning:** No characteristic/typical degree scale (for $2 < \alpha \le 3$, variance diverges as $N \to \infty$); looks statistically similar at different scales.
* **Small-World vs Power-Law Independence (Classic Exam Trap!):**
  * **Small-World $\nRightarrow$ Power-Law:** Watts–Strogatz graphs and many co-author networks are small-world (high $C$, low $L$) with a light-tailed degree distribution (no extreme hubs).
  * **Power-Law $\nRightarrow$ Small-World:** A disconnected power-law graph (or pure low-clustering BA graph) has $P(k) \propto k^{-\alpha}$ without small-world properties.
* **Resilience & Routing Implications (Systems Takeaway):**
  * **Random node failures:** **Highly robust!** Because the vast majority of nodes have tiny degree, removing random nodes rarely hits a hub and leaves the giant connected component intact.
  * **Targeted hub attacks:** **Extremely fragile!** Removing just a tiny fraction of the highest-degree hubs rapidly shatters the graph into disconnected components.
  * **Routing congestion:** Standard shortest-path routing funnels disproportionate traffic through high-degree hubs $\implies$ **remedy:** inject randomness into path selection to spread load off hubs ([cs425-w11](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Gen/cs425-w11-streams-graphs-networks-scheduling.md#L35)).

---

## Section 4: Scheduling (Single-Processor & Hadoop/Cloud)

### Core Scheduling Metrics
For a job $i$ with arrival time $T_{\text{arr}}$, burst/service time $T_{\text{burst}}$, first run time $T_{\text{first}}$, and completion time $T_{\text{comp}}$:
* **Turnaround (Completion) Time:** $T_{\text{turnaround}} = T_{\text{comp}} - T_{\text{arr}}$ (batch metric)
* **Response Time:** $T_{\text{response}} = T_{\text{first}} - T_{\text{arr}}$ (interactive metric)
* **Waiting Time:** $T_{\text{wait}} = T_{\text{turnaround}} - T_{\text{burst}}$
* **Throughput:** Jobs completed per unit time.
* **Fairness:** Equitable resource allocation without starvation.

### Part A: Single-Processor Scheduling Policies

| Policy | Preemptive? | Rule | Pros / Optimality | Cons / Failure Mode |
| :--- | :--- | :--- | :--- | :--- |
| **FIFO / FCFS** | No | Run in arrival order to completion | Simple, no starvation | **Convoy effect:** short tasks stuck behind one long task $\implies$ terrible avg turnaround & response |
| **SJF / STF** (Shortest Job/Task First) | No | Pick ready task with shortest $T_{\text{burst}}$, run to completion | **Provably optimal avg turnaround** when all jobs arrive simultaneously | **Starvation** of long jobs; sub-optimal if a short job arrives *after* a long job starts; requires knowing $T_{\text{burst}}$ |
| **STCF / SRTF** (Shortest Time-to-Completion First) | **Yes** | Preempt current job whenever a newly arrived job has shorter *remaining* time | **Provably optimal avg turnaround** for arbitrary staggered arrivals | Starvation of long jobs; requires knowing remaining burst time |
| **Round Robin (RR)** | **Yes** | Fixed time slice (quantum $q$); rotate ready queue | **Great response time**; fair share for interactive workloads | **Poor avg turnaround** (stretches jobs out); $q$ too small $\implies$ high context-switch overhead; $q$ too large $\implies$ degrades to FIFO |
| **MLFQ** (Multi-Level Feedback Queue) | **Yes** | Multiple priority queues; new jobs start at top; exhausting quantum demotes priority; periodic **priority boost** resets all to top | Approximates STCF **without knowing job lengths** (interactive/short jobs stay high priority; CPU-bound jobs sink) | Needs tuning (boost interval prevents starvation & gaming) |

#### Lecture Worked Arithmetic Check (FIFO vs STF)
* **Staggered Arrivals — FIFO:** Tasks $J_1 (L=10, \text{arr}=0)$, $J_2 (L=5, \text{arr}=6)$, $J_3 (L=3, \text{arr}=8)$:
  * $J_1$: runs $[0,10]$, turnaround $= 10 - 0 = 10$
  * $J_2$: runs $[10,15]$, turnaround $= 15 - 6 = 9$ *(note: absolute finish time = 15)*
  * $J_3$: runs $[15,18]$, turnaround $= 18 - 8 = 10$ *(absolute finish time = 18)*
  * Lecture's **average finish/completion time** $= \frac{10 + 15 + 18}{3} = \frac{43}{3} \approx 14.33$.
  * **Average turnaround time** $= \frac{10 + 9 + 10}{3} = \frac{29}{3} \approx 9.67$. *(Exam check: verify whether the question asks for finish time $T_{\text{comp}}$ or turnaround $T_{\text{comp}} - T_{\text{arr}}$!)*
* **Simultaneous Arrivals at $t=0$ — STF vs FIFO:** Tasks $(10, 5, 3)$ all arriving at $t=0$:
  * **FIFO order $(10, 5, 3)$:** finishes at $10, 15, 18 \implies \text{avg} = \frac{43}{3} \approx 14.33$.
  * **STF order $(3, 5, 10)$:** finishes at $3, 8, 18 \implies \text{avg} = \frac{29}{3} \approx 9.67$ (optimal!).

---

### Part B: Hadoop / YARN / Cloud Cluster Scheduling

Why can't Hadoop use STF directly? Task runtimes are **unknown in advance** (can only be estimated from input split size or sibling tasks' runtimes) AND clusters are **multi-tenant** with **data-locality** constraints!

| Scheduler | Multi-Tenancy Model | Elasticity | Preemption? | Key Mechanism / Sweet Spot |
| :--- | :--- | :--- | :--- | :--- |
| **Hadoop FIFO** | Single global queue (optional job priorities) | N/A | No | Simple; terrible for shared clusters (big batch job starves interactive queries) |
| **Capacity Scheduler** (Yahoo / YARN default) | Hierarchical **organization queues**, each guaranteed a % of cluster capacity | **Yes** — idle capacity lent to busy queues up to optional **hard max limit** (above soft guaranteed limit) | **NO!** *(Never kills running tasks)* | To reclaim capacity when an idle org returns, waits for borrowed tasks to **finish naturally** (slow elasticity shrink, zero wasted work) |
| **Fair Scheduler** (Facebook / Hadoop) | **Pools** (typically 1 per user) with **min shares**; excess capacity split **equally** (max-min fairness) | **Yes** — unused min shares distributed to active pools | **YES!** *(Kills tasks to restore min shares)* | Kills the **most recently started** tasks to minimize wasted work — safe ONLY because Map/Reduce tasks are **idempotent** |
| **DRF** (Ghodsi et al., NSDI 2011; Mesos) | Multi-resource cluster (CPU, RAM, disk, GPU) | Dynamic per-task allocation | Optional / task-boundary | Equalizes each user's **dominant share** across heterogeneous demands |

#### Delay Scheduling (Zaharia et al., EuroSys 2010 — Fair Scheduler + Data Locality)
* **The Conflict:** Strict Fair Scheduling creates **sticky slots / head-of-line locality loss** — when a node frees a slot, the most under-allocated job often has **no local HDFS block** on that node, forcing expensive rack/network transfers (cutting throughput up to 2x).
* **The Fix (Delay Scheduling):** If the head-of-line job has no local data on the free node, **skip it briefly** and give the slot to another job that *does* have local data. To prevent starvation, track how many times (or how long, threshold $D$) the job has been skipped; once skipped $D$ times, relax locality (rack-local $\to$ any node).
* **Result:** Tiny wait times yield **near-100% data locality** while preserving fairness (up to 2x cluster throughput and 5x faster short jobs).

#### Speculative Execution (Straggler Mitigation)
* **Problem:** A single slow node (**straggler** due to bad disk, thermal throttling, or background load) stalls an entire MapReduce/Spark barrier.
* **Mechanism:** When a task runs significantly slower than sibling tasks (e.g., Hadoop **LATE** estimates remaining time), the scheduler launches a **backup (speculative) copy** on another node and takes whichever finishes first, killing the other.
* **Correctness Requirement:** Tasks must be **idempotent** (writing to temporary files atomically committed on completion) so duplicate execution never corrupts output.

#### Dominant Resource Fairness (DRF — Ghodsi et al., NSDI 2011)
* **Why Single-Resource Fair Sharing Fails:** In a cluster with multiple resource types (CPU, RAM), splitting slots equally wastes resources when User A is memory-heavy and User B is CPU-heavy.
* **Definitions:** For cluster capacity $\langle C_1, \dots, C_m \rangle$ and user $i$ demanding $\langle d_{i,1}, \dots, d_{i,m} \rangle$ per task:
  * User $i$'s **dominant resource** is $r^* = \arg\max_r \frac{d_{i,r}}{C_r}$ (the resource where one task consumes the largest *fraction* of the cluster).
  * User $i$'s **dominant share** after receiving $x_i$ tasks is $s_i(x_i) = x_i \cdot \frac{d_{i,r^*}}{C_{r^*}}$.
* **DRF Rule (Multi-Resource Max-Min Fairness):** Maximize allocations $(x_1, \dots, x_n)$ subject to resource capacities ($\sum_i x_i d_{i,r} \le C_r\;\forall r$) while **equalizing dominant shares** ($s_1 = s_2 = \dots = s_n$ for unsaturated users).
  * *Greedy discrete algorithm:* Repeatedly pick the user with the **lowest current dominant share** $s_i$ and allocate 1 task to them if enough cluster resources remain.
* **Four Headline Theoretical Properties (Exam Favorite!):**
  1. **Sharing Incentive:** Every user is at least as well off sharing the cluster as receiving a static $1/n$ partition of every resource.
  2. **Strategy-Proofness:** Lying (inflating resource demands) can **never** increase a user's allocation.
  3. **Envy-Freeness:** No user prefers another user's resource bundle over their own.
  4. **Pareto Efficiency:** Cannot increase any user's allocation without decreasing another user's allocation.

#### Worked DRF Numerical Example (Ghodsi NSDI 2011 & CS425 Lecture)
* **Cluster:** **9 CPUs, 18 GB RAM** *(CS425 lecture scales 2x to 18 CPUs, 36 GB — identical shares!)*.
* **User A:** $\langle 1\text{ CPU}, 4\text{ GB} \rangle$ per task $\implies$ per-task shares $\langle \frac{1}{9}, \frac{4}{18} \rangle = \langle \frac{1}{9}, \frac{2}{9} \rangle \implies$ **RAM-dominant** ($s_A = \frac{2}{9} x$).
* **User B:** $\langle 3\text{ CPU}, 1\text{ GB} \rangle$ per task $\implies$ per-task shares $\langle \frac{3}{9}, \frac{1}{18} \rangle = \langle \frac{1}{3}, \frac{1}{18} \rangle \implies$ **CPU-dominant** ($s_B = \frac{1}{3} y$).
* **Solve LP (§4.1):**
  1. Equalize dominant shares: $\frac{2}{9} x = \frac{1}{3} y \implies y = \frac{2}{3} x$.
  2. CPU constraint: $1x + 3y \le 9 \implies x + 2x \le 9 \implies 3x \le 9 \implies x \le 3$.
  3. RAM constraint: $4x + 1y \le 18 \implies 4x + \frac{2}{3}x \le 18 \implies \frac{14}{3}x \le 18 \implies x \le 3.86$.
  4. Tight constraint is CPU: **$x = 3$ tasks for A** (`3 CPUs, 12 GB`), **$y = 2$ tasks for B** (`6 CPUs, 2 GB`).
  5. **Result:** Dominant share of A $= \frac{12}{18} = \mathbf{\frac{2}{3}}$; Dominant share of B $= \frac{6}{9} = \mathbf{\frac{2}{3}}$. *(Notice CPUs are 100% saturated at 9/9, RAM is 14/18 GB.)*
* **HW4 Problem 7 Extra Check** ([Homework4 Research](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Research_and_Example_Answers.md#L187-L192)): Always check which variant the prompt specifies:
  * **Continuous LP (§4.1):** Can yield fractional tasks (like `2.5 tasks`) when fractional RAM and integral CPUs hold — e.g., HW4 P7c: `40 CPU, 80 GB`, J1 $\langle 4,2\rangle$, J2 $\langle 8,8\rangle \implies x=5, y=2.5$.
  * **Discrete whole-task greedy DRF:** Allocates one integer task at a time to the lowest dominant share.

---

## How Indy Could Twist This on the Final ("Algorithm Twists" & Exam Traps)

1. **Storm XOR Acking Twist — Duplicate Ack, Lost Ack, or Unanchored Emit:**
   * *Duplicate ack:* Suppose a bolt accidentally calls `ack(T1)` **twice**. `T1` is XORed 3 times total (1 emit + 2 acks), leaving `ack_val = T1 != 0` $\implies$ `ack_val` **never hits 0** $\implies$ root tuple **times out after 30 s and gets spuriously replayed**!
   * *Unanchored emit:* A bolt calls `emit(newValues)` without passing `inputTuple`. If that child fails downstream, `ack_val` still reaches 0 once `inputTuple` is acked $\implies$ **silent data loss** (downgrades guarantee to at-most-once for that branch).
   * *Multi-anchored emit:* If a join bolt anchors output `C` to two root tuples `R1` and `R2`, and `C` fails downstream, **BOTH** `R1` and `R2` are replayed!

2. **Pregel Twist — Premature Termination & Illegal Combiner:**
   * *Premature halt trap:* Suppose in superstep $S$, every active vertex sends a message and immediately calls `VoteToHalt()`. Does Pregel terminate at the end of superstep $S$? **NO!** Termination requires **all vertices inactive AND zero messages in flight**. Those messages reactivate their targets in $S+1$.
   * *Combiner trap:* Indy asks if you can write a Combiner that computes the **average** or **median** of incoming messages. **NO!** Average and median are **not associative** (`avg(avg(2,4), 10) = 6.5 != avg(2, avg(4,10)) = 4.5`). Only associative + commutative ops (sum, min, max, count) are safe; to compute an average, pass `(sum, count)` pairs and combine pairwise sums!

3. **Storm Grouping Twist — Stateful Bolt with Shuffle Grouping:**
   * *Scenario:* A word-count or sliding-window bolt runs with parallelism 4 using **Shuffle grouping**.
   * *What breaks:* Copies of key `"illinois"` land on all 4 tasks, producing **4 partial, incorrect counts** instead of 1 global count.
   * *Fix:* Use **Fields grouping** on the word field (or a 2-stage pipeline: Shuffle local partial counts $\to$ Fields/Global final sum to mitigate hot-key skew!).

4. **Network Structure Twist — Hub Attack vs Random Failure & Small-World Confusion:**
   * *Trap A:* "Since a Watts–Strogatz small-world network has short path length $L \approx \ln N / \ln k$, it has a power-law degree distribution and collapses when 5% of top-degree nodes are removed." **FALSE!** Watts–Strogatz has a **peaked/light-tailed** degree distribution (no super-hubs); only **power-law (Barabási–Albert)** networks exhibit extreme targeted-hub fragility.
   * *Trap B:* "Adding a single random long-range edge per node destroys the clustering coefficient." **FALSE!** Small rewiring probability $\beta$ leaves $C(\beta)$ high while collapsing $L(\beta)$ exponentially fast.

5. **Scheduling & DRF Twist — Preemption Mix-up & Non-Dominant Tie / Saturation:**
   * *Capacity vs Fair:* If an exam asks which Hadoop scheduler preempts running tasks when a quiet tenant submits a new job, the answer is **Fair Scheduler (YES, kills newest tasks)** — **Capacity Scheduler NEVER preempts** (waits for borrowed tasks to finish).
   * *DRF — same dominant resource:* If two users share the **exact same dominant resource** (e.g., both CPU-dominant, as in HW4 P7a/P7c), DRF reduces to **max-min fairness on that shared dominant resource** (each gets 50% of cluster CPUs), leaving the non-dominant resource (RAM) underutilized.
   * *DRF — tied demand:* If one user's demand is tied ($\frac{c}{C_{\text{CPU}}} = \frac{m}{C_{\text{RAM}}}$, HW4 P7b), both resources are equally dominant and saturate together.

---

## Local Note Gaps & Gotchas

Auditing the Week 11 local markdown notes surfaced **seven high-risk gaps and factual errors** — do **not** memorize these mistakes:

1. **Empty Hadoop Scheduling Notes:** [Lec2HadoopScheduling.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Lesson%204%20Scheduling/Lec2HadoopScheduling.md#L1-L2) is **completely blank** (header only) — missing Capacity Scheduler, Fair Scheduler, Delay Scheduling, Speculative Execution, and DRF entirely. Use Section 4 above and [Homework4 P7](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Research_and_Example_Answers.md#L163-L193).

2. **Contradictory Lattice Error in Network Notes:** [Lec1StructOfNetworks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Lesson%203%20Structure%20of%20Networks/Lec1StructOfNetworks.md#L30) states *"High CC but paths are short"* for an extended ring/lattice. **WRONG** — a ring lattice has **HIGH (long) path length** ($L \approx N/2k$); the very next sentence contradicts it.

3. **Broken Degree Formulas in Network Notes:** [Lec1StructOfNetworks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Lesson%203%20Structure%20of%20Networks/Lec1StructOfNetworks.md#L57-L60) writes random graph as `e ^ -ke` (should be Binomial/Poisson light tail) and power law as `k ^ a` **missing the minus sign** — it **must** be $P(k) \propto k^{-\alpha}$ (negative exponent!).

4. **Small-World vs Preferential Attachment Conflation:** [Lec1StructOfNetworks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Lesson%203%20Structure%20of%20Networks/Lec1StructOfNetworks.md#L44-L46) places preferential attachment under `## Small world networks`. Preferential attachment (Barabási–Albert) generates **power-law (scale-free)** networks; **small-world** (Watts–Strogatz) comes from rewiring a lattice, and the two properties are **independent**.

5. **Missing Storm XOR Acking & Groupings:** [Lec1StreamProcessingInStorm.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Lesson%201%20Stream%20Processing/Lec1StreamProcessingInStorm.md#L28-L55) omits the **64-bit XOR acker algorithm**, **Global & Direct** groupings, **Trident** (exactly-once), **Spark D-Streams**, and **Heron** backpressure.

6. **Pregel Gaps & Hashing Misstatement:** [Lec1DistributedGraphProcessing.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Lesson%202%20Distributed%20Graph%20Processing/Lec1DistributedGraphProcessing.md#L30-L43) says *"supersets"* (typo for **supersteps**), wrongly equates `hash(ID) mod N` to *consistent hashing* (it is simple modulo hashing), and omits **VoteToHalt()**, **Combiners**, **Aggregators**, **Confined Recovery**, **PowerGraph (vertex-cut)**, and **LFGraph (publish-subscribe)**.

7. **Single-Processor Scheduling Gaps:** [Lec1SingleProcessorScheduling.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week11/Lesson%204%20Scheduling/Lec1SingleProcessorScheduling.md#L1-L31) omits **STCF/SRTF** (preemptive SJF), **MLFQ**, exact metric formulas (Turnaround vs Response vs Waiting), and the lecture's numerical worked examples (`43/3` vs `29/3`).
