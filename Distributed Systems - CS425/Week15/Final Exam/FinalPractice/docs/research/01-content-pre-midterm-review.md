---
topic: Pre-Midterm High-Yield Review (Weeks 1–5)
weeks: [1, 2, 3, 4, 5]
exam_weight_tier: secondary (<= 1/3 cumulative)
researched: 2026-12-11
reconciled: 2026-12-11
confidence: confident
sources:
  - Distributed Systems - CS425/Week1/OrientationCCBasicConceptsNotes.md
  - Distributed Systems - CS425/Week2/Lesson1 Intro to Clouds/ (EconmicsOfCloudsNotes.md, WhatIsNewInModernCloudNotes.md, NewAspectsOfClouds.md)
  - Distributed Systems - CS425/Week2/Lesson2 Clouds are Distributed Systems/Lec2DefineDistributedSystem/WhatIsDistributedSystemNotes.md
  - Distributed Systems - CS425/Week2/Lesson3 MapReduce/ (Lec1–Lec4 notes)
  - Distributed Systems - CS425/Week2/Gen/ (Homework1/Homework1FullAnswers, NotesFromQuiz.md)
  - Distributed Systems - CS425/Week3/Lesson1 Gossip/ (Lec1–Lec4 notes)
  - Distributed Systems - CS425/Week3/Lesson 2 Membership/ (Lec1–Lec6 notes)
  - Distributed Systems - CS425/Week3/Gen/QuizNotes.md
  - Distributed Systems - CS425/Week4/Lesson 1 P2P Systems/ (Lec2–Lec8 notes)
  - Distributed Systems - CS425/Week4/Gen/QuizNotes.md
  - Distributed Systems - CS425/Week5/Lesson 1 Key-Value Stores/ (Lec1–Lec6 notes, QuorumInDetail.png, ConsistencySpectrum.png)
  - Distributed Systems - CS425/Week5/Lesson 2 Time and Ordering/ (Lec1–Lec5 notes, WhyOffset.png, WhyOffsetNumTwo.png)
  - Distributed Systems - CS425/Week5/Gen/QuizNotes.md
  - Distributed Systems - CS425/Week15/Final Exam/PiazzaInstructions.md
  - Distributed Systems - CS425/Week15/Final Exam/MidtermPractice/ (ChordRoutingQ.md, MapReduceQ.md, WhatIfQs.md, LamportVectorTimestamps/TypedAnswers.md, MultipleChoiceQuestionsFromPracticeExam.md)
  - Distributed Systems - CS425/Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md
  - Primary references: Dean & Ghemawat (MapReduce, OSDI '04); Das, Gupta & Motivala (SWIM, DSN '02); Stoica et al. (Chord, SIGCOMM '01); Lakshman & Malik (Cassandra, LADIS '09); Coulouris et al., Distributed Systems 5th ed.
---

# CS 425 Final Exam — High-Yield Pre-Midterm Review (Weeks 1–5)

> **Exam Weighting ([PiazzaInstructions.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week15/Final%20Exam/PiazzaInstructions.md)):** Cumulative exam; **$\le 1/3$** of points come from pre-midterm material (Weeks 1–5) and **$\ge 2/3$** from post-midterm material. Focus here on exact formulas, protocol mechanics, complexity bounds, and "What if we change X?" twists.

---

## High-ROI Topic Map

| Module | Core Algorithms & Concepts | Must-Know Formulas & Numbers | Classic Exam Traps |
|---|---|---|---|
| **1. Clouds & MapReduce** (W1–2) | Cloud models, async model, Map/Shuffle/Reduce, Combiners, Locality, Speculative Execution, YARN (RM/NM/AM) | $\text{PUE} = \frac{\text{Total Energy}}{\text{IT Energy}} \ge 1$; Runtime $= \lceil \frac{M}{S}\rceil t_m + \frac{\text{bits}}{\text{BW}} + \lceil \frac{R}{S}\rceil t_r$ | Map writes to **local disk** (not HDFS); Reduce writes to **HDFS**; **RM** schedules containers (not AM/NM); Combiners fail for `mean`/`median`; failures are orthogonal to sync/async |
| **2. Gossip & SWIM** (W3) | Push/Pull/Push-Pull gossip, Topology-aware gossip, Heartbeating (Central/Ring/All-to-All/Gossip), SWIM + Suspicion | $\text{MTTF}_{\text{cluster}} = \frac{\text{MTTF}_{\text{node}}}{N}$; Push: $O(\log N)$ rounds; Pull tail: $p_{i+1} = p_i^{k+1} \implies O(\log\log N)$; SWIM: $O(1)$ load, $\frac{e}{e-1} \approx 1.58$ periods expected detect, $2N-1$ worst-case, $O(\log N)$ dissem | Pull is still **$O(\log N)$ total** (only second half is $O(\log\log N)$); $T_{\text{cleanup}} = 0$ causes **ghost re-insertion**; impossible to get 100% completeness AND 100% accuracy in async networks |
| **3. P2P & Chord** (W4) | Napster, Gnutella (5 msgs, TTL), FastTrack, BitTorrent, Chord, Pastry, Kelips | Chord: `finger[i]` $= \text{succ}((n + 2^i) \bmod 2^m)$, $O(\log N)$ hops/state, $r = 2\log N$ successors, $O(N^2)$ strong stability; Kelips: $k=\sqrt{N}$ groups, $O(1)$ hops, $O(\sqrt{N})$ memory | Never overshoot key $k$ in Chord finger routing (land on owner ONLY via successor check); Gnutella `QueryHit`/`Pong` are **reverse-routed**; BitTorrent picks **local rarest first** |
| **4. KV Stores, CAP & Consistency** (W5 L1) | Cassandra (Ring, Snitch, Memtable/CommitLog/SSTable/Bloom/Compaction, Read Repair, Hinted Handoff), HBase (HDFS/ZK/HLog), CAP, Consistency Spectrum | Strong quorums: **$W + R > N$ AND $W > N/2$**; `QUORUM` $= \lfloor N/2 \rfloor + 1$; Bloom filter: 0% FN, $>0\%$ FP, $O(k)$ time | $W + R = N$ fails; $W = N/2$ with $R = N/2 + 1$ fails concurrent write overlap ($W > N/2$); Cassandra is **AP (BASE)**, HBase/RDBMS are **CP (ACID)**; Sequential $\neq$ Linearizable |
| **5. Time & Ordering** (W5 L2) | Skew vs Drift, External vs Internal sync, Cristian's, NTP, Happens-Before ($\to$), Lamport Clocks, Vector Clocks | Resync $\le \frac{\delta}{2\rho}$; Cristian error $\le \frac{\text{RTT} - \min_1 - \min_2}{2}$; NTP error $\le \frac{\text{RTT}}{2}$; $a \to b \implies L(a) < L(b)$; $a \to b \iff V(a) < V(b)$ | **$L(a) < L(b) \not\implies a \to b$** (converse is FALSE!); NTP sign convention differs between CS 425 slides ($o$ = child ahead) and RFC/Coulouris ($\theta$ = server ahead); init `0` is NOT an event |

---

## 1. Clouds & MapReduce (Weeks 1–2)

*Sources: `Week2/Lesson1–Lesson3` notes, `Week2/Gen/Homework1/Homework1FullAnswers`, `MidtermPractice/MapReduceQ.md`, `MidtermPractice/MultipleChoiceQuestionsFromPracticeExam.md`, Dean & Ghemawat (OSDI '04).*

### Cloud & System Model Quick Hits
- **PUE (Power Usage Effectiveness):** $\text{PUE} = \frac{\text{Total Facility Energy}}{\text{IT Equipment Energy}} \ge 1.0$ (lower is better; e.g., $100/80 = 1.25$).
- **Service Tiers:** **HaaS** (bare metal) $\to$ **IaaS** (VMs via hypervisor, e.g., EC2) $\to$ **PaaS** (managed runtime) $\to$ **FaaS** (event-driven serverless, e.g., AWS Lambda — billed per invocation + runtime, time-capped) $\to$ **SaaS** (hosted app).
- **Cloud Pricing/Instance Nuances (HW1 Q2):**
  - **AWS Spot** vs **GCP Preemptible:** both sell discounted spare VM capacity; Spot has no fixed cap (reclaimed anytime), GCP Preemptible has a **24-hour hard cap**.
  - **Burstable EC2:** reserves fractional CPU; accumulates credits when idle, spends credits to burst.
  - **Cloud vs On-Prem:** Outsourced cloud is NOT always cheaper for large, steady long-term workloads (especially storage-heavy).
- **Synchronous vs Asynchronous Model (MCQ #1):**
  - **Synchronous:** known upper bounds on (1) process step time, (2) message delay, and (3) clock drift rate.
  - **Asynchronous:** **NO bounds** on any of the three. *Trap:* Failures can occur in **both** models — failure assumptions are orthogonal to timing models.

### MapReduce Execution Pipeline
1. **Map Phase:** Each Map task reads one split from **DFS/HDFS** $\to$ emits zero, one, or many intermediate `(k, v)` pairs $\to$ partitions by `hash(k) mod R` and sorts locally (Quicksort) $\to$ writes to **local disk** (NOT HDFS).
2. **Shuffle & Sort:** Each Reduce task remotely **pulls** its assigned key partition from **every** Map task's local disk and mergesorts by key.
   - **Barrier:** No Reduce task begins execution until **all** Map tasks finish (unless the engine can guarantee remaining Maps cannot emit keys for that Reducer).
3. **Reduce Phase:** Called **once per unique key** with `(k, list(values))` (a Reducer owns a partition of *many* keys) $\to$ writes final output back to **DFS/HDFS** (typically one file per reducer).
4. **Chaining Jobs:** Used when global aggregation (e.g., total count for percentages, or global min/median/max as in `MapReduceQ.md`) requires sending all summaries to a single reducer via a constant key like `(1, (hour, count))`. No state persists in RAM across jobs — intermediate results pass via DFS.
5. **Combiners (Dean & Ghemawat '04):** Optional mini-reducer running on a Mapper's local output before Shuffle to cut network traffic.
   - **Validity rule:** Output type must match Map output type, and the reduction must be **associative and commutative** (`sum`, `count`, `min`, `max`). **Invalid** directly for `mean` or `median` (for `mean`, emit `(sum, count)` pairs so the combiner sums both).

### Scheduling, Locality, Stragglers & YARN
- **Data Locality (Map tasks only; HDFS/GFS keeps 3 replicas across 2 racks):**
  1. **Node-local** (same server holding a replica) $\to$
  2. **Rack-local** (different server on the same rack as a replica) $\to$
  3. **Off-rack** (any free container).
- **Stragglers & Speculative Execution:** A single slow node delays the Map-Reduce barrier or job completion ("weakest link"). The AM tracks progress and launches **backup replicas** of straggler tasks; whichever finishes first commits, and the other is killed.
- **Wave Runtime Formula (HW1 Q4):** With $S = (\text{machines} \times \text{containers/machine})$ slots:
  $$T_{\text{total}} = \left\lceil \frac{M}{S} \right\rceil t_{\text{map}} + \frac{\text{Total Map Output Bytes} \times 8}{\text{Network Bandwidth (bps)}} + \left\lceil \frac{R}{S} \right\rceil t_{\text{reduce}}$$
- **Hadoop 1.x vs Hadoop 2.x (YARN):**
  - *Hadoop 1.x:* Single **JobTracker** (did both cluster scheduling AND per-job tracking $\implies$ bottleneck/SPOF) + per-node **TaskTrackers**.
  - *YARN (Hadoop 2.x+):* Decouples resource management from job execution:
    - **ResourceManager (RM):** 1 per cluster (Active/Standby). **Makes all container scheduling decisions** (FIFO, Capacity, etc.). Does *not* monitor individual tasks.
    - **NodeManager (NM):** 1 per machine. Starts/monitors/kills containers, reports free CPU/RAM and heartbeats to RM.
    - **ApplicationMaster (AM):** 1 per job. Negotiates containers with RM, monitors tasks, restarts failed tasks, runs speculative execution.
- **Fault Tolerance:**
  - **Worker / NM crash:** RM notifies affected AMs. In-progress tasks restart. **Completed Map tasks on the dead node MUST be re-run** (their outputs lived on local disk!). **Completed Reduce tasks do NOT re-run** (outputs are replicated in HDFS).
  - **AM crash:** RM detects missed AM heartbeat, restarts AM, which resyncs with running tasks.
  - **RM crash:** External coordinator (e.g., **ZooKeeper**) fails over from Active RM to Standby RM using periodic checkpoints.

---

## 2. Gossip, Membership & Failure Detectors — SWIM (Week 3)

*Sources: `Week3/Lesson1 Gossip` (Lec1–Lec4), `Week3/Lesson 2 Membership` (Lec1–Lec6), `Week3/Gen/QuizNotes.md`, `Week2/Gen/Homework1/Homework1FullAnswers` (Q1, Q6, Q7), `MidtermPractice/WhatIfQs.md`, Das, Gupta & Motivala (DSN '02).*

### Reliability Math & Multicast Baselines
- **Cluster MTTF:** If 1 server fails every $M$ time units, a cluster of $N$ independent servers has $\text{MTTF}_{\text{cluster}} = M / N$ (e.g., $48\text{ mo} / 10{,}000 = 0.0048\text{ mo} = 3.456\text{ hrs}$).
- **Multicast Baselines:**
  - **Centralized:** $O(N)$ latency & sender load; sender crash aborts multicast.
  - **Tree-based (IP Multicast, SRM [NAKs + random delay], RMTP [ACKs to designated receivers]):** $O(\log N)$ latency if balanced, but tree maintenance is costly and nodes near the root are failure hotspots.

### Gossip (Epidemic) Multicast Analysis
- **Push Gossip:** Every round, each infected node sends the message to $b$ (fanout) random peers.
  - Epidemic ODE (population $n+1$, $x$ uninfected, $y$ infected, $x+y=n+1$, contact rate $\beta = b/n$):
    $$\frac{dx}{dt} = -\beta x y \qquad \left(\text{equivalently } \frac{dy}{dt} = +\beta x y\right)$$
  - After $t = c \ln n$ rounds (latency $= O(\log N)$): expected uninfected nodes $\le \frac{1}{n^{cb - 2}}$; per-node messages transmitted $\le c b \log n$.
  - **Fault Tolerance:**
    - *50% packet loss:* replace $b$ with $b/2$ (double the rounds for the same reliability).
    - *50% node crash:* replace $n \to n/2$ and $b \to b/2$ (same effect).
    - *Risk:* only early die-out (when very few nodes are infected).
- **Pull Gossip:** Every round, each node polls $k$ random peers for new messages.
  - **First half ($1 \to N/2$):** STILL takes **$O(\log N)$** rounds (cannot beat constant-fanout doubling).
  - **Second half ($N/2 \to N$):** Let $p_i$ be the fraction of uninfected nodes at round $i$. A node stays uninfected iff it is currently uninfected AND all $k$ queried peers are uninfected:
    $$p_{i+1} = (p_i)^{k+1} \quad (\text{for } k=1:\; p_{i+1} = p_i^2)$$
    This **quadratic / super-exponential convergence** finishes the second half in **$O(\log \log N)$** rounds!
  - **Total Pull Latency:** $O(\log N) + O(\log \log N) = \mathbf{O(\log N)}$ — faster constant factor on the tail than Push, NOT $O(\log \log N)$ overall (HW1 Q6, MCQ #10).
- **Push-Pull Hybrid:** Best of both — Push speeds up early spreading, Pull kills the tail.
- **Topology-Aware Gossip:** Random gossip imposes **$O(N)$** load on core routers. Biasing each node in subnet $i$ (size $n_i$) to pick a local target w.p. $1 - \frac{1}{n_i}$ and a remote target w.p. $\frac{1}{n_i}$ reduces core router load to **$O(1)$** while preserving **$O(\log N)$** dissemination time.

### Failure Detectors: Properties, Impossibility & Protocols
- **Metrics:** **Completeness** (every real failure is detected), **Accuracy** (no false positives — live node marked dead), **Speed** ($T$, time to first detection), **Scale/Load** ($L$, per-process network load).
- **Fundamental Impossibility (Asynchronous Networks):** It is **impossible** to guarantee both **100% Completeness** and **100% Accuracy** simultaneously (cannot distinguish a crashed node from an arbitrarily slow network/process). Real systems guarantee **100% Completeness** and minimize false positives.
- **Heartbeating Topologies:**
  - **Centralized:** Bottleneck & SPOF at coordinator.
  - **Ring:** Balanced, but simultaneous crash of adjacent monitors can leave failures undetected.
  - **All-to-All:** Balanced, high completeness, per-node load **$L = N / T$** (scales linearly with $N$).
  - **Gossip-Style Heartbeating:** Each node keeps a table of `(node_id, heartbeat_counter, local_time)`, increments its own counter and gossips the full list every $T_{\text{gossip}}$, merging row-by-row (keep strictly higher heartbeat & update `local_time`).
    - If a row isn't updated for **$T_{\text{fail}}$**, mark it **failed**; wait an additional **$T_{\text{cleanup}}$** before deleting it (prevents **ghost re-insertion** from stale gossips still in flight!).
    - Load: $O(N)$ list sent every $T_{\text{gossip}} \approx T / \log N \implies \mathbf{L = O\left(\frac{N \log N}{T}\right)}$ (sub-optimal!).
    - **Tuning Trap ($T_{\text{gossip}}$ vs $T_{\text{fail}}$):**
      - *If $T_{\text{fail}}$ is held fixed:* Decreasing $T_{\text{gossip}}$ (more frequent gossip) $\implies$ **higher bandwidth**, **lower false positive rate** (more chances for a heartbeat to arrive before $T_{\text{fail}}$), detection time stays $\approx T_{\text{fail}}$. Increasing $T_{\text{gossip}}$ (lower frequency) $\implies$ lower bandwidth, **higher FP rate** (`Week3/Gen/QuizNotes.md`).
      - *If $T_{\text{fail}}$ scales with $T_{\text{gossip}}$ (e.g., $T_{\text{fail}} = c \cdot T_{\text{gossip}} \log N$):* Decreasing $T_{\text{gossip}}$ shrinks $T_{\text{fail}}$ $\implies$ **faster detection**, **higher bandwidth**, and **higher FP rate** (tighter timeout window against jitter; `MidtermPractice/WhatIfQs.md`).

### SWIM (Scalable Weakly-Consistent Infection-Style Membership)
Key insight: **Decouple failure detection from dissemination** — only ONE node needs to detect a failure, then piggyback the news!
- **Failure Detection (every protocol period $T'$):**
  1. $p_i$ sends `Ping` to 1 chosen target $p_j$. If `Ack` arrives within timeout $\implies$ $p_j$ is alive.
  2. If no `Ack`, $p_i$ sends `Ping-Req(p_j)` to **$K$ random helper nodes**, who each `Ping` $p_j$ and forward any `Ack` back to $p_i$.
  3. If no direct or indirect `Ack` arrives by the end of $T'$ $\implies$ mark $p_j$ as **Suspected** (or Failed without suspicion).
- **Performance Bounds (Das et al. DSN '02 / `Week3 Lec4–Lec6`):**
  - **Per-node message load:** **$\mathbf{O(1)}$** (constant, independent of $N$!).
  - **Expected time to first detection:** **$\frac{e}{e-1} \approx 1.58$** protocol periods (constant!).
  - **False positive rate:** Drops **exponentially** as $K$ increases.
  - **Time-Bounded Completeness:** Instead of pure random choice, traverse a **randomly permuted membership list round-robin** (re-shuffle each full pass) $\implies$ deterministic worst-case first detection in **$2N - 1$** protocol periods.
  - **Infection-Style Dissemination:** Piggyback membership updates (bounded buffer of recent joins/leaves/suspects/failures, prioritizing freshest/fewest-transmissions) onto `Ping`/`Ack`/`Ping-Req` — **zero extra messages**, reaches all nodes in **$\lambda \log N = O(\log N)$** periods (expected uninformed $\le N^{-(2\lambda - 2)}$) (corrected 2026-12-11: was $N^{-2\lambda - 2}$; source T1, Das, Gupta & Motivala, "SWIM: Scalable Weakly-consistent Infection-style Process Group Membership Protocol", IEEE DSN 2002, and CS 425 epidemic bound $n^{-(cb-2)}$ in `Distributed Systems - CS425/Week3/Lesson1 Gossip/Lec3GossipAnalysis/EpidemicMulticastDECont.png`).
- **Suspicion Mechanism & Incarnation Numbers:**
  - Lifecycle: `Alive` $\to$ `Suspect` (starts suspicion timeout) $\to$ `Confirm (Failed)`.
  - Each process $p_j$ owns an **incarnation number** `inc` (ONLY $p_j$ may increment its own `inc`!). When $p_j$ hears `Suspect(p_j, inc)`, it increments `inc` to `inc + 1` and disseminates `Alive(p_j, inc + 1)` to refute.
  - **Precedence rules (prevents flapping):**
    1. `Confirm (Failed)` overrides **everything** (`Alive` or `Suspect` of any incarnation).
    2. Between `Alive` and `Suspect`: **higher `inc` always wins**.
    3. At the **same `inc`**: `Suspect` overrides `Alive`.

---

## 3. P2P Systems: Unstructured Overlays & Structured DHTs (Week 4)

*Sources: `Week4/Lesson 1 P2P Systems` (Lec2–Lec8), `Week4/Gen/QuizNotes.md`, `MidtermPractice/ChordRoutingQ.md`, `MidtermPractice/WhatIfQs.md`, Stoica et al. (SIGCOMM '01).*

### Unstructured vs Structured P2P Comparison

| System | Type / Topology | Lookup Hops / Cost | Per-Node State | Key Mechanics & Exam Notes |
|---|---|---|---|---|
| **Napster** | Hybrid (centralized index, P2P TCP data plane) | $O(1)$ server lookup | $O(N)$ at server; $O(1)$ at peer | Server stores metadata only (never transfers files); peer pings candidates for bandwidth; SPOF & congestion bottleneck |
| **Gnutella** | Unstructured overlay (flooding) | $O(N)$ msgs (TTL-bounded) | $O(1)$ neighbors | 5 msgs: **`Query`** (flooded), **`QueryHit`** (**reverse-routed**), **`Ping`** (flooded, small TTL), **`Pong`** (**reverse-routed**; shares IP/port/files/KB), **`Push`** (firewall traversal). TTL 7–10; Descriptor ID suppresses duplicates |
| **FastTrack** (Kazaa) | Hybrid 2-tier overlay | $O(\text{supernodes})$ | Supernodes hold directory | Peers with high **reputation** (uptime + uploads) become **Supernodes** |
| **BitTorrent** | Swarm + Tracker | Tracker returns peer list | Chunk bitfields | Files split into blocks; **Local Rarest First** block picking (prevents rare-piece extinction, MCQ #4); **Tit-for-Tat** choking/unchoking rewards uploaders |
| **Chord** | Structured DHT (virtual ring) | **$O(\log N)$** | **$O(\log N)$** fingers ($m$ rows) | Consistent hashing; clockwise `successor(k)`; finger table halving distance; $r = 2\log N$ successors |
| **Pastry** | Structured DHT (ring + prefix tree) | **$O(\log_B N)$** | **$O(\log N)$** + Leaf Set | **Leaf Set** = closest predecessors & successors; **Longest Prefix Matching** routing; prefers **short underlay (network-local) hops** |
| **Kelips** | Structured DHT ($k = \sqrt{N}$ affinity groups) | **$O(1)$** (1 hop!) | **$O(\sqrt{N})$** | Peer knows all peers in own group + 1 contact per other group; **files stay on uploader**, metadata replicated across target affinity group; gossip membership ($O(\log N)$ dissem) |

### Chord Deep-Dive (High-Yield Exam Problem Type)
- **Ring & Consistent Hashing:** Hash peer IP:port and file keys (e.g., SHA-1 truncated to $m$ bits) onto logical ring $[0, 2^m - 1]$ (clockwise, wraps mod $2^m$).
  - **Key placement:** Key $k$ is stored at `successor(k)` = first live peer with ID $\ge k \pmod{2^m}$.
  - **Load balance:** With $K$ keys and $N$ peers, expected keys/peer $= O(K/N)$; assigning **$O(\log N)$ virtual nodes** per physical machine eliminates hash-ring skew so max load is $(1+\epsilon)K/N$.
- **Finger Table of Peer $n$:** $m = \log_2(\text{ring size})$ rows, indexed $i = 0, 1, \dots, m - 1$:
  $$\text{start}(i) = (n + 2^i) \bmod 2^m, \qquad \text{finger}[i] = \text{successor}\big(\text{start}(i)\big)$$
  - Row $i=0$ is always the immediate clockwise `successor(n)`.
  - Multiple rows can point to the same peer when the ring is sparse!
- **Routing Algorithm (Lookup key $k$ starting at peer $n$):**
  1. **Successor Check FIRST:** Is $k \in (n, \text{successor}(n)]$ (clockwise on the ring)?
     - If **YES**: forward directly to `successor(n)` — **DONE** (`successor(n)` owns $k$).
  2. **Finger Table Jump:** Otherwise, select the **farthest clockwise finger that strictly precedes $k$** — i.e., closest to $k$ **without equaling or overshooting $k$** — and forward to that peer. Repeat.
  - *Why $O(\log N)$?* Every hop cuts the clockwise distance to $k$ at least in half.
- **Failures, Churn & Stabilization:**
  - **Successor List:** Each peer stores **$r = 2 \log N$** consecutive successors. Even if 50% of peers fail simultaneously, probability all $r$ fail is $(1/2)^{2\log N} = 1/N^2$ (correct lookups w.h.p.). Files are also replicated on successors/predecessors.
  - **Joins:** New peer contacts introducer (via DNS) $\to$ finds its successor $\to$ copies relevant keys from successor $\to$ initializes fingers.
  - **Periodic Stabilization (`stabilize()`):** Every peer periodically verifies its successor's predecessor pointer ($O(1)$ messages/round) to fix concurrent joins/leaves and prevent **loopiness**. Reaches **strong stability** in **$O(N^2)$** stabilization rounds.

---

## 4. Key-Value Stores (Cassandra, HBase), CAP & Consistency (Week 5, Lesson 1)

*Sources: `Week5/Lesson 1 Key-Value Stores` (Lec1–Lec6, `QuorumInDetail.png`, `ConsistencySpectrum.png`), `Week5/Gen/QuizNotes.md`, `MidtermPractice/WhatIfQs.md`, `MidtermPractice/MultipleChoiceQuestionsFromPracticeExam.md` (MCQs #7, #9), Lakshman & Malik (LADIS '09).*

### Apache Cassandra (Dynamo-Style, AP / BASE)
- **Ring & Membership:** Virtual ring (consistent hashing) **without finger tables** — every node knows full cluster membership via **gossip + Phi ($\Phi$) Accrual Failure Detector** (outputs a continuous suspicion level $\Phi$; the app sets the threshold).
- **Coordinator & Partitioner:** Any node can act as **Coordinator**, using the **Partitioner** (`RandomPartitioner` = hash, balanced; `ByteOrderedPartitioner` = key ranges, hotspot risk) to contact replicas directly in 1 hop.
- **Replica Placement & Snitches:**
  - `SimpleStrategy` (next $N-1$ clockwise peers) vs `NetworkTopologyStrategy` (multi-DC; places first replica via partitioner, walks ring to place next replicas in **different racks** using a **Snitch** mapping IPs $\to$ DC/rack: `SimpleSnitch`, `PropertyFileSnitch`, `RackInferringSnitch`, `EC2Snitch`).
- **Write Path (Fast, Lock-Free, Always Writable — No Disk Seeks):**
  1. Coordinator sends write to all $N$ replicas (waits for $W$ acks before acking client).
  2. Each replica appends sequentially to on-disk **Commit Log** (durability) AND updates in-memory **Memtable** (RAM).
  3. When Memtable fills, flush to immutable on-disk **SSTable** (Sorted String Table) + **Index file** + in-memory **Bloom Filter**.
  4. **Deletes** write a **Tombstone** (not immediate deletion); **Compaction** merges SSTables locally (newest timestamp wins) and purges tombstones.
- **Bloom Filters (Quiz & Exam Favorite):**
  - $m$-bit array (init all `0`) + $k$ hash functions $h_1 \dots h_k \in \{0 \dots m-1\}$.
  - `Insert(x)`: set `B[h_i(x)] = 1` for all $i$. `Query(x)`: any `0` $\implies$ **definitely NOT in SSTable** (**0% false negatives**); all `1`s $\implies$ **maybe present** (possible **false positive** $\implies$ unnecessary disk read).
  - Time: $O(k) = O(1)$; space: tiny bit-array in RAM (saves disk I/O for missing keys). *Hand-math tip (`Week5/Gen/QuizNotes.md`):* reduce $x \bmod m$ **before** squaring/cubing!
- **Read Path & Read Repair:** Coordinator queries $R$ replicas (prefers same rack first, spans racks if needed) and returns the value with the **latest timestamp**. If replicas disagree, it triggers asynchronous **Read Repair**.
- **Hinted Handoff:** If a write replica is down, the coordinator writes a **Hinted Handoff** and replays it once the replica recovers.
- **Consistency Levels & Quorum Equations (`QuorumInDetail.png`):**
  - **Levels (weakest $\to$ strongest):**
    - **`ANY`:** Any 1 node, including non-replica hinted handoff (fastest, weakest).
    - **`ONE`:** 1 replica.
    - **`QUORUM`:** $\lfloor N/2 \rfloor + 1$ across all DCs.
    - **`LOCAL_QUORUM`:** Majority in coordinator's DC.
    - **`EACH_QUORUM`:** Majority in every DC.
    - **`ALL`:** All $N$ replicas (slowest, strongest, zero fault tolerance).
  - **Two Necessary Conditions for Strong Consistency (assuming no failures):**
    $$\mathbf{W + R > N} \quad (\text{Read overlaps Write}) \qquad \text{AND} \qquad \mathbf{W > \frac{N}{2}} \quad (\text{Write overlaps Write})$$
  - *Resolving the Even-$N$ Quiz Question (`Week5/Gen/QuizNotes.md` line 10):* For even $N$, **$W$ must be strictly greater than $N/2$** (i.e., $W \ge N/2 + 1$). E.g., if $N=6$: $(W=3, R=4)$ satisfies $W+R=7>6$, **but FAILS $W > N/2$** because two writes of size 3 can hit disjoint sets $\{1,2,3\}$ and $\{4,5,6\}$! Valid examples: $(W=4, R=3)$ or $(W=4, R=4)$.
  - **Workload Profiles:** `(W=N, R=1)` = read-heavy; `(W=N/2+1, R=N/2+1)` = balanced/write-heavy; `(W=1, R=N)` = write-heavy with single writer per key (no concurrent write conflicts); `(W=1, R=1)` = very few reads/writes, weakest.

### Apache HBase (BigTable-Style, CP)
- **Architecture:** Built on **HDFS** (replicated storage) + **ZooKeeper** (consensus, master failover, cluster control metadata) + **HMaster** (assigns HRegions, schema ops — *not* on client read/write data path) + **HRegionServers** (serve table partitions called **HRegions**, split by Column Family into **Stores** = RAM **MemStore** + disk **HFiles/SSTables**).
- **Strong Consistency (CP):** Client writes to the single owning **HRegionServer** $\to$ appends to **HLog (Write-Ahead Log)** on HDFS **before** updating MemStore $\to$ acks client. On crash, another RegionServer recovers via **Log Replay** (using timestamps). Cross-DC: single master cluster replicates HLogs to slave clusters. Under a partition, HBase favors **Consistency over Availability**.

### CAP Theorem & Consistency Spectrum
- **CAP Theorem (Brewer / Gilbert & Lynch):** Under a network **Partition (P)** (inevitable at datacenter scale), a distributed store must choose between:
  - **CP (Consistency + Partition Tolerance):** May reject/stall requests during partitions. *Examples:* **HBase, BigTable, HyperTable, Spanner, RDBMS (MySQL)** (**ACID**: Atomicity, Consistency, Isolation, Durability).
  - **AP (Availability + Partition Tolerance):** Serves requests on both sides; risks stale/divergent reads. *Examples:* **Cassandra, Dynamo, Riak, Voldemort** (**BASE**: Basically Available, Soft-state, Eventual consistency).
- **Consistency Spectrum (Strongest $\to$ Weakest; faster reads/writes as you move weaker):**
  1. **Linearizability (Strongest):** Single global total order of all operations that respects **real-time** order (if op $A$ finishes before op $B$ starts in real time, $A$ appears before $B$; instantaneous visibility).
  2. **Sequential Consistency:** Single global total order of all operations that respects each client's **program order** (ops from different clients *can* be reordered across real time!).
  3. **Causal Consistency:** All processes see **causally related** ops ($A \to B$) in the same order; **concurrent** ops ($A \parallel B$) may be seen in different orders by different processes.
  4. **Session Guarantees (per single client):** **Monotonic Reads** (reads never go backward in time), **Monotonic Writes** (client's writes execute in order), **Read-Your-Writes** (client's read sees its own prior write).
  5. **Eventual Consistency (Weakest):** If writes stop, all replicas eventually converge. *Refinements:* **CRDTs** (Commutative Replicated Data Types — reordered writes yield identical state), **Per-Key Sequential**, **Red-Blue** (Red ops globally ordered; Blue ops commute/any order).

---

## 5. Time & Ordering (Week 5, Lesson 2)

*Sources: `Week5/Lesson 2 Time and Ordering` (Lec1–Lec5, `WhyOffset.png`, `WhyOffsetNumTwo.png`), `Week5/Gen/QuizNotes.md`, `MidtermPractice/LamportVectorTimestamps/TypedAnswers.md`, `MidtermPractice/MultipleChoiceQuestionsFromPracticeExam.md` (MCQ #5), Coulouris 5th ed.*

### Physical Clock Synchronization
- **Clock Skew** = instantaneous difference between two clocks $|C_i(t) - C_j(t)|$. **Clock Drift** = difference in clock rates (frequencies).
- **Max Drift Rate ($\rho$ or MDR):** Max rate a clock drifts from UTC. Two clocks can drift apart at max rate **$2\rho$**.
- **Resynchronization Interval:** To keep skew $\le \delta$ (or $M$), resynchronize at least every:
  $$T_{\text{resync}} \le \frac{\delta}{2\rho}$$
- **External vs Internal Sync:** External: $|C_i(t) - t_{\text{UTC}}| \le D$; Internal: $|C_i(t) - C_j(t)| \le D$. Note: External within $D \implies$ Internal within $2D$ (converse false).
- **Cristian's Algorithm (External Sync):**
  - Client sends request to time server, measures $\text{RTT}$, receives server time $T_{\text{server}}$.
  - Symmetric min one-way latency ($\min_1 = \min_2 = \min$): set clock to $T_{\text{server}} + \frac{\text{RTT}}{2}$; max error $= \pm\left(\frac{\text{RTT}}{2} - \min\right)$.
  - General asymmetric min delays ($\min_1, \min_2$, CS 425 slide `Lec2Cristian'sAlgorithmNotes.md`): true server time at receipt lies in $[T_{\text{server}} + \min_2,\; T_{\text{server}} + \text{RTT} - \min_1]$, so midpoint $= T_{\text{server}} + \frac{\text{RTT} - \min_1 + \min_2}{2}$ and **max error $\le \frac{\text{RTT} - \min_1 - \min_2}{2}$**.
  - *Never jump a clock backward* (breaks logs/Make/leases) — **slew** (slow down clock tick rate) instead!
- **NTP (Network Time Protocol — Hierarchical Stratum Tree):**
  - **CRITICAL SIGN-CONVENTION WARNING:** Always read the diagram's arrow directions and variable definitions carefully!
  - **CS 425 Slide Convention (`WhyOffset.png`, `WhyOffsetNumTwo.png` — Parent initiates Msg 1):**
    - Parent sends Msg 1 at $t_{s1}$ $\to$ Child receives at $t_{r1}$; Child sends Msg 2 at $t_{s2}$ $\to$ Parent receives at $t_{r2}$.
    - $o_{\text{real}}$ = how much **Child is ahead of Parent** ($t_{r1} = t_{s1} + L_1 + o_{\text{real}}$, $t_{r2} = t_{s2} + L_2 - o_{\text{real}}$):
      $$o = \frac{(t_{r1} - t_{s1}) + (t_{s2} - t_{r2})}{2} = \frac{t_{r1} - t_{r2} + t_{s2} - t_{s1}}{2}$$
    - **Adjustment:** Child **subtracts** $o$ ($C_{\text{child}} \leftarrow C_{\text{child}} - o$).
    - **Error bound:** $o_{\text{real}} = o + \frac{L_2 - L_1}{2} \implies |o_{\text{real}} - o| = \frac{|L_2 - L_1|}{2} \le \frac{L_1 + L_2}{2} = \frac{\text{RTT}}{2}$.
  - **RFC 5905 / Coulouris Convention (Client initiates Request):**
    - Client sends Req at $t_1$ $\to$ Server receives at $t_2$; Server sends Reply at $t_3$ $\to$ Client receives at $t_4$.
    - $\theta$ = how much **Server is ahead of Client**:
      $$\theta = \frac{(t_2 - t_1) + (t_3 - t_4)}{2}, \qquad \delta = (t_4 - t_1) - (t_3 - t_2) = L_1 + L_2$$
    - **Adjustment:** Client **adds** $\theta$ ($C_{\text{client}} \leftarrow C_{\text{client}} + \theta$). Error bound: $|\theta_{\text{real}} - \theta| \le \frac{\delta}{2}$.

### Logical Time: Happens-Before, Lamport & Vector Clocks
- **Happens-Before ($\to$)** (strict partial order):
  1. Same process: if $e_1$ executes before $e_2$ on $P_i$, then $e_1 \to e_2$.
  2. Message passing: $\text{send}(m) \to \text{receive}(m)$.
  3. Transitivity: $a \to b \land b \to c \implies a \to c$.
  - **Concurrent ($a \parallel b$):** $\neg(a \to b) \land \neg(b \to a)$.
- **Lamport Timestamps:** Each process $P_i$ maintains single integer $L_i = 0$ (init is **not** an event).
  - **Local / Send event:** $L_i \leftarrow L_i + 1$; timestamp event with $L_i$ (piggyback $L_i$ on sent message).
  - **Receive$(m, t)$:** $L_i \leftarrow \max(L_i, t) + 1$; timestamp receive event with $L_i$.
  - **Key Properties:**
    - **One-way implication:** **$a \to b \implies L(a) < L(b)$**.
    - **CONVERSE IS FALSE:** $L(a) < L(b)$ does **NOT** imply $a \to b$ (they may be concurrent!).
    - **Equal timestamps:** Equal Lamport timestamps on distinct events **do** guarantee concurrency ($L(a) = L(b) \implies a \parallel b$).
  - **Total order:** Break ties using process IDs: $(L(a), i) < (L(b), j)$.
- **Vector Clocks:** Each process $P_i$ maintains $V_i[0 \dots N-1] = (0, \dots, 0)$.
  - **Local / Send event:** $V_i[i] \leftarrow V_i[i] + 1$ (piggyback entire vector $V_i$ on sent message).
  - **Receive$(m, V_m)$:** $\forall k,\; V_i[k] \leftarrow \max(V_i[k], V_m[k])$; **then** $V_i[i] \leftarrow V_i[i] + 1$.
  - **Comparison Rules:**
    - $V(a) \le V(b) \iff \forall k,\; V(a)[k] \le V(b)[k]$.
    - $V(a) < V(b) \iff V(a) \le V(b) \land \exists j,\; V(a)[j] < V(b)[j]$. *(Ties in some slots are totally fine!)*
    - **Isomorphism (Exact Causality):** **$a \to b \iff V(a) < V(b)$**.
    - **Concurrency:** **$a \parallel b \iff \exists j, k$ with $V(a)[j] > V(b)[j]$ and $V(a)[k] < V(b)[k]$**.
    - *Trap:* Identical vectors ($V(a) = V(b)$) mean the **same event**, NOT concurrency (MCQ #5).

---

## Worked Micro-Traces

### Micro-Trace 1: Chord Finger Table & Routing (`MidtermPractice/ChordRoutingQ.md`)
**Setup:** Ring size $2^m = 256$ ($m = 8$, IDs $0 \dots 255$). Live peers: $\{1, 10, 100, 150, 200, 250\}$.
Successors: $1 \to 10 \to 100 \to 150 \to 200 \to 250 \to 1$. **Task:** Route key $k = 2$ starting from peer `150`.

1. **Build Peer `150`'s finger table** ($\text{start}(i) = (150 + 2^i) \bmod 256$):
   - $i=0..5$: $151, 152, 154, 158, 166, 182 \implies \text{succ} = \mathbf{200}$
   - $i=6$: $150 + 64 = 214 \implies \text{succ} = \mathbf{250}$
   - $i=7$: $(150 + 128) \bmod 256 = 22 \implies \text{succ} = \mathbf{100}$
   - Fingers(`150`) $= [200, 200, 200, 200, 200, 200, 250, 100]$.
2. **At `150`:** Successor check: is $2 \in (150, 200]$? **No.** Fingers strictly between `150` and `2` clockwise: `{200, 250}` (`100` overshoots `2`!). Farthest without overshooting = **`250`** $\implies$ forward to **`250`**.
3. **At `250`:** Successor check: is $2 \in (250, 1]$ (i.e., $\{251..255, 0, 1\}$)? **No.**
   - Fingers(`250`): starts $\{251, 252, 254, 2, 10, 26, 58, 122\} \implies [1, 1, 1, 10, 10, 100, 100, 150]$.
   - Only finger strictly between `250` and `2` clockwise is **`1`** (`10, 100, 150` overshoot `2`!) $\implies$ forward to **`1`**.
4. **At `1`:** Successor check: is $2 \in (1, 10]$? **YES!** Forward via successor pointer to **`10`** (owner of key `2`).
- **Final Path:** `150 -> 250 -> 1 -> 10` (3 hops).

### Micro-Trace 2: NTP Offset, Delay & Error Bound (Both Conventions)
- **RFC / Coulouris Client-Initiated:** Client sends at $t_1 = 1000\text{ ms}$, Server receives at $t_2 = 1060\text{ ms}$, Server replies at $t_3 = 1070\text{ ms}$, Client receives at $t_4 = 1050\text{ ms}$.
  - Offset: $\theta = \frac{(1060 - 1000) + (1070 - 1050)}{2} = \frac{60 + 20}{2} = \mathbf{+40\text{ ms}}$ (Server ahead $\implies$ Client **adds** $40\text{ ms}$).
  - Delay: $\delta = (1050 - 1000) - (1070 - 1060) = 50 - 10 = \mathbf{40\text{ ms}}$.
  - Max error: $|\theta_{\text{real}} - \theta| \le \delta/2 = \mathbf{20\text{ ms}}$.
- **CS 425 Slide Parent-Initiated (`WhyOffset.png`):** Parent sends Msg 1 at $t_{s1} = 200\text{ ms}$, Child receives at $t_{r1} = 240\text{ ms}$, Child sends Msg 2 at $t_{s2} = 245\text{ ms}$, Parent receives at $t_{r2} = 235\text{ ms}$.
  - Offset: $o = \frac{240 - 235 + 245 - 200}{2} = \frac{5 + 45}{2} = \mathbf{+25\text{ ms}}$ (Child ahead $\implies$ Child **subtracts** $25\text{ ms}$).
  - $\text{RTT} = L_1 + L_2 = (t_{r1} - t_{s1}) + (t_{r2} - t_{s2}) = 40 + (-10) = 30\text{ ms} \implies$ Max error $\le \text{RTT}/2 = \mathbf{15\text{ ms}}$.
  - *Quick Sign Sanity Check:* If $L_1 = L_2 = 0$, $t_{r1} = 240 > t_{s1} = 200$ means Child's clock reads higher than Parent's, so Child MUST subtract!

### Micro-Trace 3: Lamport vs Vector Clocks (Concurrency Check)
**Setup:** 3 processes $P_0, P_1, P_2$, all start at $L=0$, $V=(0,0,0)$.

| Event | Process & Action | Lamport $L$ | Vector $V$ |
|---|---|---|---|
| $e_{01}$ | $P_0$: `send(m1 -> P1)` | $1$ | $(1, 0, 0)$ |
| $e_{11}$ | $P_1$: `recv(m1)` | $\max(0, 1)+1 = 2$ | $\max((0,0,0),(1,0,0)) + (0,1,0) = (1, 1, 0)$ |
| $e_{12}$ | $P_1$: `send(m2 -> P2)` | $3$ | $(1, 2, 0)$ |
| $e_{21}$ | $P_2$: `local` | $1$ | $(0, 0, 1)$ |
| $e_{22}$ | $P_2$: `recv(m2)` | $\max(1, 3)+1 = 4$ | $\max((0,0,1),(1,2,0)) + (0,0,1) = (1, 2, 2)$ |

**Checks:**
1. $e_{21}$ vs $e_{12}$: $L(e_{21}) = 1 < L(e_{12}) = 3$, yet $V(e_{21}) = (0,0,1)$ and $V(e_{12}) = (1,2,0)$ have $0 < 1$ (slot 0) AND $1 > 0$ (slot 2) $\implies \mathbf{e_{21} \parallel e_{12}}$ (**concurrent!**). Confirms Lamport converse fails.
2. $e_{01}$ vs $e_{22}$: $V(e_{01}) = (1,0,0) < V(e_{22}) = (1,2,2)$ (every slot $\le$, slots 1 & 2 strictly $<$) $\implies \mathbf{e_{01} \to e_{22}}$ (causally ordered via $m_1, m_2$).

---

## How Indy Could Twist This on the Final ("Algorithm Twists" & Proof Traps)

1. **Cassandra Quorums — "What if we set $W + R = N$, or set $W = N/2$ and $R = N/2 + 1$ (even $N$)?"**
   - **Verdict:** **Breaks strong consistency** in both cases.
   - **Counter-example ($N=4$):**
     - If $W=2, R=2$ ($W+R=N$): Write updates $\{R_1, R_2\}$; Read queries $\{R_3, R_4\}$ $\implies$ disjoint sets, **stale read**.
     - If $W=2, R=3$ ($W+R=5>4$, but $W = N/2$): Client A writes $x=1$ to $\{R_1, R_2\}$ and concurrently Client B writes $x=2$ to $\{R_3, R_4\}$ $\implies$ **no replica sees both writes** (fails conflict detection/ordering). Both $W+R>N$ AND $W>N/2$ are mandatory.

2. **Cassandra Bloom Filters — "What if we replace the Bloom filter with a plain in-memory key list, OR allow deleting keys by flipping their Bloom-filter bits back to 0?"**
   - **Key list (`WhatIfQs.md` part d):** *Advantage:* 0% false positives (no wasted SSTable disk reads), simpler (no hash math). *Disadvantage:* Much higher RAM consumption (storing full keys vs a few bits/key) and slower lookup ($O(\log K)$ or hash-table overhead vs $O(k)$ bit checks).
   - **Clearing bits on delete:** **Breaks correctness (introduces false negatives)!** Another live key may share a bit with the deleted key; setting that bit to `0` causes queries for the live key to falsely report "not in SSTable" (use Tombstones + Compaction, or a Counting Bloom Filter).

3. **SWIM — "What if we remove Indirect `Ping-Req`, OR remove Suspicion, OR replace Round-Robin Permutation with pure random selection?" (`Homework1FullAnswers` Q7)**
   - **Remove Indirect `Ping-Req` ($K=0$):** Load drops slightly, but **false positive rate spikes** whenever transient packet loss/congestion hits the direct link between $p_i$ and $p_j$.
   - **Remove Suspicion:** Faster failure detection (no suspicion timeout), but **higher false positive rate** because a live node loses its chance to refute via an incremented incarnation number.
   - **Remove Round-Robin Random Permutation:** Simpler and same *expected* detection time ($\approx \frac{e}{e-1}$), **but loses deterministic time-bounded completeness ($2N-1$)** — an unlucky failed node could go unpicked for arbitrarily many periods!

4. **Chord — "What if we drop Finger Tables (successor pointers only), OR allow forwarding to a finger that overshoots key $k$?" (`WhatIfQs.md` part b)**
   - **Drop Finger Tables:** Lookups **still succeed** (correctness depends only on accurate successor pointers), but latency degrades from **$O(\log N)$ to $O(N)$** worst-case hops (linear ring walk).
   - **Allow Overshooting $k$:** **Breaks lookup correctness!** If peer `150` routing for key `2` jumps to finger `100` (which overshoots `2` and its true owner `10`), `100` has no predecessor routing and must wrap all the way around the ring again — causing redundant/looping hops or missing `successor(k)` altogether.

5. **Vector Clocks — "What if a process omits incrementing its own slot on Receive (only takes elementwise max)?"**
   - **Verdict:** **Breaks the causality isomorphism** ($a \to b \iff V(a) < V(b)$).
   - **Counter-example:** Suppose $P_1$ is at $V_1 = (1, 1)$ (event $e_1$) and receives a delayed message $m$ from $P_0$ carrying $V_m = (1, 0)$ (event $e_2$). Taking only elementwise max gives $V(e_2) = \max((1,1), (1,0)) = (1,1) = V(e_1)$! Now $e_1 \to e_2$ on $P_1$, yet $V(e_1) \not< V(e_2)$.
   - **Related trap:** Using Lamport clocks to test concurrency likewise fails whenever $L(a) < L(b)$ for concurrent events — see Micro-Trace 3.

---

## Note Gaps & Cross-Connections to Post-Midterm

### Local Note Gaps & Errata Identified
- **Missing from local Week 2 notes:** **Combiners** (validity rules: associative + commutative) and **Hadoop 1.x JobTracker/TaskTracker** vs YARN — added in Section 1 above.
- **Errata in local notes (corrected above):**
  - `Week3/Lesson1 Gossip/Lec3GossipAnalysisNotes.md` (line 27): wrote `dy/dt = -beta(xy)` — correct sign is $dx/dt = -\beta x y$ (or $dy/dt = +\beta x y$).
  - `Week3/Lesson 2 Membership/Lec4 & Lec5 FailureDetectorNotes.md` (line 16): wrote `L = N*log(N/T)` — correct gossip-style load is $O\big(\frac{N \log N}{T}\big)$.
  - `MidtermPractice/MultipleChoiceQuestionsFromPracticeExam.md`: MCQ #2 answer letter says `d` (explanation correctly shows **`b` / S42**); MCQ #5 answer letter omitted (answer is **`c` — concurrent**); MCQ #10 line 151 says "Push finishes a tail sooner" (typo; answer is **`b` — Pull**).
  - `Week5/Gen/QuizNotes.md` (line 10): flagged unresolved even-$N$ quorum question — fully solved in Section 4 & Twist 1.

### Cross-Connections to Post-Midterm (Weeks 7–13)
- **Logical Clocks (W5) $\to$ Snapshots, Multicast & Mutual Exclusion (W7, W9):**
  - **Happens-Before ($\to$)** defines **Consistent Cuts** in **Chandy-Lamport Snapshots** (W7; see Final Practice Q4).
  - **Vector Clocks** inspire **Causal Multicast** delivery vectors (W7 — Causal Multicast modifies the update rules: increment $V_i[i]$ only on multicast send and update only $V_i[j]$ on delivery, not component-wise $\max$) (corrected 2026-12-11: was "directly implement **Causal Multicast** delivery buffering"; source T2, `Distributed Systems - CS425/Week7/Lesson 2 Multicast/Lec2&Lec3ImplementingMulticastOrdering.md` L46–58 and `02-content-snapshots-multicast-paxos.md` §2.3B).
  - **Lamport Timestamps** drive **ISIS Total Ordering** (W7) and **Ricart-Agrawala Mutual Exclusion** (W9; see Final Practice Q1 — using current $T_i$ instead of request timestamp breaks safety and causal ordering while liveness still holds!) (corrected 2026-12-11: was "breaks safety/liveness!"; source T1, Ricart & Agrawala, CACM 24(1), 1981, and T2, `Distributed Systems - CS425/Week15/Final Exam/FinalPractice/ProvidedPracticeQuestions.md` Q1 & `03-content-election-raft-mutex.md` Twist 4d).
- **Quorums (W5) $\to$ Paxos/Raft, 2PC & Replication Control (W7, W10):**
  - Majority quorums ($> N/2$, guaranteeing pairwise overlap) power **Paxos/Raft** consensus — explaining **Final Practice Q3** (why Raft/Paxos commits with a majority quorum, while **2PC** needs unanimous `Yes` because each shard holds distinct state/constraints rather than identical replicas).
- **CAP & Consistency Spectrum (W5) $\to$ Replication, DFS & DSM (W10, W12):**
  - Linearizability, Sequential Consistency, and Causal Consistency reappear directly in **Active/Passive Replication** (W10), **Distributed File Systems** (NFS/AFS/GFS/HDFS, W12), and **Distributed Shared Memory** (W12).
- **HBase/ZooKeeper & YARN Failover (W2, W5) $\to$ Leader Election (W9):**
  - ZooKeeper's ZAB/ephemeral sequential znodes provide leader election for **HBase HMaster** and **YARN Active/Standby RM**.
- **Failure-Detector Impossibility & SWIM (W3) $\to$ FLP Consensus & Datacenter Outages (W7, W13):**
  - Impossibility of 100% complete + 100% accurate failure detection in async networks directly parallels **FLP Impossibility** for consensus; gossip/accrual failure detection underpins real datacenter failure handling (W13).
- **MapReduce & YARN (W2) $\to$ Stream/Graph Processing & Cluster Scheduling (W11):**
  - Batch MapReduce contrasts with **Storm/Spark Streaming** (low-latency streams) and **Pregel/GraphLab** (iterative BSP graph processing), while YARN container scheduling generalizes to **Week 11 Scheduling** (DRF, Quincy, Sparrow).
