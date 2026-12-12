# Answers to Provided Practice Questions

## Question 1
### Definitions:
Ricart-Agrawala: In a traditional ricart-agrawala algorithm, a process that wants the critical section it multicasts a request to all other processes asking to enter and waits for a reply from all other processes before entering the critical section. 
While another process arrives at a process which is holding the critical section, the CS holding process decides to either queue the other process or send back reply.
When the process enters the critical section it freezes its timestamp. When another process arrives it compares that frozen timestamp against the timestamp of the other process.
**In this question, instead of using the frozen timestamp, the process uses its current timestamp to compare against the timestamp of the other process and determine if the other process should be queued or replied to.**

**Mutual Exclusion:**
that at most one process can be in the critical section at a time.

**Safety:**
that two processes cannot be in the critical section at the same time

**Liveness:**
that every process that wants to enter the critical section eventually enters it.
i.e. no deadlock or starvation

**Causal ordering:**
The cause and effect relationship between events in a distributed system. If P_i requests to enter the CS, sends a message to P_j, and P_j replies, then P_i can enter the CS before P_j can enter it.

### Q1 part 1
Safety is not guaranteed by the Ricart-Agrawala algorithm under this change because both processes can end up in the critical section at the same time.
P_1 calls enter() and sets wanted to $t_1 = 1$. sends request <1, 1> to $P_2$.
$P_2$ calls enter() and sets wanted to $t_2 = 1$. sends request <2, 1> to $P_1$.
Both processes get all replies and enter the critical section.

### Q1 part 2
Liveness is guaranteed by the Ricart-Agrawala algorithm under this change.
Under this context the lamport timestamps never go in reverse. 
This modified algorithm does defer process less, sending replies more, because the live clock on P_I is always harder to compare against.
P_i will only ever be blocked by a process whose original ticket was smaller than yours, and a loop of strictly smaller tickets will never be formed.

### Q1 part 3
Causal ordering is not guaranteed by the Ricart-Agrawala algorithm under this change.
If $p_1$ calls enter and multicasts the request as <1, 1>, and $p_2$ calls enter and multicasts the request as <2, 1>, then $p_1$ may not enter the critical section before $p_2$ does. If $p_1$ is waiting on a response from $p_3$,

## Q2
### Definitions:
**Concurrency:** 
The ability of multiple processes to execute concurrently.

**Two-Phase Locking:**
A locking protocol that uses two phases to ensure consistency.
Prevents conflict when multiple processes are trying to access and read/write the same resource. (Often read/read is still allowed)
Two strict phases in traditional two-phase locking: 
- **Phase 1:** 
Growing phase where a transaction can only acquire locks, cannot release them.
- **Phase 2:** 
Shrinking phase where a transaction can only release locks, cannot acquire them.

These phases are for the lifetime of a transaction. The transaction can acquire locks, then after even one lock is released, it cannot acquire any more.
To acquire more locks, an entirely new transaction must be started.

**serial equivalence:**
An interleaved execution of transactions has the same effect as a sequential execution of the same transactions.
(to be serially equivalent, at least one serial order must have the same effect)
(same values read and same final state)

### Q2 part a
No, the variant does not satisfy the serial equivalence property.
T1 can lock x, perform an operation on it, then unlock it --> T2 can lock x, perform an operation on it, then unlock it.
Then T1 can lock x again, perform an operation on it, then unlock it. 
Final state of x now has a lost operation, being the operation that T2 performed on it.

### Q2 part b
Deadlock is possible under traditional two-phase locking and, that does not change under this variant.
T1 acquires lock on x -->
T2 acquires lock on y -->
T1 requests lock on y, blocked by T2 -->
T2 requests lock on x, blocked by T1 --> 
deadlock

## Q3
### Definitions:
**Transactions (under this context):** 
group of operations (read/write) that are executed atomically, meaning they are either all executed or none at all.
When a transaction is executed, across a distributed system, there are protocols in place to ensure an atomic commit, with each server reaching the same final outcome. 
Often, the commit will only happen if every server in the system can successfully committed the transaction.

**Two-phase commit:**
Two-phase commit is a protocol used to ensure atomicity in distributed transactions.
One coordinator server managed N number of participant servers, using two phases:
- **Phase 1:** Prepare
Coordinator sends prepare (CanCommit?) to all participant servers.
Each participant server responds with a vote (Yes/No).
Participant responds with yes when it can safely commit the transaction. (no conflicts, no deadlocks, durable write to log, etc.)
- **Phase 2:** Decision
If every participant server responds with yes, the coordinator can send commit message to all participant servers.
If even one participant server responds with no, the coordinator can send abort message to all participant servers.
- Once participant commits, it sends an ack to the coordinator.
- **Correctness under Two-Phase Commit:**
the guarantee of an atomic commit

**Raft and Paxos:**
Raft and Paxos are two consensus algorithms used to achieve consensus in distributed systems.
$N$ servers are kept in sync w/ identical replicas of the data/compute/etc. of the data. 
Same log/state even when some servers fail.

*Key features:*
- Every server is a *copy* of the replica, not a shard or partition of the data.
- replicas do not validate different pieces of a transaction independently. 
- Quorum rule: a majority of servers must respond with yes to commit a transaction. Because any two quorums share at least one server in common, any future leader is guaranteed to see that committed entry and never overwrite it.
- Stragglers never overwrite committed entries: If a server fails or misses the commit from quorum, it copies the commit log from the leader to match quorum state.

### Q3 part a
The defined two-phase commit protocol does not guarantee correctness.
A quorum of servers are able to commit, and respond accordingly --> coordinator sends commit message --> 
One of the servers that is not in the quorum is not able to commit -->
The quorum commits and sends ack, that one server fails to commit, leading to a broken correctness.

### Q3 part b
Raft/paxos can have quorum commits and maintain completeness because it has the behavior of if a straggler reconnects to the system, it pulls the commit log from the leader and catches up to quorum state.
Meaning, eventual correctness. In two-phase commit, that catch up of straggler behavior does not exist. 
so if a server does not commit and then gets out of quroum state, it can never get back to that state.

## Q4
### Definitions:
- Global snapshot: A consistent view of the system state at a given point in time.
- cut: a point in the process's timeline where the snapshot is taken.
- consistent cut: a cut which respects causality. If operation a happened before the cut, any operation that happened before a also happened before the cut.

- Chandy-Lamport algorithm: A distributed algorithm for taking consistent snapshots of a distributed system.
- Initiator starts by recording local state and then sends a message to each process. --> 
- Each process responds with its local state and then sends a message to the initiator. --> 
- The initiator then waits for all processes to respond and then takes a global snapshot.
- In traditional Chandy-lamport, a process immediately starts sending marker on every outgoing channel after recording local state and starting to record incoming messages. 

### Q4 part 1
If the algo terminates, the snapshot will be guaranteed to be a consistent cut.
A cut can only be inconsistent if a message is sent by $P_i$ to $P_j$ before $P_j$ has finished recording local state and starting to record incoming messages.

### Q4 part 2
This variant does not guarantee liveliness.
If some process will only ever send a marker to a process when it needs something from that other process, some processes may never receive a marker and the algorithm will never terminate.
