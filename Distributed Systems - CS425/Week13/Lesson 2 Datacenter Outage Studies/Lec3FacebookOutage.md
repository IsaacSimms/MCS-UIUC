# Lecture 2.3: Facebook Outage (Lesson 2: Datacenter Outage Studies)

Cloud Computing Concepts, Part 2 (Indranil Gupta). CS425 Week 13 (matches UIUC L28 Datacenter Disasters, slides 17–23).

(Agent generated)

## TLDR

On September 23, 2010, Facebook went unreachable for 2.5 hours because an automated self-healing configuration checker turned a bad config push into a self-sustaining database storm. Even after engineers fixed the bad config, clients treated database *errors* as invalid config values, deleted their cache keys, and retried immediately with no backoff — forcing Facebook to take the entire website offline just to break the feedback loop.

**Exponential backoff:** a client-side retry strategy that doubles the wait time after each consecutive failed attempt (as used in networking protocols like IEEE 802.11) so overloaded servers have room to recover instead of collapsing under synchronized retries.

## Key sections and what to retain

### 1. System architecture and the self-healing assumption

Caching configuration data in front of a database is standard practice, and Facebook added an automated checker to self-repair bad cache entries — assuming the database itself would always hold valid truth.

- Configuration data lived in two tiers: a **persistent store** (cluster of databases) and a **distributed cache** across many servers.
- An **automated verification system** inspected configuration values in the cache; whenever it saw an invalid value, it replaced it by fetching an updated value from the persistent store.
- That logic worked well for transient cache corruption, but it broke down completely when the **persistent store itself** contained an invalid value.

**Retain:** automated "self-healing" logic that repairs a cache from a backend store is dangerous if the backend itself becomes invalid or overloaded.

### 2. The cascade and self-sustaining feedback loop

Fixing the original human mistake did *not* restore the site because error handling turned database overload into fuel for even more database queries.

- **Step 1 (Trigger):** on September 23, 2010, Facebook pushed a change to the persistent copy of a configuration value that clients interpreted as **invalid**.
- **Step 2 (Stampede):** every client saw the invalid value and tried to "fix" it by querying the database cluster, hammering the databases with **hundreds of thousands of queries per second**.
- **Step 3 (Feedback loop):** engineers fixed the invalid configuration value, *but the outage kept going*. Whenever a client received an **error** from the overloaded database, it treated that error as an invalid value and **deleted the cache entry** — forcing subsequent requests to query the database again with **no backoff**.
- As long as the databases failed some requests, those failures generated even more requests, locking the system in a **positive feedback loop** ("rinse-n-repeat") that prevented recovery.

**Builds on:** the cascading retry amplification seen in the 2011 AWS EBS re-mirroring storm (Lecture 2.2).

**Retain:** never treat a backend timeout or error as "the cached value is invalid, delete it and retry immediately" — that creates a self-sustaining feedback loop.

### 3. Breaking the loop and recovery

When every active client is hammering the database faster than it can recover, the only way to stop the loop is to cut off the incoming traffic at the source.

- Facebook's engineers had to **turn off the entire website** to stop all traffic hitting the database cluster.
- Once the database cluster recovered under zero load (with the root config bug already fixed), Facebook **slowly admitted users back onto the site**, letting clients gradually repopulate their caches without re-triggering overload.
- Total user-facing unavailability was roughly **2.5 hours** (Facebook's worst outage in over four years), with full ramp-up continuing later in the day.

**Retain:** breaking a positive-feedback overload loop often requires hard load shedding (even taking the site dark) followed by a gradual traffic ramp so caches can warm safely.

### 4. Core design lessons

Two concrete engineering changes prevent a single bad config from taking down an entire service.

- **Redesign automated config repair:** Facebook disabled the auto-correction system and redesigned configuration distribution to tolerate invalid persistent values and transient spikes without stampeding databases.
- **Use exponential backoff on failures:** when a client cannot reach a resource, it must **not** retry aggressively — instead, it should **back off**, waiting **twice as long** after each failed attempt (the same principle used in **IEEE 802.11** wireless networking to avoid congestion).

**Retain:** **exponential backoff** (doubling the wait on every failure) is a *client-side* responsibility that turns a cascading retry storm into graceful recovery.

## Recap

- **September 23, 2010:** Facebook was down for **2.5 hours** after pushing an invalid configuration value to its persistent store.
- An automated cache-verification system sent **hundreds of thousands of QPS** to the database cluster trying to replace the invalid value.
- Even after the config was fixed, clients treated **DB errors** as invalid values, deleted the cache key, and retried with **no backoff**, locking the databases in a cascading feedback loop.
- Recovery required **turning off the entire site** to drain DB load, then slowly letting users back on to warm caches.
- Key takeaway: never equate a backend error with invalid data, and always use **exponential backoff** (wait twice as long after each failure, as in 802.11).

## Sources

- Indranil Gupta, Aishwarya Ganesan, & Ram Kesavan, *CS 425 / ECE 428 Distributed Systems (Fall 2025), Lecture 28: Datacenter Disasters*, slides 17–23 ([L28.FA25.pdf](https://courses.grainger.illinois.edu/cs425/fa2025/L28.FA25.pdf)).
- Robert Johnson, "More Details on Today's Outage," *Facebook Engineering (Engineering at Meta)*, Sept. 23, 2010 ([engineering.fb.com](https://engineering.fb.com/2010/09/23/uncategorized/more-details-on-today-s-outage/)).
