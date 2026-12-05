---
title: MP2 Fault-Tolerant Key-Value Store Implementation Plan
status: ready
updated: 2026-12-05
project: Distributed Systems - CS425/Programming/MP2/mp2
---

## TL;DR

Implement the fault-tolerant distributed key-value store in `MP2Node.{h,cpp}` on top of the CS425 three-layer simulation framework (`Application` → `MP1Node`/`MP2Node` → `EmulNet`). The implementation uses a typed in-memory store (`map<string, StoredEntry>`), a per-transaction coordinator state machine (`map<int, Transaction>`) with quorum (`>= 2`) and fixed tick timeouts, latest-timestamp-wins read resolution over starter `Message` serialization, and a zero-contention new-PRIMARY-only ring-scan stabilization protocol. Success means passing `./KVStoreTester.sh` at `90 / 90` consistently across repeated stress runs and passing AddressSanitizer/UBSan checks with zero edits outside `MP2Node.{h,cpp}` and `MP1Node.{h,cpp}`.

## Problem Statement

The MP2 workspace under `Distributed Systems - CS425/Programming/MP2/mp2/` has been extracted from the Fall 2020 Coursera Lab container and prepared with the user's working `MP1Node.{h,cpp}` from MP1. Currently, `MP2Node.cpp` contains only the starter skeleton:

- `updateRing()` fetches and sorts `curMemList` but never updates `this->ring`, detects changes, or triggers `stabilizationProtocol()`.
- `clientCreate`, `clientRead`, `clientUpdate`, `clientDelete`, `createKeyValue`, `readKey`, `updateKeyValue`, `deletekey`, and `stabilizationProtocol` are unimplemented stubs.
- `checkMessages()` dequeues messages from `memberNode->mp2q` and discards them without dispatching or checking transaction quorums/timeouts.

Running `./KVStoreTester.sh` currently compiles and executes cleanly against the 4 test suites (`create.conf`, `delete.conf`, `read.conf`, `update.conf`), scoring `0 / 90`.

## Requirements

### Functional Requirements

1. **Consistent-hashing ring maintenance (`updateRing`)**: Synchronize `this->ring` every tick from `MP1Node`'s membership list, defensively ensuring the local node is included and duplicate addresses are removed before sorting by `Node::operator<`. Detect membership changes against the previous `this->ring`, and invoke `stabilizationProtocol()` whenever the ring changes and local storage is non-empty.
2. **Client / coordinator CRUD (`clientCreate`, `clientRead`, `clientUpdate`, `clientDelete`)**: Allocate a unique transaction ID (`++g_transID`), resolve the 3 target replicas (`PRIMARY`, `SECONDARY`, `TERTIARY`) via `findNodes(key)`, send the corresponding `Message` via `emulNet->ENsend`, and record an active `Transaction` entry with `startTime = par->getcurrtime()`. If `findNodes(key)` returns fewer than 3 nodes, log coordinator failure immediately.
3. **Server / replica CRUD (`createKeyValue`, `readKey`, `updateKeyValue`, `deletekey`)**: Store, read, update, and delete `{value, timestamp, replica}` records in a typed `map<string, StoredEntry>` store. `createKeyValue` upserts or inserts cleanly; `readKey` returns a serialized `Entry` string on hit or `""` on miss; `updateKeyValue` and `deletekey` return `false` if the key does not exist.
4. **Replica message handling & logging (`checkMessages`)**: For client `CREATE`, `READ`, `UPDATE`, and `DELETE` messages (`transID != -1`), execute the server CRUD operation, write the exact replica log (`isCoordinator = false`) via `Log::log*Success` / `Log::log*Fail` (logging raw `value`, never the serialized `Entry`, on `logReadSuccess`), and reply to `msg.fromAddr` with `REPLY` (boolean success) or `READREPLY` (serialized `Entry` on hit, `""` on miss).
5. **Coordinator quorum, read resolution, and timeouts (`checkMessages`)**:
   - Tally replies per active `transID`; ignore replies for unknown or already-resolved `transID`s.
   - For `READREPLY`: non-empty payloads parse via `Entry(msg.value)` and count as successes; track the candidate with the highest `timestamp`. Empty payloads count as explicit failures.
   - Resolve and log coordinator success (`isCoordinator = true`) as soon as `successCount >= 2` (for `READ`, log the winning latest-timestamp raw value), then erase the transaction.
   - Resolve and log coordinator failure (`isCoordinator = true`) as soon as `failCount >= 2` **or** `(par->getcurrtime() - tx.startTime) >= TX_TIMEOUT` (fixed `10–15` ticks, e.g. `12`), then erase the transaction.
6. **Fault-tolerant stabilization (`stabilizationProtocol`)**: On ring changes when local storage is non-empty, scan every locally stored key, compute `owners = findNodes(key)` on the new ring, and **only if `owners[0]` matches `this->memberNode->addr`** (this node is the new `PRIMARY`), set the local copy's role to `PRIMARY` and send silent stabilization `CREATE` messages (`transID = -1`, payload carrying `Entry(value, timestamp, targetReplica).convertToString()`) to `owners[1]` (`SECONDARY`) and `owners[2]` (`TERTIARY`).
7. **Silent stabilization ingestion (`checkMessages`)**: When receiving `CREATE` with `transID == -1`, parse the serialized `Entry` (preserving original write timestamp), upsert `{value, timestamp, replica}` into local storage (updating if missing or if the incoming timestamp is `>=` the stored timestamp, and updating `replica` role), without writing CRUD logs to `dbg.log` and without sending a `REPLY`.

### Non-Functional Requirements

8. **Test suite score**: Achieve `90 / 90` on `./KVStoreTester.sh` (`create`: 3/3, `delete`: 7/7, `read`: 40/40, `update`: 40/40).
9. **Determinism & reliability**: Pass `90 / 90` on 20 consecutive runs of `./KVStoreTester.sh` (exercising randomized keys and randomized coordinator selections via `srand(time(NULL))`) with zero crashes or flaky failures.
10. **Memory safety**: Run all 4 testcases cleanly under `-fsanitize=address,undefined` with zero sanitizer findings and zero new compiler warnings in `MP2Node.{h,cpp}`.
11. **Autograder MP1 interoperability**: `MP2Node` must work both with the local `MP1Node.{h,cpp}` and with the Coursera autograder's optional staff reference `MP1Node`.

## Constraints

- **Allowed files**: Only `MP2Node.h`, `MP2Node.cpp`, `MP1Node.h`, and `MP1Node.cpp` may be modified. Do not modify or add any other files (`Makefile`, `Message.*`, `Entry.*`, `HashTable.*`, `Application.*`, `Log.*`, `KVStoreTester.sh`, `gdb.conf`, `submit.py`).
- **Language & build**: Must compile cleanly under C++11 (`-std=c++11 -Wall -Wno-format-security -g`) via `make clean && make` on both macOS Clang (local) and Linux GCC (Theia/autograder).
- **Starter code errata**: Ignore dead starter symbols (`Application::JOINADDR`, `MP1Node::nodeStart`'s `servaddrstr`, and `Application::getjoinaddr()`).
- **Timing bounds from `Application.h`**: `INSERT_TIME = 100`, `TEST_TIME = 150`, `FIRST_FAIL_TIME = 25` (`t=175`), `STABILIZE_TIME = 50` (`t=225`, `t=275`), `LAST_FAIL_TIME = 10` (`t=285`), `TOTAL_RUNNING_TIME = 700`. Coordinator timeout must exceed normal `EmulNet` round-trip (~2–4 ticks) and finish well inside `STABILIZE_TIME` (`50` ticks); `12` ticks satisfies both constraints.
- **Exact log contract from `KVStoreTester.sh`**:
  - `create.conf`: exactly `4` `create success` lines per key (3 replicas + 1 coordinator).
  - `delete.conf`: exactly `4` `delete success` lines per valid key; exactly `4` `delete fail` lines for `invalidKey`.
  - `read.conf` / `update.conf`: Test 2 (1 failure) expects exactly `3` successes; Test 3 Part 1 (2 failures) expects exactly `1` fail line (coordinator only; surviving replica logs success); Tests 1, 3 Part 2, 4 expect `3` or `4` successes; Test 5 expects `3` or `4` fails.
- **Local macOS environment**: `gdb` is not installed locally (`-g` flag requires Linux/Theia); `realpath: crash_backtrace.log` warning from `KVStoreTester.sh` line 113 is harmless on non-`-g` runs.

## Key Decisions

> **Decision:** Track in-flight coordinator operations using a single `Transaction` struct stored in `map<int, Transaction>` inside `MP2Node`.
> **Rationale:** Keeps all per-`transID` state (op type, key, value, start tick, success/fail counters, and latest read candidate) cohesive in one state machine without introducing an extra wrapper class or scattering state across parallel maps.
> **Alternatives considered:** Separate `Coordinator`/`TransactionTracker` helper class inside `MP2Node.{h,cpp}`; keeping the starter `map<int, Message> transMap` plus parallel tracking maps.

> **Decision:** Use a custom typed `map<string, StoredEntry>` store (`{value, timestamp, replica}`) internally while keeping the provided `Message` class for wire serialization.
> **Rationale:** Eliminates stringly-typed storage re-parsing on every read/stabilize and avoids `HashTable::create()`'s silent no-overwrite quirk (`std::map::emplace`), while avoiding custom wire-parsing bug risk. `MP2Node::ht` is private and unused outside `MP2Node`, and the specification explicitly permits a custom internal store.
> **Alternatives considered:** Using provided `HashTable` + `Entry` + `Message` directly with an overwrite guard; building both a custom store and a custom wire protocol inside `MP2Node.{h,cpp}`.

> **Decision:** Resolve quorum `READ` values using latest-timestamp-wins, transporting a serialized `Entry` string (`value:timestamp:replica`) in `READREPLY` (and `""` on miss), while logging raw `value` in `dbg.log`.
> **Rationale:** Guarantees the coordinator returns the freshest value if quorum replicas ever diverge after partial writes or stabilization, without changing `Message`'s wire format (`:` inside `Entry` does not collide with `::` in `Message`).
> **Alternatives considered:** Majority value agreement on raw value strings in `READREPLY`; taking the first 2 non-empty raw replies without timestamp comparison.

> **Decision:** Detect coordinator transaction failures via a fixed tick timeout (`10–15` ticks, concrete target `12` ticks) scanned on every `checkMessages()` call, combined with immediate early-fail when `2` explicit failure replies arrive.
> **Rationale:** Resolves invalid-key requests in ~2–4 ticks and crashed-replica quorum failures (Test 3 Part 1) well before `STABILIZE_TIME` (`50` ticks), while remaining completely decoupled from potentially stale local membership views.
> **Alternatives considered:** Timeout-only without early-fail on explicit failure replies; membership-aware early failure inspection against `this->ring`.

> **Decision:** Implement stabilization ownership via a new-PRIMARY-only ring scan: on a ring change, scan local storage and run `findNodes(key)` on the new ring; only if `owners[0] == self`, update the local entry's role to `PRIMARY` and push `SECONDARY`/`TERTIARY` copies to `owners[1]` and `owners[2]`.
> **Rationale:** `owners[0]` is unique for every key, so at most one surviving node pushes replicas under any 1- or 2-replica failure combination (primary, secondary, or tertiary), giving zero contention in a single uniform loop that is resilient to `ReplicaType` tag drift.
> **Alternatives considered:** Neighbor-delta case-splitting using `hasMyReplicas` and `haveReplicasOf`; having all surviving replicas push missing copies.

> **Decision:** Send stabilization copies as silent upserts using sentinel `transID = -1` (no `Log::logCreate*` calls, no `REPLY` messages), preserving the original write timestamp via serialized `Entry` payload and keeping existing local keys (no key pruning).
> **Rationale:** Guarantees zero pollution of `dbg.log` CRUD counts, makes refreshes idempotent without overwriting newer writes, and avoids any risk of prematurely dropping valid keys during transient stale-ring views (MP2 testcases only fail nodes after `INSERT_TIME = 100`).
> **Alternatives considered:** Silent upsert with pruning of keys no longer owned; reusing logged `clientCreate` / normal `CREATE` messages.

> **Decision:** Make `updateRing()` defensive against MP1 membership list differences by ensuring the local node is included and deduplicating addresses before sorting.
> **Rationale:** Guarantees identical ring behavior whether running locally with the user's `MP1Node` or on the autograder with the staff reference `MP1Node`.
> **Alternatives considered:** Assuming the user's `MP1Node` exact `memberList` invariants with no guards.

> **Decision:** Verify locally with incremental phase-by-phase `./KVStoreTester.sh` runs, a 10–20x consecutive stress loop, and an AddressSanitizer/UBSan pass before optional Linux/Theia sanity check and submission.
> **Rationale:** `Application.cpp` seeds RNG with `time(NULL)` and the autograder runs multiple times; repeated runs plus sanitizers catch intermittent crashes and edge-case timing/memory bugs that caused local-vs-autograder mismatches in Fall 2020.
> **Alternatives considered:** Stress loop without sanitizers; single passing `./KVStoreTester.sh` run before submitting.

## Deferred

- **Key pruning on dynamic node joins**: Not implemented in this pass since MP2 testcases only introduce nodes before `INSERT_TIME = 100` and only inject failures afterward.
- **Real distributed port (spec Section 7)**: Replacing `EmulNet` with real sockets/multithreading across multiple machines is out of scope for the graded deliverable.
- **Local GDB `-g` runs**: Deferred to Theia Linux workspace if needed, since `gdb` is unavailable locally on Apple Silicon macOS.

## Implementation Phases

### Phase 1: Core Data Structures, Typed Storage, and Defensive Ring

**Objective:** Establish `MP2Node`'s internal types (`StoredEntry`, `Transaction`), typed local store, server-side CRUD primitives, and defensive `updateRing()` skeleton.

**Tasks:**
1. Update `MP2Node.h`:
   - Add `struct StoredEntry { string value; int timestamp; ReplicaType replica; };`.
   - Add `struct Transaction` holding `int transID; MessageType type; string key; string value; int startTime; int successCount; int failCount; string bestValue; int bestTimestamp; bool hasValidRead;`.
   - Add `static constexpr int TX_TIMEOUT = 12;` and `static constexpr int STABILIZE_TRANS_ID = -1;`.
   - Add `map<string, StoredEntry> store;` and `map<int, Transaction> activeTransactions;`, plus small private helpers (`bool isSameNode(const Node& a, const Node& b) const`, `bool hasRingChanged(const vector<Node>& nextRing) const`, `void upsertReplica(const string& key, const string& value, int timestamp, ReplicaType replica)`, `void sendMessage(Address* toAddr, Message& msg)`, `void logCoordinatorResult(const Transaction& tx, bool success)`).
2. Implement `updateRing()` in `MP2Node.cpp`:
   - Call `getMembershipList()`.
   - Defensively ensure `memberNode->addr` is present and deduplicate nodes by address string before `sort(curMemList.begin(), curMemList.end())`.
   - Compare `curMemList` against `this->ring`; if different, assign `this->ring = curMemList`, and if `!store.empty()`, call `stabilizationProtocol()`.
3. Implement server-side CRUD methods in `MP2Node.cpp`:
   - `createKeyValue(key, value, replica)`: insert/overwrite `store[key] = {value, par->getcurrtime(), replica}`; return `true`.
   - `readKey(key)`: if found in `store`, return `Entry(it->second.value, it->second.timestamp, it->second.replica).convertToString()`; else return `""`.
   - `updateKeyValue(key, value, replica)`: if not found, return `false`; otherwise update `value`, `timestamp = par->getcurrtime()`, `replica` and return `true`.
   - `deletekey(key)`: erase from `store` and return `true` if erased, else `false`.
   - `upsertReplica(key, value, timestamp, replica)`: if missing, insert `{value, timestamp, replica}`; if present and `timestamp >= it->second.timestamp`, update `value`/`timestamp`/`replica`, else only update `replica` role.

**Acceptance Criteria:**
- `make clean && make` compiles and links `Application` with zero errors and zero new warnings in `MP2Node.{h,cpp}`.
- `MP2Node` builds cleanly with no uninitialized members or missing return statements.

---

### Phase 2: Client/Coordinator CRUD, Message Dispatch, Quorum & Timeouts

**Objective:** Implement end-to-end client-side and server-side CRUD with quorum (`>= 2`), latest-timestamp read resolution, early-fail, and fixed-tick timeout handling.

**Tasks:**
1. Implement `clientCreate`, `clientRead`, `clientUpdate`, `clientDelete` in `MP2Node.cpp`:
   - Increment `g_transID` and call `findNodes(key)`.
   - If `replicas.size() < 3`, immediately log coordinator fail for the operation and return.
   - Construct the `Message` (`CREATE` and `UPDATE` pass `PRIMARY`/`SECONDARY`/`TERTIARY` per replica index `0`/`1`/`2`; `READ` and `DELETE` pass `key`) and send via `emulNet->ENsend(&memberNode->addr, replicas[i].getAddress(), msg.toString())`.
   - Insert initialized `Transaction` into `activeTransactions[transID]` with `startTime = par->getcurrtime()`.
2. Implement replica request handling in `checkMessages()`:
   - Parse `Message msg(message)` for every queued entry in `memberNode->mp2q`.
   - For `CREATE`: if `msg.transID == STABILIZE_TRANS_ID`, parse `Entry e(msg.value)` and call `upsertReplica(msg.key, e.value, e.timestamp, msg.replica)` silently (no log, no reply). Otherwise call `createKeyValue`, log server result (`isCoordinator = false`), and send `Message(msg.transID, memberNode->addr, REPLY, ok)`.
   - For `READ`: call `string encoded = readKey(msg.key)`; if non-empty, parse `Entry e(encoded)` and call `log->logReadSuccess(&memberNode->addr, false, msg.transID, msg.key, e.value)`, else call `log->logReadFail(&memberNode->addr, false, msg.transID, msg.key)`. Send `Message(msg.transID, memberNode->addr, encoded)`.
   - For `UPDATE`: call `updateKeyValue`, log server success/fail (`isCoordinator = false`), and send `REPLY`.
   - For `DELETE`: call `deletekey`, log server success/fail (`isCoordinator = false`), and send `REPLY`.
3. Implement coordinator reply handling & timeout sweep in `checkMessages()`:
   - For `REPLY`: look up `msg.transID` in `activeTransactions` (ignore if missing). Increment `successCount` or `failCount`. If `successCount >= 2`, log coordinator success and erase; else if `failCount >= 2`, log coordinator fail and erase.
   - For `READREPLY`: look up `msg.transID` in `activeTransactions` (ignore if missing). If `msg.value.empty()`, increment `failCount`; else parse `Entry e(msg.value)`, increment `successCount`, and update `bestValue`/`bestTimestamp` if `!hasValidRead || e.timestamp >= bestTimestamp`. Resolve & erase on `successCount >= 2` (logging `bestValue`) or `failCount >= 2`.
   - After draining `memberNode->mp2q`, iterate `activeTransactions` safely (erasing via returned iterator) and for any entry with `par->getcurrtime() - tx.startTime >= TX_TIMEOUT`, log coordinator fail and erase.

**Acceptance Criteria:**
- `./KVStoreTester.sh` passes `CREATE TEST` (`3 / 3`) and `DELETE TEST` (`3 / 3` + `4 / 4`).
- `./KVStoreTester.sh` passes `READ TEST` Tests 1 (`3/3`), 2 (`9/9`), 3 Part 1 (`9/9`), 4 (`6/6`), 5 (`3/3`) and `UPDATE TEST` Tests 1 (`3/3`), 2 (`9/9`), 3 Part 1 (`9/9`), 4 (`6/6`), 5 (`3/3`) (at least `70 / 90` before stabilization; Test 3 Part 2 awaits Phase 3).

---

### Phase 3: New-PRIMARY-Only Stabilization Protocol

**Objective:** Restore 3 replicas after any 1- or 2-replica failure without contention or log pollution.

**Tasks:**
1. Implement `stabilizationProtocol()` in `MP2Node.cpp`:
   - If `ring.size() < 3`, return.
   - Iterate over `for (auto& kv : store)`:
     - Compute `vector<Node> owners = findNodes(kv.first)`.
     - If `owners.size() < 3` or `owners[0].getAddress()->getAddress() != memberNode->addr.getAddress()`, skip.
     - Set `kv.second.replica = PRIMARY`.
     - For `idx` in `{1, 2}` (`targetReplica = idx == 1 ? SECONDARY : TERTIARY`):
       - Serialize `Entry(kv.second.value, kv.second.timestamp, targetReplica).convertToString()`.
       - Send `Message(STABILIZE_TRANS_ID, memberNode->addr, CREATE, kv.first, serializedEntry, targetReplica)` to `owners[idx].getAddress()`.
2. Run `./KVStoreTester.sh -v` and inspect `dbg.log` for Test 3 Part 2 on both `read.conf` and `update.conf` to verify stabilization completes cleanly before `t = 275` and produces no extra `create success` entries or over-replication.

**Acceptance Criteria:**
- `./KVStoreTester.sh` reports `ESTIMATED OVERALL GRADE: 90 / 90`.
- Zero crashes or abnormal exits across all 4 `.conf` suites.

---

### Phase 4: Hardening, Sanitizers, and Submission Readiness

**Objective:** Eliminate intermittent RNG/timing bugs and hidden memory errors before submitting to Coursera.

**Tasks:**
1. Run a 20x consecutive stress loop of `./KVStoreTester.sh` (sleeping 1s between runs if needed so `srand(time(NULL))` picks distinct seeds) and confirm every single run scores `90 / 90`.
2. Build a temporary sanitizer binary (without modifying `Makefile`, e.g., `make clean && make CFLAGS="-Wall -Wno-format-security -g -std=c++11 -fsanitize=address,undefined"`) and run `./Application ./testcases/{create,delete,read,update}.conf`, confirming zero ASan/UBSan errors; then restore a clean normal build (`make clean && make`).
3. Verify only `MP2Node.{h,cpp}` and `MP1Node.{h,cpp}` differ from the starter template in `backups/mp2-starter-template-20201126d.zip`.
4. (Optional Linux sanity check) Upload `MP2Node.{h,cpp}` (and `MP1Node.{h,cpp}`) to Theia `~/lab-workspace/mp2`, run `./KVStoreTester.sh -g`, and submit via `python3 ./submit.py` (either locally or from Theia) with a fresh Coursera submission token.

**Acceptance Criteria:**
- 20/20 consecutive runs of `./KVStoreTester.sh` score `90 / 90`.
- All 4 testcases exit `0` under ASan/UBSan with zero reported issues.
- Clean `make clean && make` passes with zero errors and no modified files outside `MP1Node.{h,cpp}` and `MP2Node.{h,cpp}`.

## Testing Strategy

- **Unit/suite runner**: `./KVStoreTester.sh` (use `-v` for verbose stdout/stderr) in `Distributed Systems - CS425/Programming/MP2/mp2/`.
- **Targeted testcase runs**: `./Application ./testcases/{create,delete,read,update}.conf` followed by inspecting `dbg.log`.
- **Flakiness guard**: 20x loop with distinct `time(NULL)` seeds because `Application::initTestKVPairs()` and `findARandomNodeThatIsAlive()` randomize keys and coordinators.
- **Memory safety**: Temporary ASan/UBSan build flag pass locally; optional Linux GCC + `./KVStoreTester.sh -g` check in Theia before final submission.

## Reference Files

- `Distributed Systems - CS425/Programming/MP2/mp2/MP2Node.h`
- `Distributed Systems - CS425/Programming/MP2/mp2/MP2Node.cpp`
- `Distributed Systems - CS425/Programming/MP2/mp2/Message.h` & `Message.cpp`
- `Distributed Systems - CS425/Programming/MP2/mp2/Entry.h` & `Entry.cpp`
- `Distributed Systems - CS425/Programming/MP2/mp2/Log.h` & `Log.cpp`
- `Distributed Systems - CS425/Programming/MP2/mp2/Node.h` & `Node.cpp`
- `Distributed Systems - CS425/Programming/MP2/mp2/Application.h` & `Application.cpp`
- `Distributed Systems - CS425/Programming/MP2/mp2/KVStoreTester.sh`
- `Distributed Systems - CS425/Programming/MP2/docs/misc/mp2-starter-code-errata.md`

## Progress

- [ ] Phase 1: Core Data Structures, Typed Storage, and Defensive Ring (`MP2Node.h`, `updateRing`, server CRUD)
- [ ] Phase 2: Client/Coordinator CRUD, Message Dispatch, Quorum & Timeouts (`client*`, `checkMessages`)
- [ ] Phase 3: New-PRIMARY-Only Stabilization Protocol (`stabilizationProtocol`, `90 / 90` on `KVStoreTester.sh`)
- [ ] Phase 4: Hardening, Sanitizers, and Submission Readiness (20x stress loop, ASan/UBSan, file-scope check)

## Cold-start

> Read `Distributed Systems - CS425/Programming/MP2/docs/artifacts/mp2-kv-store-implementation.md` and continue from the plan. Honor all Constraints and Key Decisions; do not re-open or re-litigate them. Start at the first incomplete Progress item / Phase, updating the Progress checklist and frontmatter `status`/`updated` as phases complete. Stop to ask only if an unexpected blocker contradicts a constraint or settled decision, and do not begin implementing unless the user has explicitly instructed you to build.
