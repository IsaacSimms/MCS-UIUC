# CS425: Week 15 — Part 2 MP (fault-tolerant key-value store) approach guide

**Due Monday Dec 7, 2026, 11:59 PM CT (DS4 only)** [Todo List]. It's worth 90 points on the local grader, `KVStoreGrader.sh`, and you submit with `submit.py` from the Theia lab workspace [Spec §6–7]. This guide gives an outline and walks through the concepts. It is not a solution. The repo is public, and the MP is individual graded work: the spec lets you talk about concepts but not about solutions or code [Spec §1].

*Note on sources:* the spec and template quoted here come from a public mirror of an older release (its due date says "April 19"). Before relying on any detail, check it against the files in your own Theia `lab-workspace`. Grader thresholds and file names have been stable across releases, but the comment blocks above each function in your copy of `MP2Node.cpp` are the final word.

## What you're actually building

The template already contains most of a key-value store. Your job is to fill in the parts that make it distributed. Each P2P node has two halves. `MP1Node` is your gossip membership protocol from Part 1, dropped in unchanged from `Programming/MP1/MP1Node.{cpp,h}` (the spec says it must be your own code). `MP2Node` is the store. On every tick, the application layer calls `updateRing()` on each live node, then `recvLoop()`, and then `checkMessages()` [Application.cpp]. That loop is the whole execution model. Everything runs single-threaded in simulated time, so "waiting for replies" really means "remember the request, and check on later ticks whether enough replies came in."

The spec asks for five things [Spec §1]:
- CRUD on `std::string` keys and values
- placement by consistent hashing, with servers and keys hashed onto the same ring
- **RF = 3**: each key goes to the first node at or clockwise of its hash, plus the next two
- **quorum = 2** for both reads and writes
- **stabilization** that brings a key back to three replicas after failures, *without over-replicating*

The methods you write are `updateRing`, the four `client*` calls (coordinator side), the four server-side handlers (`createKeyValue`, `readKey`, `updateKeyValue`, `deletekey`), and `stabilizationProtocol` [Spec §3]. You can only edit `MP1Node.*` and `MP2Node.*`. Any helper classes you want have to live in `MP2Node.*`.

## Why 3 and 2? (the lecture connection)

This MP is a small version of Cassandra's write and read path from L9–10. A coordinator sends the operation to every replica of the key and answers the client once X of them respond. Correctness depends on the quorum rules **W + R > N** and **W > N/2** [L9-10]. With N = 3 and W = R = 2, any read quorum overlaps the latest write quorum in at least one replica. It also means one replica can fail and operations still succeed, but two failures make them fail. The grader tests exactly that pair of outcomes. The MP leaves out the real system's hinted handoff and read repair. Your stabilization protocol does that repair job, but in bulk, when membership changes [L9-10].

## Approach outline

**1. Ring maintenance (`updateRing`).** Get the membership list from MP1 as a `vector<Node>`. Each `Node` holds an address and its hash code, and `operator<` compares those hash codes, so you can sort the list directly [Node.h]. Build the sorted ring and compare it with the ring you had before. If it changed, and this node stores keys, that change is what triggers stabilization. Don't assume your list matches anyone else's. The spec says outright that **membership lists may be stale** at different nodes, and your code has to tolerate that [Spec §2].

**2. Replica lookup.** Hash the key the same way node addresses are hashed. Take the first ring node whose hash is ≥ the key's hash, wrapping to index 0 if there isn't one, then the next two. Give them roles in that order, PRIMARY, SECONDARY, TERTIARY (the `ReplicaType` enum in `common.h`). The `Message` class has a constructor that carries a replica type, so the replica knows its role [Message.h].

**3. Coordinator side (`client*`).** The application picks a random live node as client, and that node is also the coordinator. The coordinator **never crashes** [Spec §2]. Give each request a new transaction ID and send it to all three replicas. Keep a small per-transaction record: operation type, key, value, start time, number of success replies, and for reads, the value returned. When a reply comes in on `checkMessages`, update the record. Once the success count reaches 2, log the coordinator's success **once** and close the transaction.

**4. Timeouts are required.** In "fail two replicas, then read or update," only one replica is alive to reply, so the success count never reaches 2. The coordinator still has to log exactly one failure for that key in that window [KVStoreGrader.sh, read test 3 part 1 checks fail count = 1]. The spec never uses the word "timeout," but nothing else makes that test pass. So add a check that runs every tick and fails any transaction that's past your deadline without a quorum. Choose a deadline well under `STABILIZE_TIME` (50 ticks) [Application.h].

**5. Server side.** Each replica applies the operation to its local `HashTable`, which wraps `std::map` [Spec §2]. It logs its own success or failure and replies with the transaction ID. Reads reply with the value. A delete or read of a missing key is a **failure at the replica**, and the replica must log it. That's why the invalid-key delete test expects **4** `DELETE FAIL` lines: three replicas plus the coordinator [KVStoreGrader.sh].

**6. Stabilization.** When the ring changes, look at each key you hold and work out its new replica set. Decide which node is responsible for repairing it, so the would-be replicas don't race each other. The spec specifically warns against contention and over-replication [Spec §2]. One common pattern is to let only the key's new primary push copies to replicas that don't have the key. Another is to push only to your immediate ring neighbors. Whichever rule you pick, each missing copy should be created once, by one node. Stabilization has to finish inside the 50-tick `STABILIZE_TIME` window, and **that window includes the time MP1 needs to notice the failure**. If your Part 1 failure-detection timeouts are long, stabilization will start too late (a hunch to check against your MP1 `TFAIL`/`TREMOVE` settings).

## How the grader counts (read this before debugging)

The grader runs `grep` on `dbg.log` and counts lines inside time windows [KVStoreGrader.sh]:

- **Create:** every key needs exactly **RF+1 = 4** `CREATE SUCCESS` lines (three replicas plus the coordinator).
- **Read/update test 2 (one replica failed):** the success count has to be **exactly 3** (2 replicas + 1 coordinator). Four is too many, so the coordinator must not log a second success when a late third reply shows up.
- **Tests 1, 3-part-2 and 4:** 3 or 4 success lines are both fine.
- **Test 3 part 1:** exactly **one** fail line for that key, which is the coordinator's timeout.
- **Test 5 (invalid key):** 3 or 4 fail lines.

Point values in the mirrored grader: create 3, delete 3+4, read 3/9/9/10/6/3, and update has the same structure as read [KVStoreGrader.sh]. Stabilization is mostly tested indirectly, through test 3 part 2: after two failures and a wait of `STABILIZE_TIME`, the key has to be readable at quorum again [Application.cpp comments].

## Gotchas and C++ tips

- **Log with the given functions only** (`Log::logCreateSuccess`, `logReadFail` and the rest). Set the `isCoordinator` flag correctly: `true` only on the coordinator's single summary line [Log.h, Spec §4].
- **`g_transID` is `static` in a header** [common.h]. That gives each `.cpp` file its own copy. All your code is in `MP2Node.cpp`, so it works, but don't expect another file to see your increments.
- **Stray success lines from stabilization.** If re-replication goes through your normal create handler, it can print extra `CREATE SUCCESS` lines. Remember the counting windows above when you decide what to log during repair.
- **Use the provided classes.** `Message` handles serialization (`toString()` and a constructor that parses a string) [Message.h]. Don't write your own wire format unless you have a reason.
- **Debug one config at a time:** `testcases/create.conf`, `delete.conf`, `read.conf`, `update.conf`. After each run, `grep` `dbg.log` for one key and read its timeline from start to finish. Grader failures nearly always come down to a count that's off by one.
- **Back up your work.** In Theia, run `make clean && zip -r backup.zip *` from `~/lab-workspace` before big changes [Spec mirror §1.2].
- **Put MP1 in first.** Get MP1 working inside the MP2 template before you write any MP2 code, then run `KVStoreGrader.sh` once so you know what the starting score is.

## Sources
- [Spec] MP2 Specification Document, Cloud Computing Concepts Part 2 / CS425 Coursera, PDF as shipped with the template (public mirror): https://github.com/jaitl/cloud-computing-coursera/blob/master/mp2/MP2-specification-document.pdf
- [Spec mirror] C3 Part 2 MP spec, 2020 edition with Theia instructions (text mirror): https://learnlyai.co.uk/ko/files/chkk9ouo6mfd7ygbxb4baw7o3
- [Application.cpp], [Application.h], [KVStoreGrader.sh], [Message.h], [Log.h], [Node.h], [common.h]: provided template and grader files, same mirror: https://github.com/jaitl/cloud-computing-coursera/tree/master/mp2
- [L9-10] CS425 FA26 Lectures 9–10, Key-Value Stores/NoSQL (Cassandra, quorums): https://courses.grainger.illinois.edu/cs425/fa2026/L9-10.FA26.pdf
- [Todo List] Isaac's school Notion Todo List, "CS425: Part 2 MP (DS4 only)," due 2026-12-07
