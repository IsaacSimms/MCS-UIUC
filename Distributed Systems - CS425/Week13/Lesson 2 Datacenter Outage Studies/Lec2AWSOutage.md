# Lecture 2.2: AWS Outage (Lesson 2: Datacenter Outage Studies)

Cloud Computing Concepts, Part 2 (Indranil Gupta). CS425 Week 13 (matches UIUC L28 Datacenter Disasters, slides 7–16; plus FA2025 On-Campus Update, slides 30–37).

(Agent generated)

## TLDR

The April 21, 2011 AWS US-East-1 outage illustrates the central pattern of cloud disasters: a single human configuration mistake triggered automated recovery logic that overwhelmed the cluster, exposed a latent race condition, and cascaded across an entire region for over 3.5 days. The newer October 2025 AWS US-East-1 DynamoDB outage (added in UIUC's FA2025 slides) shows the same cascading anatomy, triggered instead by a check-then-act concurrency bug between automated DNS Enactors.

**Re-mirroring storm:** a positive-feedback overload in which many storage replicas lose contact at once, aggressively search the cluster for spare capacity to create new mirrors without backing off, exhaust free space, and lock volumes in a "stuck" loop. **Availability Zone (AZ):** an isolated fault domain inside an AWS **Region**; EBS volumes run inside a single AZ while control-plane metadata spans the region.

## Key sections and what to retain

### 1. Architecture behind the April 2011 AWS EBS outage

Before the mistake happened, two architectural details set up the blast radius: EBS data clusters lived inside one Availability Zone with two unequal networks, while the control plane served the entire Region.

- **AWS Regions** (separate datacenter complexes, e.g., `us-east-1`, `us-west-1`) contain multiple **Availability Zones (AZs)**. Customers can replicate across AZs, though many did not (including single-AZ **RDS** databases).
- **Elastic Block Store (EBS)** provides mountable replicated block volumes for EC2 instances. Each EBS cluster runs inside **one AZ** and connects nodes over two networks:
  - **Primary network:** high-bandwidth network for EC2 I/O, node-to-node traffic, and the EBS control plane.
  - **Secondary (replication) network:** lower-capacity backup/overflow network for intra-cluster replication — *not* sized to carry primary-network load.
- For durability, EBS nodes aggressively **re-mirror** whenever they lose contact with a replica. For strong consistency, access to a volume blocks (**"stuck"**) until a new single primary replica is elected with the regional **EBS control plane**.

**Retain:** EBS prioritized fast durability (aggressive re-mirroring) and consistency (blocking I/O during primary election), while sharing a regional control plane across AZs.

### 2. April 2011 cascade: human error → re-mirroring storm → race condition

A routine network upgrade broke both networks at once, and rolling back the mistake did *not* stop the outage because automated recovery had already ignited a chain reaction.

- **12:47 AM PDT (Human trigger):** during a routine primary-network capacity upgrade in one `us-east-1` AZ, traffic from a primary router was mistakenly shifted onto the lower-capacity **secondary network** instead of another primary router. Primary traffic was cut off and the secondary network collapsed under the load, isolating EBS nodes completely.
- **Re-mirroring storm (13% stuck):** after the team discovered and rolled back the routing change, isolated primaries assumed their mirrors had failed and began aggressively searching the cluster for free space all at once. Free capacity ran out immediately, leaving **13%** of volumes in the AZ stuck in a retry loop.
- **Control-plane thread starvation:** the exhausted cluster could not serve `CreateVolume` API calls. Because control-plane calls had **long timeouts**, queued requests filled the regional thread pool and broke EBS APIs across the entire `us-east-1` region. Disabling new `CreateVolume` calls (**2:40 AM**) briefly let APIs recover (**2:50 AM**).
- **5:30 AM — Second wave (no backoff + race condition):** primaries kept searching **without backing off**, and the extreme connection/request rate activated a latent **race condition** in EBS code that crashed EBS nodes. Each crash triggered more EC2–EBS–control-plane primary negotiations, causing more race-induced crashes and a regional API **"brown-out."**
- **Containment & long tail:** at **8:20 AM**, AWS severed communication between the degraded AZ's EBS cluster and the regional control plane (restoring other AZs). At **11:30 AM**, engineers stopped futile re-mirroring searches and fixed a recently launched EBS-attach API whose errors had been shadowed until **noon**. Major EC2 sites (Reddit, Foursquare) went down; recovery took **≥3.5 days** (AWS refused to reuse failed nodes until volumes were recovered and had to physically add storage). By noon April 24, all but **1.04%** of volumes were restored; ultimately **0.07%** were permanently lost.

**Retain:** major outages start with a small trigger (here, a bad traffic shift) and balloon through **cascading sub-failures** (no backoff, long timeouts starving a shared thread pool, and a load-triggered race condition).

### 3. Lessons from April 2011

Both the cloud provider and cloud customers had concrete ways to break the failure chain.

- **Provider fixes:** audit network change procedures with step-by-step upgrade protocols; provision higher capacity in the secondary network; add **backoff** to prevent re-mirroring storms; fix the latent race condition; improve health dashboards, customer communication, and service credits.
- **Customer architecture:** applications built to span **multiple Availability Zones** within the region were largely unaffected (whereas single-AZ EC2 and single-AZ RDS deployments failed).

**Retain:** build backoff into automated recovery loops, isolate control planes from single-AZ storms, and deploy across multiple AZs when availability matters.

### 4. On-Campus Update (UIUC CS425 FA2025): AWS US-East-1 Outage, Oct 19–20, 2025

*Note: This case study was added to UIUC's Fall 2025 CS425 L28 slides (slides 30–37) and is not in the older recorded Coursera video, though it is current CS425 exam material.*

Fourteen years later, another major `us-east-1` outage (affecting Netflix, Starbucks, United Airlines, Coursera, Piazza, and connected "smart beds") proved that automated infrastructure still cascades — this time from a pure distributed-systems concurrency bug rather than a manual routing slip.

- **Root cause — Check-then-act (TOCTOU) race in DynamoDB DNS automation:** DynamoDB manages hundreds of thousands of DNS records via a **DNS Planner** (generates regional load-balancer plans) and three independent **DNS Enactors** (one per AZ, applying plans to Route53). Each Enactor makes only a **one-time freshness check** before starting:
  1. A **slow Enactor** checks the current plan (`plan_old`) and begins applying `plan_new` across endpoints, encountering delays.
  2. A **fast Enactor** picks up a much newer `plan_newest`, applies it to all endpoints, and runs **plan cleanup**, deleting much older plans — including `plan_new`.
  3. The slow Enactor finishes applying its stale `plan_new` to `dynamodb.us-east-1.amazonaws.com` (bypassing its stale step-1 check), overwriting `plan_newest`; cleanup deletes that now-active plan, leaving the regional DNS record **empty** and blocking automated recovery. *(Slide metaphor: two students editing one lab notebook — a slow distracted student and a fast cleanup-happy student leave the page blank.)*
- **Three-stage regional cascade (11:48 PM PDT Oct 19 – ~2:20 PM PDT Oct 20):**
  1. **DynamoDB (11:48 PM–2:32 AM):** every service in `us-east-1` failed to resolve DynamoDB (other regions unaffected). Engineers fixed it at 1:15 AM; DNS restored at **2:25 AM** and replicated to 3 AZs by **2:32 AM**.
  2. **EC2 DropletWorkflow Manager (DWFM) congestive collapse (2:25 AM–5:28 AM):** DWFM health checks depended on DynamoDB, so **leases** to EC2 droplets timed out. DWFM did not allow expired leases to be renewed, forcing it to establish *brand-new leases for every droplet in `us-east-1`* simultaneously → **congestive collapse** until engineers throttled traffic and ran selective restarts (**4:14 AM**; recovered **5:28 AM**).
  3. **EC2 Network Manager & NLB flip-flopping (5:28 AM–2:09 PM):** the flood of new leases overwhelmed **Network Manager** (normal by 10:36 AM; EC2 normal by 1:50 PM). Delayed network state caused **Network Load Balancer (NLB)** health checks to flip-flop between "failed" and "healthy," repeatedly removing and re-adding EC2 instances in DNS (amplifying DNS load, even on **multi-AZ NLBs**) until engineers disabled automated health checks (**9:36 AM**, re-enabled **2:09 PM**).

**Builds on:** optimistic concurrency control validation from Week 10 — validating freshness at read time instead of write time creates a classic TOCTOU race.

**Retain:** never assume a distributed program will "run fast enough" to skip concurrency control — **"asynchrony is a way of life,"** and automated recovery loops (lease storms, health-check flip-flops) can keep an outage alive hours after the root bug is fixed.

## Recap

- **April 2011 (MOOC core):** a mistaken traffic shift onto EBS's low-capacity secondary network isolated nodes, sparking a **re-mirroring storm** (13% of AZ volumes stuck), regional control-plane thread starvation from long timeouts, and a load-triggered **race condition** with no backoff; lasted ≥3.5 days with **0.07%** permanent volume loss.
- Multi-AZ customer architectures survived the 2011 AZ failure, while single-AZ EC2 and RDS deployments went down.
- **October 2025 (FA2025 update):** a **check-then-act race** between slow and fast DynamoDB DNS Enactors emptied `dynamodb.us-east-1.amazonaws.com`, cascading into EC2 DWFM lease **congestive collapse**, Network Manager backlog, and NLB health-check DNS flip-flopping.
- Across both incidents, small root causes balloon through **cascading sub-failures**, aggressive unthrottled retries, and missing concurrency control.

## Sources

- Indranil Gupta, Aishwarya Ganesan, & Ram Kesavan, *CS 425 / ECE 428 Distributed Systems (Fall 2025), Lecture 28: Datacenter Disasters*, slides 7–16, 30–37 ([L28.FA25.pdf](https://courses.grainger.illinois.edu/cs425/fa2025/L28.FA25.pdf)).
- Amazon Web Services, "Summary of the Amazon EC2 and Amazon RDS Service Disruption in the US East Region," April 2011 ([aws.amazon.com/message/65648](https://aws.amazon.com/message/65648/)).
- Amazon Web Services, "Summary of the Amazon DynamoDB Service Disruption in the Northern Virginia (US-EAST-1) Region," October 2025 ([aws.amazon.com/message/101925](https://aws.amazon.com/message/101925/)).
