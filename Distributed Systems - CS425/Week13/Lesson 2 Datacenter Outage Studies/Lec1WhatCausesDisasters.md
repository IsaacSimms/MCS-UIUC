# Lecture 2.1: What Causes Disasters? (Lesson 2: Datacenter Outage Studies)

Cloud Computing Concepts, Part 2 (Indranil Gupta). CS425 Week 13 (matches UIUC L28 Datacenter Disasters, slides 2–6).

(Agent generated)

## TLDR

Most people picture fires, blackouts, or cyberattacks when a datacenter goes dark, yet surveys show that roughly **70%** of datacenter outages stem from **human error**. Studying real outages is not about shaming providers — companies that suffer and dissect major incidents often emerge with stronger infrastructure — but about seeing how redundant systems actually fail in the wild so we can design better safeguards.

**Human error (in datacenter operations):** operational mistakes during maintenance, upgrades, testing, or configuration — such as pulling the wrong redundant controller or pushing an empty config file — that bypass or defeat hardware redundancy.

## Key sections and what to retain

### 1. The leading cause of datacenter outages

Hardware failures and natural disasters make dramatic headlines, but ordinary mistakes by operators and contractors cause more downtime than all physical hazards combined.

- Out of five candidate causes listed in the lecture — power outage, overheating, **human error**, fire, and DoS attacks — **human error accounts for ~70%** of datacenter outages.
- Redundant hardware protects against single-component crashes, but a single operator mistake can wipe out both the primary and the backup at once.

**Retain:** roughly **70%** of datacenter outages trace back to human error, not power loss, fire, or attacks.

### 2. Real-world examples of human error defeating redundancy

Even carefully engineered backup storage, active-active server pairs, and fire-suppression tests fail when a human step goes wrong.

- **Data & backup loss:** an operator accidentally deleted the **$38 billion Alaska Permanent Fund** database and then deleted its backup.
- **Redundant SAN failures:** a State of Virginia technician pulled the wrong controller on a redundant SAN that had already lost one controller; a DBS Bank technician performed an unauthorized repair on a redundant SAN and took down both sides.
- **Active/active upgrade mix-up:** a sysadmin drained all applications off one server in an active/active pair to upgrade it, then shut down the *operating* server instead.
- **Maintenance & power mistakes:** a maintenance contractor mistake shut down the Oakland Air Traffic Control Center; at `hosting.com`, an incorrect breaker sequence by a servicing vendor shut down the UPS and took websites offline for 1–5 hours.
- **Unexpected physical & config faults:** a technician failed to disable a fire-alarm actuator before testing fire suppression, and the loud **siren noise vibrated and damaged hard disks** — including virtual backup disks (the lecture links Brendan Gregg's "Shouting in the Datacenter" demo). Elsewhere, **13 million German websites** went dark after an operator uploaded an empty DNS zone file.

**Retain:** redundancy fails when human actions are correlated across primary and backup components (same operator, same bad command, same physical test).

### 3. Why study outages (and the FA2025 shift toward automation)

Post-mortems are engineering case studies, not report cards on which company is "bad."

- Studying outages reveals **actual real-world behavior** of large-scale distributed systems so engineers can design more resilient architectures.
- Companies that experience major outages and publish thorough post-mortems often operate **more robust infrastructure afterwards** because they fix deep latent flaws.
- **On-Campus Update (UIUC CS425 FA2025, L28 slide 37):** as operational tasks move from humans to automated programs and **"agents,"** the 70% human-error share risks shifting toward automated software bugs — making safety checks and guardrails for automated infrastructure agents essential.

**Retain:** outages expose hidden failure modes that normal testing misses; the goal is to extract design principles (and now guardrails for automation) rather than blame providers.

*Next:* Lectures 2.2–2.4 walk through three foundational outage case studies — AWS, Facebook, and The Planet — to see how small triggers cascade into major disasters.

## Recap

- **Human error (~70%)** is the leading cause of datacenter outages — ahead of power outages, overheating, fires, and DoS attacks.
- Real incidents (Alaska Permanent Fund, redundant SAN controller pulls, active/active shutdowns, fire-siren disk vibration, empty German DNS zone file) show how a single mistake can defeat both primary and backup layers.
- Studying outages teaches how systems behave under real stress; companies that survive and fix them frequently come out stronger.
- *(FA2025 update)* Increasing operational automation ("agents") shifts risk from human operators to automated programs, requiring strict guardrails.

## Sources

- Indranil Gupta, Aishwarya Ganesan, & Ram Kesavan, *CS 425 / ECE 428 Distributed Systems (Fall 2025), Lecture 28: Datacenter Disasters*, slides 2–6, 37 ([L28.FA25.pdf](https://courses.grainger.illinois.edu/cs425/fa2025/L28.FA25.pdf)).
- *Availability Digest*, "Data Center Outages — Lessons Learned" (cited on L28 slides 4–5).
