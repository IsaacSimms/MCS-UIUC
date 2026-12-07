# CS 425 — Provided Final Exam Practice Questions

---

## Q1. Mutual Exclusion

Your favourite AI tool generates code for the Ricart-Agrawala (RA) algorithm for mutual exclusion, but with one small difference. When process $P_i$ receives a request $\langle T_j, j \rangle$ from $P_j$, the RA algorithm does the following:

```text
if (state = Held) or (state = Wanted and (Ti, i) < (Tj, j))
    add request to local queue
else
    send Reply to Pj
```

The AI-generated code uses $T_i$, the **current** Lamport timestamp of $P_i$, instead of the Lamport timestamp of $P_i$'s multicast request.

Assuming no failures in the system, does this modified algorithm:

1. Guarantee **safety**?
2. Guarantee **liveness**?
3. Satisfy **causal ordering**?

Provide a proof or counter-example for each. State any assumptions that you make.

---

## Q2. Concurrency

In traditional two-phase locking, a transaction cannot acquire or promote a lock after it has started releasing locks. A variant called **"limited-greedy" two-phase locking** is very similar in that there is a growing phase followed by a shrinking phase, but once the shrinking phase starts for a transaction, it may acquire at most one new lock, but it has to be a lock that it has already released.

- **(a)** Does this variant still satisfy **serial equivalence**?
- **(b)** Can it **deadlock**?

Give a proof or a counter-example for each.

---

## Q3. Transactions

In a modified version of the two-phase commit (2PC) protocol, the coordinator waits only for a **quorum** of servers to respond "Yes" in the first phase, after which it immediately sends a `Commit` message to all servers.

- Is this modified version correct?
  - If **yes**, prove it.
  - If **no**, give a counter-example and explain why it is correct for **Raft/Paxos** to commit with a quorum, but incorrect for **2PC**.

---

## Q4. Snapshots

We propose a modified version of the Chandy-Lamport (CL) Snapshot algorithm; we call it the **"Lazy-Forwarding" Chandy-Lamport algorithm (LFCL)**.

In this version, when a process $P_1$ receives its first marker, it immediately records its local state and starts recording incoming channels (just like in the traditional CL algorithm), but then delays sending outgoing `Marker` messages to other processes until the next time $P_1$ needs to send an application message to any of these processes. In other words, it piggybacks the `Marker` message right before that application message to another process.

Assuming no failures and reliable FIFO channels:

1. **Safety/Correctness:** If the LFCL algorithm terminates, is the recorded global state guaranteed to be a consistent cut?
2. **Liveness:** Is the LFCL algorithm guaranteed to terminate?

Provide a proof or counter-example for each question.
