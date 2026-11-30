# Quiz notes

## 1. Election in Google's Chubby system uses a concept known as a "Master lease". How is a master lease best explained?

**Context.** In Google's Chubby, replicas elect a master via Paxos and grant it a time-bounded master lease—a promise not to elect another leader for a minimum duration. While alive, the master renews the lease to stay leader; if it fails, replicas wait for the lease to expire before electing a new master.

**Correct answer.** Once a leader is elected, other processes promise to consider it leader for a minimum time, after which, if the leader remains alive, it can renew the master lease and thus remain leader.

**Why.** A master lease guarantees a minimum leadership interval that the leader can renew as long as it remains alive. The leader is not forced to give up leadership when the lease period ends (ruling out the option that it is forced to step down), leadership is not permanent since a failed master loses leadership once its lease expires (ruling out being elected forever), and Chubby uses quorum/Paxos election with leases rather than a token passed around a virtual ring.

---

## 2. What does the I in ACID stand for?

**Context.** ACID defines four transactional guarantees: Atomicity (all-or-nothing), Consistency (preserving data invariants), Isolation (shielding concurrent transactions from each other's in-progress state to prevent anomalies such as dirty reads and dirty writes), and Durability (persistence after commit).

**Correct answer.** Transactions must not read or write each other's non-committed updates.

**Why.** Isolation ensures concurrent transactions do not observe or overwrite each other's uncommitted (in-flight) updates. Committing all updates or none of them describes Atomicity, eventual consistency is not an ACID property, and stating that some transactions will eventually be inconsistent and abort is a distractor rather than a definition of isolation.

---

## 4. Distributed graph processing systems (like Pregel) use the Gather-Apply-Scatter paradigm. What does Scatter refer to?

**Context.** Distributed graph processing systems partition vertices across servers and run vertex-centric iterations in three phases: Gather collects and aggregates neighbor values, Apply computes the vertex's new value from its old state and gathered inputs, and Scatter propagates the updated value outward along edges to neighbors.

**Correct answer.** Sending the new value of the vertex to the vertex's neighbors at other servers

**Why.** Scatter pushes a vertex's newly computed value outward to its neighbors across servers for the next iteration. Calculating the new value of the vertex from its old value and neighbor values describes Apply, fetching neighbor values from other servers describes Gather, and fetching the vertex's own value from other servers does not apply because a vertex is hosted on its own server.

---

## 5. A user creates a file F and then hard links it twice from two other directories. Then, the user deletes F from one of these directories. What happens to file F?

**Context.** In Unix/distributed file systems, hard links are directory entries pointing to the same underlying file (inode), which tracks its number of directory entries with a reference count. Creating a file starts the count at 1, each hard link adds 1, each delete subtracts 1, and the file is deleted only when the count reaches 0.

**Correct answer.** Will not be deleted as its reference count now is 2

**Why.** Creating `F` starts its reference count at `1`, adding two hard links brings it to `1 + 2 = 3`, and deleting one directory entry reduces it to `3 - 1 = 2`, so the file is not deleted. Saying its reference count is `1` misses the initial link created with the file itself.

---

## 6. As one takes an extended-ring graph and progressively turns edges into random edges (without changing the number of edges), what happens? (MULTIPLE ANSWERS)

**Context.** In the Watts–Strogatz small-world model, rewiring edges of a regular extended-ring lattice with probability `p` transitions the graph from a regular ring (high clustering coefficient, high average path length) to a random graph (low clustering coefficient, low average path length).

**Correct answers.**
- Clustering coefficient and average path length decrease
- Average path length decreases quickly when only a few edges have been randomized, while clustering coefficient decrease needs more edges to be randomized

**Why.** Transitioning from a regular ring to a random graph decreases both clustering coefficient and average path length overall. Even a few random edges introduce global shortcuts that make average path length drop sharply right away, while most local triangles remain intact until many edges are rewired (creating the small-world regime). Claiming clustering coefficient decreases quickly while average path length needs more randomized edges reverses those two rates.

---

## 7. What security threat does the security policy of integrity combat?

**Context.** In distributed systems security, the CIA triad pairs core security policies with threat classes: Confidentiality with Leakage, Integrity with Tampering, and Availability with Vandalism / Denial of Service (DDoS).

**Correct answer.** Tampering

**Why.** Integrity prevents unauthorized alteration of data and messages, directly countering tampering. Leakage is countered by confidentiality, and DDOS attacks are countered by availability.

---

## 8. Your colleague claims that the following are all security policies and challenges you to find the mechanism among them. Which one is the mechanism?

**Context.** Distributed systems security separates security policy ("what" high-level security properties and goals must hold, such as the CIA triad) from security mechanism ("how" concrete tools, algorithms, or protocols enforce those policies).

**Correct answer.** Encryption

**Why.** Encryption is a concrete technical mechanism (an algorithm/tool used to protect data). Availability, Confidentiality, and Integrity are all high-level security policies from the CIA triad.

---

## 9. How should Alice efficiently create a digital signature of message M?

**Context.** A digital signature combines cryptographic hashing with public-key cryptography so a sender can prove authenticity and message integrity without paying the cost of asymmetric operations over the entire message.

**Correct answer.** Hash M first and then encrypt the hash with Alice's private key.

**Why.** Hashing `M` first produces a short fixed-length digest so the expensive asymmetric step runs only on the hash, and signing the hash with Alice's private key proves only Alice could have produced it while letting anyone verify it with Alice's public key. Encrypting the hash with Alice's public key instead would allow anyone to forge the signature and prevent others from verifying it.

---

## 10. Which of the following is NOT true about Zookeeper?

**Context.** Apache ZooKeeper is a coordination service with a hierarchical, file-system-like znode namespace built on ZAB (ZooKeeper Atomic Broadcast). Separately, the FLP impossibility theorem states that no protocol can solve consensus in an asynchronous distributed system with even one crash failure.

**Correct answer.** It uses Paxos to solve consensus in asynchronous distributed systems.

**Why.** By the FLP impossibility theorem, no protocol—including Paxos—can solve consensus in an asynchronous distributed system (Paxos guarantees safety but not liveness/termination), and ZooKeeper uses ZAB rather than Paxos. The other statements are true: ZooKeeper is used by HBase for coordination, can be used to run leader election, and is organized hierarchically like a file system.

---

## 11. In a system of 10 processes, P1 through P10, leaders are elected by lowest process identifier using the Bully algorithm. The old leader P1 fails, and the only process to detect this failure is P2. What is the number of messages incurred by the Bully algorithm to elect the new leader (not counting messages sent to the failed leader)?

**Context.** In the Bully election algorithm, a process starting an election sends `Election` messages only to higher-priority processes, waits for `OK` replies, and—if none reply—sends a `Coordinator` message to all lower-priority processes. In the best case (second-highest-priority process detects failure), this takes `N - 2` messages.

**Correct answer.** 8

**Why.** Because the lowest ID wins, `P1` has highest priority and `P2` has second-highest. No alive process has higher priority than `P2` (only the failed leader `P1` does, and messages to `P1` are excluded), so `0` `Election` or `OK` messages are exchanged among surviving processes. `P2` becomes leader and sends `Coordinator` to `P3`–`P10`, which is `10 - 2 = 8` messages.

---

## 12. A ring of processes with the node ids 2015, 2001, 2003, 2005, 2002, 2004 in clockwise order is running the Ring Election protocol to elect the highest-id process, initiated by 2003 with no further failures. What is the total number of messages incurred until the protocol terminates?

**Context.** In the Chang–Roberts Ring Election protocol, messages travel clockwise: an `Election` message carries the highest ID seen until the highest-ID process receives its own ID back after a full lap, and then sends an `Elected` message around a full lap until it returns and terminates (`2N + d` total messages for a single initiator at clockwise distance `d` from the max-ID node).

**Correct answer.** 16

**Why.** With `N = 6` nodes in clockwise order (`2015 → 2001 → 2003 → 2005 → 2002 → 2004 → 2015`), the election takes three legs: `4` `Election` messages clockwise from `2003` to `2015` (`2003 → 2005` carrying `2003`, then `2005 → 2002 → 2004 → 2015` carrying `2005`), `6` `Election(2015)` messages for a full clockwise lap from `2015` back to `2015`, and `6` `Elected(2015)` messages for a full clockwise lap from `2015` back to `2015`, giving `4 + 6 + 6 = 16`.

---

## 13. Someone designs a Maekawa-style mutual exclusion system for 5 processes with voting sets P1: {P1,P2,P3}; P2: {P2,P3,P4}; P3: {P3,P4,P5}; P4: {P4,P5,P1}; P5: {P5,P1,P2}. What properties does the resulting algorithm have?

**Context.** In Maekawa's voting-based mutual exclusion algorithm, each process grants at most one vote at a time and enters the critical section only after collecting votes from its entire voting set. Safety (at most one process in the critical section) holds iff every pair of voting sets overlaps; liveness (every requester eventually enters) fails if concurrent requesters can deadlock by splitting votes.

**Correct answer.** Is safe but not live

**Why.** Each voting set has size 3 out of 5 processes, so by the pigeonhole principle (`3 + 3 > 5`) every pair of voting sets overlaps in at least one shared voter, guaranteeing safety. However, basic Maekawa can deadlock when concurrent requesters split votes—for example, all 5 processes requesting at once and each voting for itself (leaving everyone with `1/3` votes), or `P1` holding votes from `P1, P3` while `P2` holds votes from `P2, P4`—so it is not live.

---

## 14. Ricart-Agrawala's algorithm is running in a group of 30 processes P1–P30. No one is in the critical section. Now P4, P5, P10, and P27 simultaneously want to enter the critical section with timestamps 15, 10, 5, 1, respectively. Who enters the critical section first?

**Context.** In Ricart–Agrawala's mutual exclusion algorithm, concurrent critical-section requests are granted in ascending `(timestamp, process ID)` order: the lowest Lamport timestamp wins, and process ID only breaks timestamp ties.

**Correct answer.** P27

**Why.** All four processes enter `WANTED` simultaneously with timestamps `P4: 15`, `P5: 10`, `P10: 5`, and `P27: 1`. Because `P27` has the lowest timestamp (`1`), `P4`, `P5`, and `P10` immediately send `REPLY` to `P27` while `P27` defers replying to them, so `P27` collects all 29 replies and enters first. `P4` has the highest timestamp (`15`) and would enter last.

---

## 15. Is the given real-time execution of transactions T1, T2, and T3 serially equivalent?

**Context.** An interleaving of transactions is serially equivalent (conflict serializable) iff all conflicting pairs of operations—operations from different transactions on the same object where at least one is a `Write`—induce an acyclic precedence graph. `openTransaction`, `commit`, and `Read`–`Read` pairs do not create conflicts.

**Correct answer.** Not serially equivalent because there are conflicting operations that are executed in different orders

**Why.** The schedule has cycles of conflicting operations: on `x`, `T2: Read(x)` precedes `T3: Write(x, 10)` (`T2 → T3`) and then `T3: Write(x, 10)` precedes `T2: Read(x)` (`T3 → T2`); across `x` and `y`, `T1: Read(x)` precedes `T3: Write(x, 10)` (`T1 → T3`) while `T3: Read(y)` precedes `T1: Write(y, 11)` (`T3 → T1`). Saying it is not serially equivalent because `T3` cannot commit before `T1` or `T2` is wrong because commit order by transaction ID does not determine serial equivalence.

---

## 16. Is the given real-time execution of transactions T98 and T99 serially equivalent?

**Context.** Serial equivalence (conflict serializability) depends solely on whether conflicting `Read`/`Write` operations on shared objects form an acyclic conflict graph, independent of when transactions open or commit.

**Correct answer.** Serially equivalent

**Why.** Every conflicting operation of `T99` precedes the conflicting operations of `T98`: on `x`, `T99: Write(x, 22)` precedes `T98: Read(x)` and `T98: Write(x, 0)` (`T99 → T98`); on `y`, `T99`'s `Write(y, 11)`, `Write(y, 55)`, and `Write(y, 77)` all precede `T98: Write(y, 33)` (`T99 → T98`). With only `T99 → T98` and no cycle, the schedule is equivalent to running `T99` then `T98` serially even though `T98` opened and committed first.

---

## 17. With a per-replica availability of 0.95, what is the minimum number of replicas you need in order to get a 5 Nines availability for an object?

**Context.** With `k` independent replicas each having availability `p`, the object is unavailable only if all `k` fail simultaneously, giving availability `1 - (1 - p)^k`. Five Nines availability means `99.999% = 0.99999` (unavailability `<= 10^-5`).

**Correct answer.** 4

**Why.** Per-replica failure probability is `1 - 0.95 = 0.05`, and 5 Nines requires `(0.05)^k <= 0.00001 = 10^-5`. For `k = 3`, `(0.05)^3 = 0.000125 > 0.00001` (availability `0.999875`, too low). For `k = 4`, `(0.05)^4 = 0.00000625 <= 0.00001` (availability `0.99999375 >= 0.99999`), matching `k >= log10(10^-5) / log10(0.05) = -5 / -1.301 ≈ 3.84`, so `k = 4`.

---

## 18. A system like Riak discovers two updates, U1 and U2, to the same key with vector clocks U1: (Server 1: 33, Server 2: 44, Server 3: 55) and U2: (Server 1: 42, Server 2: 45, Server 3: 32). What will the system do?

**Context.** In vector-clock conflict detection (as in Riak), update `A` causally precedes `B` only if every coordinate of `A` is `<=` `B`'s corresponding coordinate (with at least one strictly `<`); otherwise the updates are concurrent and kept as sibling versions.

**Correct answer.** Retain both U1 and U2 as sibling updates

**Why.** Comparing `U1: (33, 44, 55)` and `U2: (42, 45, 32)` component-wise gives `33 < 42` and `44 < 45` (favoring `U2`), but `55 > 32` (favoring `U1`). Neither vector clock dominates the other, so `U1` and `U2` are concurrent and Riak retains both as siblings rather than overwriting either `U1` or `U2`.

---

## 19. A system like Dynamo or Cassandra receives three concurrent updates U1, U2, U3 to the same key with timestamps 40 s, 42 s, and 11 s, and no further updates arrive. What happens?

**Context.** In eventually consistent key-value stores using timestamp-based conflict resolution (such as Cassandra), concurrent writes to the same key are resolved via Last-Write-Wins (LWW), where the update with the highest timestamp wins once updates propagate.

**Correct answer.** The key will reflect U2 eventually.

**Why.** Among `U1: 40 s`, `U2: 42 s`, and `U3: 11 s`, `U2` has the highest timestamp (`42 s`), so under Last-Write-Wins eventual consistency replicas converge to `U2`. Unlike vector-clock sibling systems such as Riak, Cassandra does not store all three concurrent versions for later client-side resolution.

---

## 20. In a system using two-phase commit with timeouts set in seconds, a server S updated by transaction T crashes right after responding Yes in the two-phase commit for T (with fast, reliable message delivery) and is rebooted hours later. What happens?

**Context.** In Two-Phase Commit (2PC), a participant must persist its tentative updates to durable storage before sending `Yes` in Phase 1, and the coordinator commits `T` only if every participating server responds `Yes`.

**Correct answer.** T may be able to commit (after it recovers) if all servers respond with a Yes in the first phase, in which case S can commit its updates after it recovers because it saved these updates before it responded with a Yes.

**Why.** Because `S` crashed after sending `Yes` and messages are delivered quickly and reliably, Phase 1 does not time out waiting for `S` (ruling out aborting due to a Phase 1 timeout on `S`). `T` will not necessarily definitely commit from `S`'s vote alone because another participant could still vote `No` (ruling out definitely committing). If all servers vote `Yes`, `T` commits and `S` can commit its updates upon reboot because it saved them durably before voting `Yes`.

---

## 21. A transaction management system assigns unique alphanumeric names to objects, uses exclusive locking for concurrency control, and restricts transactions to acquire locks only in lexicographically increasing order of object names. Will this system deadlock?

**Context.** Deadlock requires four necessary conditions: exclusive lock modes (mutual exclusion), hold-and-wait, no preemption, and circular wait (a cycle in the wait-for graph). Breaking any one condition prevents deadlock.

**Correct answer.** Not deadlock because it violates the necessary condition that says that there is a circular wait (cycle) in the Wait-for graph

**Why.** Acquiring locks strictly in lexicographically increasing order enforces a global total order so that any transaction waiting on an object `X` can only wait on holders requesting objects strictly greater than `X`, making a cycle in the wait-for graph impossible. Exclusive lock modes and non-preemption still hold, ruling out the options claiming those conditions are violated.

---

## 22. Which of the following ARE TRUE (MULTIPLE answers) in a system using read-write locks, for two transactions T and U?

**Context.** With read–write (shared/exclusive) locks, multiple transactions may hold read locks on the same object concurrently, while a write lock is incompatible with any other transaction's read or write lock on that object. A read lock can be promoted to a write lock only when no other transaction holds a lock on that object.

**Correct answers.**
- If T and U hold read locks on the same object O, and then T releases its lock for O, thereafter U can promote its lock for O to a write mode.
- T and U cannot hold write locks on the same object O simultaneously.

**Why.** Once `T` releases its read lock on `O`, `U` is the sole lock holder and can promote its read lock to a write lock, and exclusive write locks prevent `T` and `U` from holding write locks on `O` simultaneously. Saying `T` and `U` cannot hold read locks simultaneously is false because read locks are shared, and saying `U` can keep its read lock on `O` after `T` promotes to a write lock is false because read and write locks on `O` are incompatible.

---

## 23. A little-endian RPC system is used by a big-endian IBM machine to send an integer reply represented in hexadecimal as BA-98-76-54 (BA is the most significant byte). How are the bytes stored?

**Context.** Endianness defines byte order in memory and marshalled RPC messages: big-endian stores the most significant byte (MSB) at the lowest address, and little-endian stores the least significant byte (LSB) at the lowest address.

**Correct answer.** The IBM machine will store the integer with BA in its lowest addressed byte, while the marshalled RPC message will store 54 in its lowest addressed byte.

**Why.** In `BA-98-76-54`, `BA` is the MSB and `54` is the LSB. The big-endian IBM machine places `BA` at its lowest addressed byte, while the little-endian marshalled RPC message places `54` at its lowest addressed byte. Putting `54` lowest on the IBM machine and `BA` lowest in the RPC message swaps big-endian and little-endian.

---

## 24. In an NFS setup with freshness interval=4 s, a client's cached block has last validated timestamp=12345 s and last modified timestamp=12340 s, while the server's last modified timestamp=12346 s and the client clock reads 12350 s. What will the client do when the block is accessed right now?

**Context.** In NFS client-side caching, a cached block is valid iff either `(T - Tc) < t` (within the freshness interval) or the client's cached last-modified timestamp equals the server's (`Tm,client = Tm,server`).

**Correct answer.** Fetch the block from the server, since the server has the latest timestamped copy.

**Why.** The freshness check fails because `T - Tc = 12350 - 12345 = 5 s >= 4 s`, so the client cannot use its cached copy without contacting the server. Checking the server's last-modified timestamp then shows `Tm,client = 12340 s != 12346 s = Tm,server`, so the cached copy is stale and the client must fetch the block itself (ruling out only fetching the last-modified timestamp without fetching the block).

---

## 25. A distributed shared memory system using the invalidate approach has processes P1–P5. Page P is stored in read mode at P1, P2, and P3, with P2 as owner. What does a read request from P4 result in?

**Context.** In invalidate-based Distributed Shared Memory (single-writer, multiple-reader), multiple processes can hold shared read-only copies of a page concurrently; invalidations occur only on write requests.

**Correct answer.** P4 fetching a copy of P from either P1, P2, or P3, and then P4 can read P concurrently while P1, P2, P3 are reading P

**Why.** Page `P` is already in read mode at `P1`, `P2`, and `P3`, and `P4` is requesting a read, so `P4` fetches a read-only copy and reads concurrently alongside `P1`–`P3`. Invalidating copies at `P1`–`P3` and taking ownership in write mode occurs only on a write request.

---

## 26. When might a distributed shared memory system prefer to use an update approach instead of an invalidate approach? (MULTIPLE ANSWERS)

**Context.** In DSM, the invalidate protocol sends small invalidation messages on writes and transfers the full page on later misses (suffering thrashing under concurrent writers), whereas the update protocol multicasts updates to all copy holders on every write.

**Correct answers.**
- Pages are small.
- Lots of processes write the same pages concurrently.

**Why.** When pages are small, transmitting an updated page costs nearly as little as an invalidation message while avoiding a follow-up page-fault fetch (note that if a system defines update as sending byte-level diffs rather than full pages, large pages would favor update instead due to false sharing under invalidate). When lots of processes write the same pages concurrently, invalidate suffers constant invalidations and ownership thrashing, whereas update keeps copies resident and multicasts updates.

---

## 27. A sensor network uses a spanning tree to aggregate temperature readings to the base station to compute the average of all readings while minimizing energy consumption. What values should each sensor communicate to its parent?

**Context.** In tree-based in-network sensor aggregation (e.g., TAG), each node combines its own reading with its children's partial aggregates and sends up the smallest summary sufficient for the root to compute the exact global metric.

**Correct answer.** Sum of the temperature readings and count of the temperature readings

**Why.** Forwarding `(sum, count)` lets each node merge its children's totals with its own reading and count of `1`, and the base station computes `total sum / total count`. Sending only the subtree average loses subtree weights and yields the wrong global average, sending only the sum omits the denominator, and including standard deviation wastes energy without being needed for the average.

---

## 28. What properties does a power-law graph have? (MULTIPLE ANSWERS)

**Context.** A power-law (scale-free) graph has a degree distribution `N(d) ∝ d^(-α)` (`α > 0`), which decays polynomially rather than exponentially so high-degree hubs occur with non-negligible probability.

**Correct answers.**
- Has a straight downwards sloping line when one plots log(degree d) on horizontal axis vs. log(number of nodes with degree d) on vertical axis
- Has a heavy-tailed degree distribution

**Why.** Taking logs of `N(d) = c * d^(-α)` gives `log N(d) = log c - α log d`, producing a straight downward-sloping line on a log–log plot, while polynomial decay produces a heavy-tailed degree distribution. A straight line on a semi-log plot (`d` vs. `log N(d)`) characterizes an exponential distribution rather than a power law, and a power-law degree distribution does not guarantee high clustering so it is not necessarily a small-world graph.

---

## 29. Under what circumstances is it preferable to serve and cache the entire file rather than split fixed-size blocks of the file? (MULTIPLE ANSWERS)

**Context.** Whole-file serving and whole-file caching (the AFS design, contrasted with block-level NFS) transfer and cache an entire file on `open` and write the whole file back on `close`.

**Correct answers.**
- Most files are small
- There are more file reads than file writes

**Why.** When most files are small, transferring and caching whole files is fast and avoids repeated per-block RPC round trips. When file reads outnumber file writes, cached whole files serve many local reads with relatively few whole-file write-backs and cache invalidations, whereas having more file writes than file reads would repeatedly ship entire files back to the server.

---

## 30. In a public-private key cryptography system, Bob wishes to send a confidential message M to Charlie by encrypting M with K1 and then encrypting the result with K2. What must K1 and K2 be?

**Context.** In public-key cryptography, each principal keeps its private key secret and shares its public key: encrypting with the sender's private key authenticates (signs) the message, and encrypting with the receiver's public key ensures confidentiality so only the receiver can decrypt it.

**Correct answer.** K1 = Bob's private key, K2 = Charlie's public key

**Why.** Bob does not possess Charlie's private key (ruling out any option using Charlie's private key). Encrypting first with Bob's private key (`K1`) proves Bob sent `M` (verifiable with Bob's public key), and encrypting the result with Charlie's public key (`K2`) keeps the message confidential so only Charlie can decrypt it with his private key. Using Bob's public key for `K1` would make the inner layer unreadable to Charlie.
