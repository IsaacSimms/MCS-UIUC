---
topic: Distributed File Systems (NFS/AFS/GFS), Distributed Shared Memory (DSM/IVY), and Sensor Networks
weeks: [12]
exam_weight_tier: primary-conceptual (post-midterm)
researched: 2026-12-11
reconciled: 2026-12-11
confidence: high
sources:
  - Week12/Gen/cs425-w12-dfs-dsm-sensor-networks.md
  - Week12/Gen/QuizNotes.md
  - Week12/Lesson 1 Distributed File Systems/Lec1FileSystemAbstraction.md
  - Week12/Lesson 1 Distributed File Systems/Lec2NFSAndAFS.md
  - Week12/Lesson 2 Distributed Shared Memory/Lec3DistributedSharedMemory.md
  - Week12/Lesson 3 Sensor Networks/Lec4SensorsAndTheirNetworks.md
  - Week12/Homework4/Instructions.md (Problems 8 & 10)
  - Week12/Homework4/Research_and_Example_Answers.md
  - Week14/Gen/cs425-w14-hw4-guide.md
  - Coulouris et al., Distributed Systems: Concepts and Design (5th ed., Ch. 12 & §6.5)
  - Sandberg et al. (USENIX 1985, Sun NFS); RFC 1813 (NFSv3); RFC 7530 (NFSv4)
  - Howard et al. (ACM TOCS 1988, AFS); Ghemawat et al. (SOSP 2003, GFS)
  - Li & Hudak (ACM TOCS 1989, IVY DSM); Gharachorloo et al. (ISCA 1990, Release Consistency)
  - Hill et al. (ASPLOS 2000, TinyOS); Intanagonwiwat et al. (MobiCom 2000, Directed Diffusion); Madden et al. (OSDI 2002, TAG)
---

# Week 12 Study Guide: Distributed File Systems, DSM, and Sensor Networks

**Unifying theme:** Every Week 12 system hides the network behind a familiar local abstraction (a POSIX file, a virtual memory page, or an event-driven sensor OS). Exam questions target **what you give up** — consistency, server statelessness, bandwidth, or battery — to maintain that illusion ([cs425-w12-dfs-dsm-sensor-networks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/cs425-w12-dfs-dsm-sensor-networks.md#L3)).

---

## Exam ROI & Master Comparison Tables

**High-ROI Exam Targets (confirmed by Week 12 Quiz + HW4 P8 & P10):**
1. **NFS freshness calculation** `(T - Tc < t) OR (Tm_client == Tm_server)` + client cache vs. server write-through/delayed-write crash trace ([QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L63-L80), [HW4 P10](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Instructions.md#L138-L159)).
2. **AFS Vice/Venus whole-file caching + callback promises** vs. NFS stateless polling & scalability crossover ([Lec2NFSAndAFS.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%201%20Distributed%20File%20Systems/Lec2NFSAndAFS.md#L64-L78)).
3. **DSM Invalidate state-machine traces & invariant error-spotting** (SWMR + single owner) ([QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L83-L100), [HW4 P8](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Instructions.md#L117-L125)).
4. **Sensor Network energy bottleneck** (radio TX >> CPU) → **in-network tree aggregation** (distributive/algebraic vs. holistic) & **TinyOS** execution model ([Lec4SensorsAndTheirNetworks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%203%20Sensor%20Networks/Lec4SensorsAndTheirNetworks.md#L23-L45)).

### Master Table 1: NFS (v2/v3) vs. AFS vs. GFS/HDFS

| Dimension | NFS (v2/v3) | AFS (Andrew File System) | GFS / HDFS (Datacenter Contrast) |
| --- | --- | --- | --- |
| **Core Workload Assumption** | General Unix sharing; simple server | Small files, read-heavy, single-client access, sequential reads ([Howard et al. 1988]; [QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L33-L40)) | Huge multi-GB files, append-heavy streaming, commodity hardware failures ([Ghemawat et al. 2003]) |
| **Server Statefulness** | **Stateless** (no open-file table, no client cache list); NFSv4 shifts toward **stateful + leases** | **Stateful** (`Vice` tracks per-client **callback promises** in memory) | **Stateful** single Master/NameNode (metadata + chunk/block leases in RAM) |
| **Caching Granularity & Location** | **Fixed-size blocks** in client RAM (page cache) | **Whole file** on client **local disk** (`Venus`), survives client reboots | Minimal/no client data caching (clients cache metadata locations) |
| **Cache Validation** | **Client polling:** valid iff `(T - Tc < t)` OR `Tm_client == Tm_server` (via `getattr` RPC) | **Server-pushed callbacks:** `Venus` trusts local copy until `Vice` sends callback break | Lease/version-number validation with Master & Primary replica |
| **Write Propagation** | Client flushes via `bio-daemon` delayed writes (~30s), `close()`, or `fsync()`; server commits synchronously (v2/write-through) or delayed write (v3 `UNSTABLE` + `COMMIT`) | All reads/writes hit local disk copy; whole file shipped back to `Vice` **only on `close()`** | Pipelined data push to chunkservers; Primary assigns serial order for mutations |
| **Consistency Semantics** | **Bounded staleness** (stale up to `t` sec) + close-to-open heuristic; concurrent writes interleave at **block level** | **Close-to-open** (visible on next `open()` after writer's `close()`); concurrent writers → **last `close()` wins** (not one-copy Unix semantics) | Relaxed: consistent/defined vs. inconsistent; **record append** is *at-least-once atomic* (duplicates & padding possible) |
| **Crash Recovery** | **Trivial:** server restarts with no lost state; clients simply retry idempotent RPCs | **Complex:** rebooted client must revalidate all cached files; rebooted `Vice` loses volatile callbacks (must reset/revalidate) | Master replays op-log + checkpoints; chunkservers report chunks on restart |
| **Scalability** | **Poor at high load** (`getattr` polling floods server; Howard et al.: ~100% server CPU at load 18) | **High** (callbacks eliminate polling; Howard et al.: ~38–42% CPU at load 18; crossover at load 3–4) | Scales horizontally for huge streaming throughput; Master RAM bounds file count |

### Master Table 2: DSM Memory Consistency Models (Strongest → Weakest)

| Consistency Model | Core Guarantee | Synchronization Requirement | Performance / Cost |
| --- | --- | --- | --- |
| **Strict** | Read at wall-clock time $t$ returns value of most recent write at $\le t$ (global physical clock). | None (impossible in practice across asynchronous networks). | Infeasible over network. |
| **Linearizability** | Global total order of all ops consistent with **real-time** order (if op $A$ finishes before $B$ starts, $A < B$). | None (hardware/DSM enforces per-op). | Very high latency; unavailable under partition ([QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L103-L119)). |
| **Sequential Consistency (SC)** | Exists *some* global total order of all ops preserving each process's **program order** (Lamport 1979). | None; enforced by standard IVY SWMR invalidate protocol. | High message overhead; suffers heavily from false sharing. |
| **Causal Consistency** | Causally related writes (`W1 -> W2`) seen in same order by all; concurrent writes may be seen in different orders. | Tracks happens-before dependencies (e.g., vector clocks). | Available under partition; lower latency than SC. |
| **PRAM / FIFO (Processor)** | Writes by a **single process** are seen by all others in the order issued; writes from different processes can interleave arbitrarily. | None beyond per-sender FIFO delivery. | Low overhead; weaker than Causal (no transitive causality). |
| **Weak Consistency** | Ordinary reads/writes may reorder; consistency enforced only at explicit **synchronization variables** (which are SC). | All prior ordinary ops finish before sync; no ordinary op starts until prior sync finishes. | Flushes *all* data at every sync barrier (coarse). |
| **Release Consistency (RC)** | Splits sync into **`acquire`** (enter CS: pull updates) and **`release`** (exit CS: push/invalidate diffs). | Properly synchronized (data-race-free) programs behave as SC! | **High performance:** batches writes/diffs until `release`; mitigates false sharing. (Lazy RC delays until next `acquire`.) |
| **Entry Consistency (EC)** | Like RC, but binds each **specific data item** to a **specific lock/sync variable**. | On `acquire(L)`, only data bound to `L` is made consistent. | Minimal traffic, but heavy programmer burden (explicit data–lock binding). |

### Master Table 3: DSM Coherence Protocols — Write-Invalidate vs. Write-Update

| Dimension | Write-Invalidate (Default; e.g., IVY) | Write-Update (Write-Broadcast) |
| --- | --- | --- |
| **On a Write** | Invalidates all other copies; writer becomes sole owner in **W** state. | Multicasts the written value/diff to all nodes holding copies (multiple **W** holders allowed). |
| **State Invariant** | **SWMR** (either $\ge 1$ **R** copies, OR 1 **W** copy held by owner). | Multiple concurrent replicas kept updated via multicast. |
| **Best Workload** | Burst of consecutive writes by one node before anyone else reads; large reads; low write-sharing. | Heavy active sharing / concurrent writers, **small writes**, **large pages** when multicasting byte-level diffs ([Lec3DistributedSharedMemory.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%202%20Distributed%20Shared%20Memory/Lec3DistributedSharedMemory.md#L53-L60)) — or **small pages** when multicasting whole pages (corrected 2026-12-11: was "large pages" only; source T2, CS 425 FinalQuizNotes Q26, Week13/Gen/FinalQuizNotes.md#L247-L255); many readers reading every write. |
| **Failure Mode / Trap** | **False sharing** → whole-page ping-ponging (**thrashing**). | **Write bursts** to unshared data waste network bandwidth broadcasting updates nobody reads. |

---

## Section 1: Distributed File Systems (NFS, AFS & GFS)

### 1.1 File System Abstractions & "Vanilla DFS" (Coulouris §12.2)

- **File = Header (metadata) + Data Blocks:** Header stores timestamps (create, read, write, header change), file type, owner, **ACL** (Access Control List), and **reference count** ([Lec1FileSystemAbstraction.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%201%20Distributed%20File%20Systems/Lec1FileSystemAbstraction.md#L12-L58)).
  - *Hard links vs. symlinks:* Reference count tracks hard links (file is deleted only when ref count hits 0); symlinks are separate files and do *not* change ref count.
- **Directory:** A special file mapping human-readable names → file metadata / **UFID** (Unique File Identifier).
- **Three-Component Reference Architecture (Coulouris §12.2):**
  1. **Flat File Service:** Reads/writes raw byte arrays identified by **UFID** (e.g., `Read(FileId, i, n)` at absolute byte offset `i`, `Write(FileId, i, Data)`).
  2. **Directory Service:** Maps text names ↔ UFIDs (`Lookup`, `AddName`, `UnName`).
  3. **Client Module:** Integrates both services into the local OS API (e.g., via VFS) and manages local caching.
- **Why DFS Protocols Avoid Unix Read-Write Pointers:**
  - Local Unix `read(fd, buf, n)` relies on a **per-open-file read-write pointer** stored in the OS kernel's open-file table, auto-advanced by `read`/`write` and moved by `lseek` (note: `lseek` only moves the pointer, never seeks the disk) ([QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L3-L10)).
  - *Why remote pointers break:* Moving that pointer to a remote server breaks **statelessness** and **idempotence** — retrying a lost reply for pointer-based `read()` would advance the pointer twice and return the wrong bytes!
  - *Absolute-offset fix:* Using **absolute offsets** makes `read(fh, offset, count)` and `write(fh, offset, data)` **idempotent** (safe for *at-least-once* RPC retry), keeps servers **stateless**, and simplifies server code ([QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L13-L20)).
  - **Exception:** Operations like `append` or `create`/`unlink` are *non-idempotent* — retrying them on lost replies causes errors (Howard et al. 1988 §5 observed NFS errors under load ≥10 from retried non-idempotent UDP RPCs).
- **Authentication vs. Authorization:** Authentication = *who you are*; Authorization = *what you may do*, represented either as **ACLs** (per-file list of users + permissions) or **Capability Lists** (per-user list of files + permissions) ([cs425-w12-dfs-dsm-sensor-networks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/cs425-w12-dfs-dsm-sensor-networks.md#L9)).
- **Virtual File System (VFS) & Mounting:**
  - **VFS** intercepts POSIX syscalls (`open`, `read`, `write`) and creates a **v-node** per open file pointing either to a local **i-node** or a remote **r-node** (NFS handle). Applications stay unmodified (access transparency).
  - **Hard Mount (default):** If the NFS server hangs/crashes, client retries indefinitely and blocks the process → preserves data integrity.
  - **Soft Mount:** After $k$ retries, client times out and returns an error to the application → avoids hanging, but risks silent data corruption on partial writes (Coulouris §12.3).

### 1.2 NFS (v2/v3 → v4) (Sandberg et al. 1985; RFC 1813; Coulouris §12.3)

- **Stateless Server Design:** Server keeps **no** open-file table, **no** read-write offsets, and **no** record of which clients cache which blocks.
  - *Exam trick:* "Processes on NFS clients use file descriptors — is NFS still stateless?" **Yes.** Descriptor + offset state lives exclusively in the **client kernel** (VFS), while the server only sees self-contained RPCs with a **File Handle** + **absolute offset** ([Lec2NFSAndAFS.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%201%20Distributed%20File%20Systems/Lec2NFSAndAFS.md#L19-L22)).
  - **File Handle:** `(filesystem ID, inode number, inode generation number)`. The **generation number** prevents a stale handle from silently pointing to a newly created file that reused a deleted file's inode.
  - **Crash Recovery:** Trivial — on server reboot, clients simply keep retrying their self-contained RPCs until the server answers.
- **Client-Side Block Caching & Freshness Validation:**
  - Each cached block stores **`Tc`** (time client last validated the entry) and **`Tm_client`** (file's server modification time as of last validation). Server stores **`Tm_server`**.
  - **Freshness Rule (MEMORIZE):** At current time $T$ with freshness interval $t$, a cached block is **valid** iff:
    $$(T - T_c < t) \quad \mathbf{OR} \quad (T_{m,\text{client}} = T_{m,\text{server}})$$
  - **Exact Check Order:**
    1. Compute $T - T_c$. If $< t$: **serve locally from cache** (zero RPCs; server's `Tm_server` is *never* checked!).
    2. Else ($T - T_c \ge t$): send `getattr` RPC to server to fetch `Tm_server`.
    3. If `Tm_client == Tm_server`: cache is still valid → update $T_c \leftarrow T$ and serve locally.
    4. Else (`Tm_client != Tm_server`): cache is stale → fetch fresh block from server, update `Tm_client` and $T_c \leftarrow T$.
  - **Adaptive $t$ (Solaris NFS):** typically **3–30 s** for files, **30–60 s** for directories ([cs425-w12-dfs-dsm-sensor-networks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/cs425-w12-dfs-dsm-sensor-networks.md#L17)). Result: **bounded staleness** (writes by another client can be invisible for up to $t$ seconds).
- **Bio-daemons & Write Policies:**
  - **Client `bio-daemon` (Block I/O daemon):**
    - *Read-ahead:* Prefetches the next sequential block in the background.
    - *Delayed-write / write-behind:* Buffers modified blocks and flushes asynchronously on timeout (~30s), buffer fill, `fsync()`, or `close()`.
  - **Server-side write policy trade-off (tested directly in HW4 P10!):**
    - *Write-through (NFSv2 strict stateless requirement):* Server commits data + inode + indirect blocks to stable disk **before** replying → survives crashes, but slow.
    - *Delayed write (NFSv3 `UNSTABLE` write + `COMMIT`, or server page cache flushed ~every 30s):* Fast, visible to clients polling server RAM, **but lost if server crashes before flushing to disk** ([HW4 P10 Research](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Research_and_Example_Answers.md#L252-L280)).
- **NFSv4 Evolution (RFC 7530):** Moves away from pure statelessness — introduces **stateful `OPEN`/`CLOSE`**, **compound RPCs** (batches lookup+open+read in one RTT), **byte-range locking**, and **file delegations (leases)** so clients can cache aggressively like AFS while retaining lease-bounded crash recovery.

### 1.3 AFS — Andrew File System (Howard et al. 1988; Coulouris §12.4)

- **Design Philosophy (Empirical Workload Assumptions):** Most files are **small** (<10 KB), **reads >> writes**, access is **sequential**, and **most files are accessed by one client at a time** (rare concurrent write sharing) ([QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L33-L40)).
- **Architecture — `Vice` & `Venus`:**
  - **`Vice`:** Stateful file servers managing shared volumes/files (addressed by FIDs).
  - **`Venus`:** User-level cache manager on each client workstation; intercepts `open()`/`close()`, caches **whole files** on **local disk** (persisting across reboots).
- **Whole-File Serving + Callback Promises:**
  1. On `open(F)`: if `Venus` has `F` on local disk with a **valid callback promise**, it opens the local copy with **0 RPCs**.
  2. On cache miss (or broken callback): `Venus` fetches the **entire file** from `Vice`; `Vice` records a **callback promise** `(client, F)` in server memory.
  3. All `read()` and `write()` calls execute locally against `Venus`'s disk copy (**0 RPCs**).
  4. On `close(F)`: if `F` was modified, `Venus` ships the **entire updated file** back to `Vice`. `Vice` **breaks (cancels) callbacks** on every other client holding a promise for `F` before allowing the new version to settle.
- **Consistency Semantics:** **Close-to-open consistency** with **last-closer-wins** — writes are invisible to other clients until `close()`, and if two clients edit concurrently, whichever calls `close()` last overwrites the earlier closer's changes completely.
- **Scalability Proof (Howard et al. 1988 §5):** NFS edges out AFS at very low load (1–2 clients), crossover happens at **load 3–4**, and at **load 18** NFS server CPU saturates at **~100%** (flooded by `getattr` polls & block writes) while AFS sits at **~38–42%**.
- **Failure Handling (Cost of Statefulness):**
  - *Client (`Venus`) reboot:* Cached files survive on local disk, but `Venus` may have missed callback breaks while down → on restart, `Venus` treats all cached entries as **suspect** and must check timestamps / renew callbacks with `Vice` before using them.
  - *Network partition / missed callback:* Callbacks have finite renewal/timeout leases or probe checks; if `Vice` cannot reach `Venus` to break a callback, `Venus` detects partition via server probes and invalidates/revalidates on reconnect.
  - *Server (`Vice`) crash:* Volatile callback table is lost → recovering server cannot remember which clients hold promises, forcing clients to revalidate cached files / re-establish callbacks.

### 1.4 Worked Micro-Trace: Concurrent C1 & C2 on File `F` (NFS vs. AFS)

**Setup:** Initially server `S` holds `F = "AAAA"` (1 block, `Tm = 0`). Both C1 and C2 start with empty caches. Assume NFS freshness `t = 30s`, client delayed-write flushed on `close()`, server write-through.

| Time | Action | **NFS (v2/v3, `t = 30s`)** | **AFS (`Vice`/`Venus`)** |
| --- | --- | --- | --- |
| `t=0` | C1 & C2 `open(F)` | VFS allocates local `fd1`, `fd2`; lookup returns file handle `fh`. | `Venus` on C1 & C2 each fetch whole `"AAAA"` to local disk; `Vice` grants **callbacks** to C1 & C2. |
| `t=1` | C1 & C2 `read(F)` | Both fetch block `"AAAA"` (`Tc=1, Tm_c=0`). Both read **`"AAAA"`**. | Both read local disk copy → **`"AAAA"`** (0 RPCs). |
| `t=2` | C1 writes `"BBBB"` (bytes 0–3) | Written to C1's local page cache (dirty). Not on `S` yet. | Written to C1's local disk copy. `Vice` still has `"AAAA"`. |
| `t=3` | C2 writes `"CCCC"` (bytes 0–3) | Written to C2's local page cache (dirty). | Written to C2's local disk copy. |
| `t=4` | C1 `close(F)` | C1 flushes `"BBBB"` to `S` (`S` now has `"BBBB"`, `Tm_s=4`). | C1 uploads whole `"BBBB"` to `Vice`. **`Vice` breaks C2's callback** (note: C2's *already-open* `fd2` keeps using its local copy!). |
| `t=5` | C2 seeks 0 & `read(fd2)` *(without reopening)* | C2's local cache has `"CCCC"` (its own dirty write) — or if C2 hadn't written, `5 - 1 = 4s < 30s` so C2 would still read stale **`"AAAA"`** (just like HW4 P10 at `t=5s`!). | C2 reads its own local disk copy **`"CCCC"`** (open handle unaffected by callback break). |
| `t=6` | C2 `close(F)` | C2 flushes `"CCCC"` to `S` → `S` now holds **`"CCCC"`** (`Tm_s=6`). *(If C1 wrote block 0 and C2 wrote block 1, NFS keeps **both** blocks interleaved!)* | C2 uploads whole `"CCCC"` to `Vice`; `Vice` breaks C1's callback. **Last closer (C2) wins** → `Vice` holds **`"CCCC"`** (C1's entire edit is lost, even if C1 & C2 edited different parts of `F`!). |
| `t=10` | C1 `open(F)` & `read(F)` | If C1 checks cache: `10 - 4 = 6s < 30s` (if `open()` doesn't force `getattr`, sees stale `"BBBB"`; with NFSv3 close-to-open `open()` `getattr`, fetches `"CCCC"`). | C1's callback was **broken** at `t=6` → `Venus` immediately fetches fresh **`"CCCC"`** + new callback! |

> **HW4 P10 Quick Takeaway (`TTL=30s`)** ([HW4 Research](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Research_and_Example_Answers.md#L261-L280)):
> - **`t=5s` (no reopen):** `5 - 1 = 4 < 30` → client cache serves stale `"ORIGINAL"`.
> - **`t=37s`:** `37 - 1 = 36 > 30` → client polls `S` and gets `"CLIENT1_DATA"`.
> - **`t=70s` (after `S` crashes at `t=39s`):** `70 - 37 = 33 > 30` → client revalidates against `S`. Under **write-through**, `S` still has `"CLIENT1_DATA"`; under **unflushed server delayed-write**, `S` reverted to `"ORIGINAL"` (`Tm_s != Tm_c`), so C2 fetches `"ORIGINAL"`!

---

## Section 2: Distributed Shared Memory (DSM)

### 2.1 Page-Based DSM & Granularity Trade-offs (Coulouris §6.5; Li & Hudak 1989)

- **Mechanism:** DSM exposes one virtual address space across networked machines. Processes execute normal loads/stores (`x = y`). Accessing an unmapped or read-only page traps via the OS MMU (**page fault**) into DSM runtime software, which fetches the page over the network and updates page-table permissions ([Lec3DistributedSharedMemory.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%202%20Distributed%20Shared%20Memory/Lec3DistributedSharedMemory.md#L15-L25)).
- **Duality:** DSM can be implemented on top of message passing, and message passing can be implemented on top of DSM.
- **False Sharing:** Two processes write **completely unrelated variables** (`x` and `y`) that happen to sit on the **same OS page**. Because coherence operates at page granularity, the page bounces back and forth across the network on every write even though there is zero logical sharing.
- **Thrashing:** Pathological state where nodes spend more time invalidating and shuttling pages over the network than executing instructions — directly triggered by false sharing (or alternating writers) under Write-Invalidate.
- **Optimal Page Size (Quiz Q5!):** Set **at or slightly larger than the locality of interest** ([QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L43-L50)):
  - *Too large* → high **false sharing** + wasted network bandwidth.
  - *Too small* → too many separate network fetches to pull in a working set + higher metadata overhead.
  - Li & Hudak's IVY prototype found **~1 KB** a good practical compromise (application-dependent).

### 2.2 IVY Write-Invalidate Protocol (Single-Writer / Multiple-Reader)

**Two Invariants (CHECK THESE FIRST ON EVERY EXAM QUESTION — HW4 P8!):**
1. **SWMR:** For any page $P$, either $\ge 1$ processes hold $P$ in **`R`** mode (and **0** hold **`W`**), **OR** exactly **1** process holds $P$ in **`W`** mode (and **0** others hold any valid copy).
2. **Single Owner:** Exactly **1** process is the **owner** (guaranteed to hold the latest valid version). If any process holds **`W`** mode, it **MUST** be the owner. *(Caution: being owner in `R` mode does NOT mean you are the only holder!)*

#### Exact State-Transition Table (Memorize All 5 Cases)

| Current Operation at Process $P_i$ | Pre-condition of Page $P$ | Exact Protocol Steps | Post-state |
| --- | --- | --- | --- |
| **1. Read** | $P_i$ already holds **`R`** (or **`W`**) | Read locally (**0 messages**). No other `W` copy can exist. | Unchanged. |
| **2. Read Fault** | $P_i$ has no copy; page is in **`R`** (held by owner + possibly others) | $P_i$ fetches page copy from owner (or any `R` holder) and joins `copySet`. **Zero invalidations!** Owner does **not** change ([QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L83-L90)). | $P_i$ holds `R`; owner unchanged. |
| **3. Read Fault** | $P_i$ has no copy; owner $P_o$ holds **`W`** | $P_i$ requests read copy from $P_o$. $P_o$ **degrades its copy `W -> R`** *first*, adds $P_i$ to `copySet`, sends page to $P_i$. *(Skipping degrade would let $P_o$ keep writing behind $P_i$'s back!)* | Both $P_o$ and $P_i$ hold `R`; $P_o$ stays owner. |
| **4. Write Fault** | $P_i$ is **already owner**, holding **`R`** (others also hold `R`) | $P_i$ **must still multicast invalidations** to all other holders in `copySet`, wait for ACKs, then upgrade `R -> W`. | Only $P_i$ holds `W`; $P_i$ is owner. |
| **5. Write Fault** | $P_i$ is **not owner** (holds `R` or no copy); page in `R` or `W` | $P_i$ locates owner $P_o$. **All** other copies (`copySet` + $P_o$) are **invalidated** (with ACKs). $P_o$ sends latest page (if $P_i$ lacked a valid copy) and **transfers ownership** to $P_i$. $P_i$ sets page to **`W`** and writes ([QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L93-L100); [HW4 P8](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Research_and_Example_Answers.md#L203-L222)). | Only $P_i$ holds `W`; **$P_i$ is new owner**. |

#### How Does a Faulting Node Find the Owner? (Li & Hudak 1989)

1. **Central Manager:** One dedicated manager stores `(owner, copySet)` for every page. Simple, but single point of bottleneck/failure.
2. **Broadcast / Multicast:** Faulting node multicasts request to all nodes; only the owner replies (what CS 425 L25.A assumes for simplicity). Doesn't scale well without hardware multicast.
3. **Dynamic Distributed Manager (`probOwner` chains — IVY §5.3):**
   - No central directory. Each node's local page table stores a **`probOwner`** (probable owner) hint for each page, and the true owner stores `copySet`.
   - **Read/Write Fault:** Faulting node $P_i$ sends its request to `probOwner`. If the recipient isn't the true owner, it **forwards** the request along its own `probOwner` pointer until it hits the true owner $P_o$.
   - **Path Compression (Hint Updates):**
     - On a **Read Fault**, intermediate forwarding nodes also update `probOwner = P_i` (the requester) as they forward the request, and when $P_o$ replies directly to $P_i$ with the page, $P_i$ sets `probOwner = P_o` (corrected 2026-12-11: omitted forwarding-node `probOwner` updates on read faults; source T1, Li & Hudak ACM TOCS 1989 §5.3 Dynamic Distributed Manager, https://people.eecs.berkeley.edu/~prabal/resources/osprelim/LH89.pdf).
     - On a **Write Fault**, every forwarding node along the chain updates `probOwner = P_i` (the *new* owner), and $P_o$ also updates `probOwner = P_i` after transferring ownership + invalidating `copySet` (which also learn `probOwner = P_i`). Amortized lookup drops to $O(\log N)$ or better!

### 2.3 Relaxed Consistency & Release Consistency (Combating False Sharing)

- **Why SC Fails at Scale:** Enforcing SWMR on every memory write triggers network stalls and false-sharing ping-ponging even inside critical sections where no other thread can legally read the data yet.
- **Release Consistency (RC):** Distinguishes ordinary reads/writes from **`acquire(lock)`** (entering CS) and **`release(lock)`** (exiting CS):
  - **Eager RC:** Local writes accumulate without immediate invalidations; at **`release()`**, the writer batches diffs/invalidations to other nodes before releasing the lock.
  - **Lazy RC (LRC, e.g., TreadMarks):** Doesn't even send diffs on `release()` — delays shipping write notices/diffs until another processor executes **`acquire()`**, sending only what the acquirer actually needs.
  - **Multiple-Writer Protocol (Twin + Diff):** Paired with RC/LRC, two nodes can write *different* variables on the same page concurrently! Each makes a clean **twin** before writing, computes a byte-level **diff** against the twin at `release`/`acquire`, and merges non-overlapping diffs — **eliminating false-sharing thrashing**!

---

## Section 3: Sensor Networks

### 3.1 Hardware Constraints & Energy Asymmetry (CS 425 L25.B)

- **Canonical Mote (4 components):** **Sensor**, **microprocessor**, **short-range radio**, **battery** ([Lec4SensorsAndTheirNetworks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%203%20Sensor%20Networks/Lec4SensorsAndTheirNetworks.md#L13-L21)).
  - **MICA Mote Specs (from lecture):** **4 MHz** CPU, **40 kbps** radio, **4 KB SRAM**, ~**7 days** battery life at full activity on 2× AA cells. Deployed unattended in large numbers → cannot recharge/replace batteries; nodes fail frequently.
- **Golden Rule of Sensor Networks (Quiz Q6!):** **Radio transmission is the #1 energy consumer — NOT the CPU!**
  - Lecture power numbers: Radio TX ≈ **12 mA** vs. active CPU ≈ **4.6 mA** ([Lec4SensorsAndTheirNetworks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%203%20Sensor%20Networks/Lec4SensorsAndTheirNetworks.md#L27-L31)).
  - Rule of thumb (classic WSN): transmitting **1 bit** over radio costs roughly **~1000×** the energy of executing **1 CPU instruction**!
  - **Design Consequences:**
    1. **Compute locally, transmit summaries** (in-network aggregation).
    2. **Duty cycling (sleep/wake scheduling):** Keep radio + CPU asleep >95–99% of the time (idle radio listening burns nearly as much power as receiving/transmitting!) to stretch 7-day battery life to months/years.
    3. Protocols must be **self-organizing**, **self-healing**, and **scalable in message count** ([Lec4SensorsAndTheirNetworks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%203%20Sensor%20Networks/Lec4SensorsAndTheirNetworks.md#L46-L53)).

### 3.2 TinyOS & nesC (Hill et al. 2000; CS 425 L25.B)

- **Ultra-Tiny Footprint:** ~**178 bytes** core code, **static memory allocation only** (no `malloc`/heap, preventing fragmentation and OOM on 4 KB SRAM), single shared stack ([cs425-w12-dfs-dsm-sensor-networks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/cs425-w12-dfs-dsm-sensor-networks.md#L39)).
- **Two-Level Event-Driven Execution Model (MEMORIZE):**
  1. **Commands:** Non-blocking requests invoked **downward** (from higher-level components toward hardware). **Commands CANNOT signal events** (prevents call-graph cycles and stack overflow).
  2. **Events:** Triggered by **hardware interrupts** and propagate **upward**; short, non-blocking, **can preempt tasks**.
  3. **Tasks:** Deferred computation posted by commands/events; scheduled FIFO, **run to completion with respect to other tasks** (non-preemptive among tasks → single stack, no locks needed between tasks), **must NEVER block or spin-wait** (else the entire mote freezes).
- **nesC:** C dialect composing applications from **modules** (implementation code) wired together by **configurations** (component graph) via explicit `uses`/`provides` interfaces.

### 3.3 Routing — Directed Diffusion (Intanagonwiwat et al. 2000)

*Note: Standard WSN data-centric routing paradigm (verify local-note coverage in Section 5 below).*

- **Data-Centric (not IP/Address-Centric):** Users don't ask "what does Node #42 read?" — they ask for data matching **attribute-value pairs** (e.g., `type=vehicle, rect=[0,0,100,100], interval=1s`).
- **Four-Step Protocol:**
  1. **Interest Propagation:** The **sink** (base station) floods an *interest* (query + desired reporting interval/duration) across the multi-hop wireless network.
  2. **Gradient Setup:** As each node forwards the interest, it installs a **gradient** — a directional state entry `(neighbor, data_rate)` pointing *back* toward the neighbor(s) from whom the interest arrived. Multiple paths/gradients can exist.
  3. **Exploratory Data:** When a matching source senses an event, it initially sends data at a **low (exploratory) rate** along all outgoing gradients toward the sink. Intermediate nodes cache recent packets to suppress loops/duplicates and can aggregate data.
  4. **Reinforcement:** The sink selects the empirically best neighbor (e.g., lowest delay / first delivery) and **positively reinforces** it by resending the interest with a **higher data rate**; that neighbor recursively reinforces its best upstream neighbor → creates a **high-rate optimal path** while inferior paths decay or get **negatively reinforced**. If a node on the reinforced path fails, alternative gradients allow local repair.

### 3.4 In-Network Aggregation — TAG / TinyDB (Madden et al. 2002; CS 425 L25.B)

- **Mechanism:** Base station broadcasts a declarative SQL-like query (`SELECT AVG(temp) FROM sensors EPOCH DURATION 10s`), building a **routing tree** rooted at the base station.
- **Epoch Pipelining:** Each epoch is split into time slots by tree depth $d$. Leaves transmit first; parents wake up to listen for children, combine children's partial state records with their own reading, transmit **one** summary packet up to their parent, and go back to sleep!
- **Partial State Record (PSR) Taxonomy (HUGE EXAM FAVORITE):**

| Aggregate Class | Partial State Size | Examples | In-Network Compression? |
| --- | --- | --- | --- |
| **Distributive** | Constant = size of final answer | `MIN`, `MAX`, `SUM`, `COUNT` | **Excellent** (each node merges scalars into 1 scalar). |
| **Algebraic** | Constant = fixed-size tuple of scalars | `AVG` → sends **`(sum, count)`**; `STDDEV` → `(sum, sum_sq, count)` | **Excellent** (cannot average averages directly! Must pass `(sum, count)` and divide only at root). |
| **Holistic** | Grows with $N$ (unbounded / $O(N)$) | **`MEDIAN`**, `MODE`, `COUNT DISTINCT` | **Poor / Impossible exactly!** Nodes must forward all raw values (or use lossy sketches/histograms). |

- **Duplicate Sensitivity:**
  - **Duplicate-insensitive (`MIN`, `MAX`):** Safe over multi-path/redundant routing to survive packet loss.
  - **Duplicate-sensitive (`SUM`, `COUNT`, `AVG`):** Receiving the same reading via two tree parents double-counts it!

### 3.5 Localization, Time Sync & Duty Cycling (Supplemental WSN Context)

*(CS 425 L25.B local notes focus on mote hardware, energy asymmetry, tree aggregation, self-organization, and TinyOS; the three pillars below are standard WSN exam context if asked conceptually):*

- **Localization:** Randomly scattered motes need $(x, y)$ coordinates to make readings meaningful, without putting expensive/power-hungry GPS on every mote. A few GPS-equipped **anchor/beacon** nodes let others estimate position via **RSSI** (signal strength attenuation), **ToA/TDoA** (time-of-arrival / ultrasound + RF difference), or **DV-Hop** (multi-hop count) + **trilateration**.
- **Time Synchronization:** Needed for synchronized duty cycling, TAG epoch slots, and event ordering. Classic WSN protocols bypass NTP's high overhead:
  - **RBS (Reference Broadcast Synchronization):** Exploits broadcast simultaneity among receivers to eliminate sender-side MAC jitter.
  - **FTSP (Flooding Time Synchronization Protocol):** Uses MAC-layer timestamping + linear regression to correct clock drift across multi-hop trees.
- **Duty Cycling (e.g., S-MAC / B-MAC / Low-Power Listening):** Coordinates periodic sleep/wake intervals so radios aren't burned by **idle listening** (which consumes nearly as much power as receiving).

---

## How Indy Could Twist This on the Final ("Algorithm Twists" & Exam Traps)

### Twist 1: AFS Client Reboot / Partition Lost Callback vs. Vice Server Reboot vs. NFS Server Reboot
- **The Twist:** *"Client C2 caches file `F`, then either (a) C2 reboots, (b) a network partition drops `Vice`'s callback-break message, or (c) the server reboots mid-read. Compare NFS vs. AFS."*
- **Exact Answer:**
  - **NFS server reboot mid-read:** Seamless — server is stateless, client retries idempotent `read(fh, offset, count)` (hard mount blocks until server returns). Only *unflushed server delayed-writes* are lost (HW4 P10 Configs B/C).
  - **AFS client (`Venus`) reboot:** Disk cache survives, **but** `Venus` cannot assume callbacks survived downtime → marks all cached files **suspect** and must send timestamp/callback revalidation RPCs to `Vice` on next `open()`.
  - **AFS partition drops callback break:** While partitioned, `Venus` could serve stale data until its server-probe/callback timeout expires; upon healing, `Venus` detects server disconnect and revalidates before trusting cached files.
  - **AFS `Vice` server reboot:** Because callback promises live in volatile server RAM, `Vice` loses its callback table → requires volume/client callback reset & revalidation (far heavier recovery than NFS).

### Twist 2: NFS Freshness Interval `t` Extremes + Server Delayed-Write Trap
- **The Twist:** *"What happens if NFS freshness interval `t` is set to `0` vs. `1 hour`? And what if `t = 30s`, client opens a file at `t=0`, server uses delayed writes and crashes at `t=39s`?"*
- **Exact Answer:**
  - **`t = 0`:** Every single access fails `T - Tc < 0` → forces a `getattr` RPC to the server on **every read**! Minimizes staleness (stronger consistency), **destroys scalability** (floods server CPU).
  - **`t = 1 hour`:** Almost zero `getattr` RPCs (great performance), **terrible staleness** — another client's updates remain invisible for up to 1 hour.
  - **Crash + Delayed Write (HW4 P10 trap!):** Even if C2 read the new data `"CLIENT1_DATA"` at `t=37s` from `S`'s RAM, once `S` crashes at `t=39s` without flushing to disk, `S` rolls back to `"ORIGINAL"` (`Tm_s` reverts to `t=0`). When C2's TTL expires at `t=70s`, `Tm_client (4) != Tm_server (0)`, so C2 **overwrites its newer cached copy with the older `"ORIGINAL"`** — time appears to move backward!

### Twist 3: DSM Write-Invalidate → Write-Update Switch & Invalid-State Traps
- **The Twist:** *"(a) Give a workload where Write-Update beats Write-Invalidate and one where it hurts. (b) Spot ALL errors in: `P1 and P2 hold page X in W mode, and P4 is owner`."*
- **Exact Answer:**
  - **Write-Update wins:** Heavy active sharing / lots of processes writing the same pages concurrently — specifically with **small writes** on **large pages** when sending diffs (L25.A), or with **small pages** when multicasting whole pages (corrected 2026-12-11: was "large page" only; source T2, CS 425 FinalQuizNotes Q26, Week13/Gen/FinalQuizNotes.md#L247-L255) — avoids repeated full-page invalidation + full-page re-fetch thrashing.
  - **Write-Update hurts:** A single process performs 1,000 sequential writes to a page before anyone else reads it — Update wastes 1,000 network multicasts, whereas Invalidate pays **1** invalidation up front and does all 1,000 writes locally!
  - **Invalid-state spotting (HW4 P8c exact trap!):** Never miss *multiple* errors! `P1, P2 in W; P4 is owner` has **TWO** errors: (1) violates SWMR (two writers simultaneously), AND (2) owner mismatch (the sole `W` holder must be the owner, yet `P4` isn't even a valid holder). Also watch for HW4 P8a (`P3` in `R` while `P4` in `W` → violates SWMR).

### Twist 4: TAG In-Network Aggregation — `MEDIAN` vs. `AVG` & Duplicate Sensitivity
- **The Twist:** *"You run `SELECT AVG(temp)` vs. `SELECT MEDIAN(temp)` on a 1,000-mote tree. How do internal nodes aggregate each, and what breaks if a parent tries to average its children's averages or if packets take two paths?"*
- **Exact Answer:**
  - **`AVG` (Algebraic):** Internal nodes **CANNOT** simply average their children's averages (weighted bias bug when subtrees have unequal sizes!). Instead, each node forwards **`(sum, count)`**, merges by `(sum1+sum2+local, cnt1+cnt2+1)`, and only the root computes `sum / count`. Constant packet size $O(1)$ → huge energy savings!
  - **`MEDIAN` (Holistic):** No fixed-size partial summary suffices for an exact median; internal nodes must concatenate and forward **all raw subtree values** ($O(N)$ payload near the root), destroying energy efficiency and exhausting 4 KB SRAM!
  - **Multi-path routing:** Safe for `MIN`/`MAX` (duplicate-insensitive), **corrupts** `SUM`/`COUNT`/`AVG` (duplicate-sensitive → double-counts nodes reachable via multiple parents).

### Twist 5: The "Stateless & Idempotent" Double Trap (NFS Descriptors + Concurrent Retries)
- **The Twist:** *"(a) Since NFS clients use Unix file descriptors and `lseek`, why is NFS still stateless? (b) Since `write(fh, offset=0, "X")` is idempotent, does at-least-once RPC retry guarantee linearizability?"*
- **Exact Answer:**
  - **(a)** File descriptors and read-write pointers live purely in the **client kernel's VFS layer**; the server receives only stateless `(file_handle, absolute_offset, data)` RPCs.
  - **(b) NO (HW4 P5 trap!):** An absolute-offset write is only idempotent **in isolation**. With concurrent writers (`C1: W(x=2)` succeeds, ACK lost → `C2: R(x)=2, W(x=3)` → `C1` retries `W(x=2)` → `C2: R(x)=2`), the retried write overwrites `C2`'s newer write, making one logical write appear to happen **twice** — violating **both Linearizability and Sequential Consistency** ([HW4 P5 Research](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Research_and_Example_Answers.md#L109-L132))!

---

## Local Note Gaps & Gotchas

Flagged discrepancies and omissions across the Week 12 local files so you don't get blindsided:

1. **Sensor Networks Lecture Notes Split (`Lec4SensorsAndTheirNetworks.md` vs. `cs425-w12-dfs-dsm-sensor-networks.md`):**
   - [Lec4SensorsAndTheirNetworks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%203%20Sensor%20Networks/Lec4SensorsAndTheirNetworks.md) omits **TinyOS / nesC** completely (commands/events/tasks, 178-byte footprint, static allocation), whereas [cs425-w12-dfs-dsm-sensor-networks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/cs425-w12-dfs-dsm-sensor-networks.md#L39) includes them from L25.B. Make sure to study TinyOS from Section 3.2 above!
   - **Neither** local Week 12 file details **Directed Diffusion** (interests/gradients/reinforcement), **TAG's formal aggregate taxonomy** (distributive vs. algebraic vs. holistic `MEDIAN`), or **localization / time sync (RBS/FTSP) / duty cycling**. These are primary WSN concepts included in Section 3 above for completeness, but note that Indy's L25.B exam questions historically hammer **radio TX vs. CPU energy, tree in-network aggregation, self-organization, and TinyOS commands/events/tasks**.

2. **DFS Omissions in `Lec2NFSAndAFS.md`:**
   - [Lec2NFSAndAFS.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%201%20Distributed%20File%20Systems/Lec2NFSAndAFS.md) does not mention **`bio-daemons`** (read-ahead / delayed-write), **Hard vs. Soft mounts**, **UFIDs / Flat File + Directory Service split**, **NFSv4's shift to stateful leases**, or **GFS/HDFS** (GFS is briefly covered in [cs425-w12-dfs-dsm-sensor-networks.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/cs425-w12-dfs-dsm-sensor-networks.md#L25)). All are filled in above.
   - **Subtle NFSv3 `open()` Revalidation Nuance:**
     - [QuizNotes.md Q7–Q8](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Gen/QuizNotes.md#L63-L80) uses the pure `(T - Tc < t) OR (Tm_c == Tm_s)` rule (no reopen mentioned).
     - [HW4 P10](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Instructions.md#L148-L152) explicitly states *"Without closing/reopening `fd2`"* at `t=5s` (so TTL applies → stale `"ORIGINAL"`), while `t=37s` and `t=70s` both exceed `TTL=30s` AND reopen the file (so both rules agree).
     - *Exam rule of thumb:* **Always check `T - Tc < t` first** unless the prompt explicitly states close-to-open revalidation on `open()`.

3. **DSM Omissions in `Lec3DistributedSharedMemory.md`:**
   - [Lec3DistributedSharedMemory.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Lesson%202%20Distributed%20Shared%20Memory/Lec3DistributedSharedMemory.md) omits **thrashing** by name, IVY's **Dynamic Distributed Manager (`probOwner` chains)**, and the **relaxed consistency models (PRAM, Weak, Release `acquire`/`release`, Entry)** — all covered in the Master Table and Section 2 above.

4. **HW4 Alignment:**
   - HW4 **Problem 8** (DSM Invalidate) and **Problem 10** (NFSv3 Client & Server Caching) are **direct Week 12 problems** (and HW4 **Problem 5** links directly to Week 12's idempotence/retry concept). Reviewing [HW4 Research_and_Example_Answers.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week12/Homework4/Research_and_Example_Answers.md) for P5, P8, and P10 is mandatory high-ROI final prep.
