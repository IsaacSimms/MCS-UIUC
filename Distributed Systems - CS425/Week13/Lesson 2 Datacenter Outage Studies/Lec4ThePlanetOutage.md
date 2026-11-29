# Lecture 2.4: The Planet Outage (Lesson 2: Datacenter Outage Studies)

Cloud Computing Concepts, Part 2 (Indranil Gupta). CS425 Week 13 (matches UIUC L28 Datacenter Disasters, slides 24–29).

(Agent generated)

## TLDR

On May 31, 2008, a transformer short circuit and UPS battery-fume explosion knocked out 9,000 servers at The Planet's Houston H1 datacenter even though not a single server was physically damaged. Because fire-department safety orders barred backup generators from running inside the building, no amount of in-datacenter redundancy could help — proving that true disaster tolerance requires cross-datacenter (or cross-provider) Business Continuity Plans.

**Business Continuity Plan (BCP):** an operational and architectural plan for backing up and failing over data and services across independent datacenters (or different cloud providers) so a site-wide physical disaster does not halt business operations.

## Key sections and what to retain

### 1. Background and blast radius

Unlike the software and configuration storms at AWS and Facebook, The Planet outage was a physical infrastructure failure that disabled an entire building at once.

- **The Planet** was the **4th-largest web hosting company** at the time, supporting roughly **22,000 websites** across **6 datacenters** (2 in Houston, 4 in Dallas).
- The May 31, 2008 incident in its **H1 Houston datacenter** took down **9,000 servers** and disrupted **7,500 businesses**.

**Retain:** concentrating servers in a single facility exposes thousands of otherwise healthy machines to a single physical event.

### 2. Physical cascade and why backup generators couldn't save it

Backup power only helps if authorities let you turn it on — here, a physical chain reaction turned the electrical room into a fire hazard and kept the generators off for hours.

- **5:55 PM, May 31, 2008** *(slide timestamp; local Houston time ~4:55 PM CDT)*: a **short circuit in a transformer** in the H1 Houston datacenter ignited a fire, which triggered a secondary **explosion of battery-acid fumes from the UPS backup** — a physical cascading failure that **blew out three walls** on the first floor.
- **Zero server damage, 9,000 servers dark:** no customer servers were damaged by the blast, yet all 9,000 went offline because the **fire department evacuated the building**, **forbade turning on the backup generators** due to fire/safety hazards, and barred staff from re-entering until **10:00 PM**.
- **Manual workaround and slow power restoration:** staff reportedly loaded some critical servers onto **pickup trucks** to move them to other datacenters, though relocation was bottlenecked by spare power and cooling at the destination facilities. Power returned to the second floor at **5:00 PM on June 2**, while first-floor servers were still being restored **one rack at a time on June 4**.
- **Communication bright spot:** throughout the multi-day recovery, The Planet kept customers informed with frequent updates every **15 minutes to 1 hour**.

**Retain:** in-building backups (UPS, diesel generators) can be neutralized simultaneously by a facility-wide fire or safety lockout, even when the servers themselves survive unscathed.

### 3. Business Continuity Plans and the responsibility trade-off

Surviving a building-level outage requires replicating data and services outside that building — which raises a hard architectural and economic question about who builds and pays for it.

- **Core architectural fix:** maintain **Business Continuity Plans (BCP)** that back up data and services **across datacenters**, and ideally **across different providers**.
- **Whose responsibility is it?**
  - **Provider?** Providers can offer multi-DC replication within their own footprint, though cross-provider failover sits outside any single vendor's incentive.
  - **Customer?** Harder for customers due to extra engineering effort and **data lock-in** across cloud providers.
  - *(On-campus slide note, FA2025 slide 29)*: **"Sky Computing"** (UC Berkeley) aims to broker workloads and data across multiple cloud providers to lower lock-in.
- **Cost trade-off:** cross-DC and cross-provider continuity costs more — functioning like **insurance premiums** that organizations pay upfront against rare, high-impact disasters.

**Builds on:** the multi-AZ customer lesson from AWS 2011 (Lecture 2.2), generalized one level higher from Availability Zones to separate datacenters and cloud providers.

**Retain:** no single-building redundancy survives a facility lockout; disaster tolerance requires cross-DC/cross-provider BCP, traded off against higher cost (insurance) and provider lock-in.

## Recap

- **May 31, 2008:** a transformer short circuit and UPS battery-fume explosion blew out three first-floor walls at The Planet's H1 Houston datacenter, taking down **9,000 servers** and **7,500 businesses**.
- **No servers were damaged**, but fire-department evacuation orders barred backup generators and kept staff out until 10 PM; full rack-by-rack restoration stretched to **June 4**.
- Frequent status updates (every **15 min – 1 hr**) helped preserve customer trust despite the long outage.
- Single-facility redundancy cannot survive a physical site lockout; resilience requires cross-DC or cross-provider **Business Continuity Plans (BCP)**, balancing cost ("insurance premiums") against vendor **data lock-in** (with **Sky Computing** noted as a cross-cloud direction).

## Sources

- Indranil Gupta, Aishwarya Ganesan, & Ram Kesavan, *CS 425 / ECE 428 Distributed Systems (Fall 2025), Lecture 28: Datacenter Disasters*, slides 24–29 ([L28.FA25.pdf](https://courses.grainger.illinois.edu/cs425/fa2025/L28.FA25.pdf)).
- *Availability Digest*, "The Planet Explosion" (`planet_explosion.pdf`, cited on L28 slide 25).
