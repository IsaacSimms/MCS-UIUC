---
topic: "Security, Cryptography & Datacenter Outage Case Studies"
weeks: [13]
exam_weight_tier: "primary-conceptual (post-midterm)"
researched: 2026-12-11
reconciled: 2026-12-11
confidence: "high (verified directly against all CS 425 Week 13 lecture notes, FA2025 L27/L28 alignment, Week 13 quiz, and Final quiz notes)"
sources:
  - "Week13/Gen/cs425-w13-security-datacenter-outages.md"
  - "Week13/Gen/QuizNotes.md"
  - "Week13/Gen/FinalQuizNotes.md"
  - "Week13/Lesson 1 Security/Lec1BasicSecurityConcept.md"
  - "Week13/Lesson 1 Security/Lec2BasicCryptographyConcepts.md"
  - "Week13/Lesson 1 Security/Lec3ImplementingMechanismUsingCryptography.md"
  - "Week13/Lesson 2 Datacenter Outage Studies/Lec1WhatCausesDisasters.md"
  - "Week13/Lesson 2 Datacenter Outage Studies/Lec2AWSOutage.md"
  - "Week13/Lesson 2 Datacenter Outage Studies/Lec3FacebookOutage.md"
  - "Week13/Lesson 2 Datacenter Outage Studies/Lec4ThePlanetOutage.md"
  - "Week13/Lesson 2 Datacenter Outage Studies/Lec5WrapUp.md"
  - "UIUC CS 425 FA2025 L27 Security & L28 Datacenter Disasters (cited in local notes)"
  - "Needham & Schroeder (1978), CACM 21(12); Coulouris et al. (5th ed.) Ch. 11"
  - "AWS Post-Mortems (Apr 2011, Oct 2025); Facebook Engineering (Sept 2010); Availability Digest"
---

# Week 13 High-Yield Study Guide: Security, Cryptography & Datacenter Outages

> **Exam Role:** Post-midterm conceptual goldmine. Expect crisp MCQs on **exact key directions** (encrypt vs. sign vs. encrypt+sign), **policy vs. mechanism**, **ACLs vs. Capabilities**, **why hashing precedes signing**, **reflection attacks**, and **cascading root causes + operational lessons** from the AWS, Facebook, and The Planet outages.

---

## Exam ROI & Quick-Reference Matrices

### 1. Crypto Mechanisms & Exact Key-Direction Matrix

| Security Goal | Mechanism | Exact Key Used (Alice → Bob) | Verifier / Decryptor Key | Speed & Key Tradeoff |
| --- | --- | --- | --- | --- |
| **Confidentiality** (bulk traffic) | Symmetric encryption (`AES-256`, `DES`) | Shared secret $K_{AB}$ | Same shared secret $K_{AB}$ | **Fast**; $O(N^2)$ pairwise keys & hard group revocation |
| **Confidentiality** (key exchange / small data) | Asymmetric encryption (`RSA`, `PGP`) | **Receiver's public key** $K_{B,\text{pub}}$ | **Receiver's private key** $K_{B,\text{priv}}$ | **Slow** (expensive in $\ge 1$ direction); solves key distribution; needs PKI/CA |
| **Confidentiality + Speed** (production sessions) | Hybrid encryption (`SSL/TLS` pattern) | $K_{B,\text{pub}}$ to agree on fresh $K_{AB}$, then $K_{AB}$ for data | $K_{B,\text{priv}}$ to recover $K_{AB}$, then $K_{AB}$ for data | Best of both worlds: low common-case overhead + manageable keys |
| **Integrity + Auth** *(shared secret; NO non-repudiation)* | MAC / HMAC *(textbook complement)* | Shared secret $K_{AB}$ + hash: $\text{HMAC}(K_{AB}, M)$ | Shared secret $K_{AB}$ (recompute & compare) | **Fast**, but **NO non-repudiation** (Bob also has $K_{AB}$ and could forge it) |
| **Integrity + Auth + Non-Repudiation** | Digital signature: $[M, K_{A,\text{priv}}(\text{Hash}(M))]$ | **Sender's private key** $K_{A,\text{priv}}$ over $\text{Hash}(M)$ | **Sender's public key** $K_{A,\text{pub}}$ (anyone!) | Fast hash shrinks input to small digest so slow asymmetric step is cheap |
| **Confidentiality + Auth + Non-Repudiation** | Sign-then-encrypt (`FinalQuizNotes.md` Q30) | Inner: **Sender's private** $K_{A,\text{priv}}$; Outer: **Receiver's public** $K_{B,\text{pub}}$ | Outer: **Receiver's private** $K_{B,\text{priv}}$; Inner: **Sender's public** $K_{A,\text{pub}}$ | Only Bob can read it, and Bob can prove Alice sent it |
| **Identity ↔ Public Key Binding** | Digital Certificate + CA Chain | **CA's private key** $K_{CA,\text{priv}}$ over $\text{Hash}(\text{fields})$ | **CA's public key** $K_{CA,\text{pub}}$, chained to trusted Root CA | Transitive trust; only protects fields actually hashed! |
| **Live Identity Proof** (anti-replay) | Nonce Challenge-Response / Tickets | Shared key $K_{AB}$ (or AS keys $K_{A,AS}, K_{B,AS}$) + fresh nonce $R$ | Matching shared key | Must avoid encryption-oracle reflection; timestamps prevent stale ticket replay |

> **One-Line Key Mantra:** **Secrecy = Receiver's Public Key** ($K_{B,\text{pub}}$). **Signature = Sender's Private Key** ($K_{A,\text{priv}}$). Never swap them ([Lec2BasicCryptographyConcepts.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%201%20Security/Lec2BasicCryptographyConcepts.md), [QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Gen/QuizNotes.md) Q4 & Q8).

---

### 2. Datacenter Outages & Lessons Matrix

| Incident | Trigger | Cascading Mechanism | Duration & Impact | Key Distributed-Systems Lesson |
| --- | --- | --- | --- | --- |
| **AWS EBS (`us-east-1`, Apr 2011)** *(MOOC Core)* | Human routing mistake during primary network upgrade shifted traffic to low-capacity **secondary (replication) network** | EBS nodes isolated → aggressive **re-mirroring storm** exhausted free space (13% AZ volumes stuck) → long API timeouts starved regional control-plane threads → **no backoff** triggered latent **race condition** crashing EBS nodes | **$\ge 3.5$ days** recovery; Reddit/Foursquare down; **0.07%** volumes permanently lost | Backoff in recovery loops; isolate control plane from AZ storms; audit upgrades; **multi-AZ** customer architecture survived |
| **AWS DynamoDB (`us-east-1`, Oct 2025)** *(UIUC FA2025 Update)* | **TOCTOU (check-then-act) race** between slow & fast automated DynamoDB **DNS Enactors** (one-time freshness check) | Slow Enactor overwrote `plan_newest` with stale `plan_new` → fast Enactor cleanup deleted active plan → empty DNS record → EC2 **DWFM** lease **congestive collapse** → Network Manager backlog → **NLB** health-check DNS flip-flopping | **~14.5 hrs** (Oct 19 11:48 PM – Oct 20 ~2:20 PM PDT); Netflix, Starbucks, United, Coursera, Piazza | **"Asynchrony is a way of life"** — never skip concurrency control assuming code runs fast enough; validate at write time (Week 10 OCC) |
| **Facebook (Sept 23, 2010)** *(MOOC Core)* | Human pushed an **invalid config value** to the **persistent DB store** | Automated cache-repair system queried DBs at **hundreds of thousands of QPS** → even after config fix, clients treated **DB errors as invalid values**, deleted cache key, and retried with **no backoff** (positive feedback loop) | **~2.5 hours** completely unreachable (worst outage in 4+ yrs) | Never treat backend error/timeout as "delete cache & retry now"; use **client-side exponential backoff** (2× wait, like 802.11); hard load shedding + slow ramp-up |
| **The Planet (`H1` Houston, May 31, 2008)** *(MOOC Core)* | Electrical **transformer short circuit** → fire → **UPS battery-fume explosion** blew out 3 first-floor walls | **0 servers damaged**, but fire dept evacuated building and **forbade running backup generators**; manual truck relocation bottlenecked by destination power/cooling | **9,000 servers** offline; **7,500 businesses** hit; power restored Jun 2–Jun 4 (**2–4 days**) | Single-building redundancy fails under physical lockout → cross-DC / cross-provider **Business Continuity Plans (BCP)** vs. cost & data lock-in (Sky Computing) |
| **Operational Mini-Cases** *(L28 Wrap-Up)* | American Eagle (untested failover); Google App Engine (conflicting docs); RIM 2007 (silence) & Hostway 2007 (12h claim vs. 3–7d reality); Fire-siren test (disk vibration); Empty German DNS zone file | Untested backups fail during disaster; ops follow stale docs; secrecy/underestimates destroy trust; single human slip hits primary + backup | Prolonged downtime, 13M German sites dark, lost customer trust | **Test failover before disaster**; mark stale runbooks **"deprecated"**; upgrade **fallback plans**; transparency preserves trust (though does *not* directly cut downtime) |

---

## Section 1: Security Fundamentals & Threat Model

*Sources: [Lec1BasicSecurityConcept.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%201%20Security/Lec1BasicSecurityConcept.md), [cs425-w13-security-datacenter-outages.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Gen/cs425-w13-security-datacenter-outages.md), [FinalQuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Gen/FinalQuizNotes.md) Q7–Q8.*

### 1.1 Threats ↔ CIA Properties (1-to-1 Mapping)

| Threat | Definition | Countering CIA Property (Policy) |
| --- | --- | --- |
| **Leakage** | Unauthorized access/disclosure of data or service (e.g., learning your bank balance) | **Confidentiality** — prevent disclosure to unauthorized principals |
| **Tampering** | Unauthorized modification/alteration of data or service (e.g., altering balance) | **Integrity** — prevent unauthorized alteration or corruption (`FinalQuizNotes.md` Q7) |
| **Vandalism** | Interference with normal service with no direct attacker gain (e.g., DDoS) | **Availability** — keep service and data readable/writable for legitimate users |

Additional properties across Lesson 1:
- **Authentication:** proving identity (*"Is this really Alice?"*).
- **Authorization:** checking permissions (*"Is Alice allowed to perform operation $op$ on object $O$?"*).
- **Auditing:** post-hoc forensic accountability (*"How did Eve break in?"*) via continuous logging.
- **Non-Repudiation:** proving to a third party that the sender produced a message so the sender cannot later deny it (achieved via Digital Signatures in Lec 1.3).

### 1.2 Policy vs. Mechanism & The "Three Golden A's"

Following **Per Brinch Hansen's separation principle**, keep *what* must hold separate from *how* you enforce it so mechanisms can evolve without rewriting goals:
- **Security Policy (*What*):** high-level goals/properties — **Confidentiality, Integrity, Availability** (e.g., *"only authorized users may access files"*).
- **Security Mechanism (*How*):** concrete technical tools/protocols — **Encryption**, **ACLs**, **Capabilities**, **Digital Signatures**, **Certificates**, and the **Three "Golden A's"** (**Authentication**, **Authorization**, **Auditing**).
  - *Exam check (`FinalQuizNotes.md` Q8):* Given `{Availability, Confidentiality, Integrity, Encryption}`, **Encryption** is the mechanism; the other three are policies.

### 1.3 Concrete Network Attack Classes

- **Eavesdropping:** passively tapping the network to read traffic (causes leakage).
- **Masquerading (Spoofing):** impersonating another principal (identity theft).
- **Message Tampering:** intercepting and modifying packets in flight.
- **Replay Attack:** capturing legitimate past messages and re-transmitting them later to trick a receiver.
- **Denial of Service (DoS):** flooding a server/port so legitimate requests cannot be served (vandalism).
- **Man-in-the-Middle (Active Interposition):** attacker sits on all communication paths to read, alter, copy, replay, or substitute keys/messages (the explicit attacker model in Needham & Schroeder 1978 and reflection attacks in Lec 1.3).

### 1.4 Four-Step Secure System Design Methodology

Because an attacker's exact strength is unknown, L27 prescribes four steps:
1. **Specify an Attacker Model** explicitly tied to reality.
2. **Design mechanisms** that satisfy the security policy under that attacker model.
3. **Prove** the mechanisms satisfy the policy under that attacker model.
4. **Measure performance impact** (e.g., throughput) in the **common case (no attack)** — defenses too slow in normal operation will not be deployed.

---

## Section 2: Cryptography & Distributed Security Mechanisms

*Sources: [Lec2BasicCryptographyConcepts.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%201%20Security/Lec2BasicCryptographyConcepts.md), [Lec3ImplementingMechanismUsingCryptography.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%201%20Security/Lec3ImplementingMechanismUsingCryptography.md), [cs425-w13-security-datacenter-outages.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Gen/cs425-w13-security-datacenter-outages.md), [QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Gen/QuizNotes.md) Q1–Q8, [FinalQuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Gen/FinalQuizNotes.md) Q9 & Q30.*

**Standard Principal Cast:** Alice, Bob, Carol, Dave (legitimate); **Eve** (evil/eavesdropper); **Mallory** (malicious/active attacker); **Sara** (server). A **principal** is a process acting on behalf of a user.

### 2.1 Symmetric vs. Asymmetric Cryptography & Hybrid Encryption

| Dimension | Symmetric (Shared-Key) | Asymmetric (Public-Private) |
| --- | --- | --- |
| **Keys** | One shared secret $K_{AB}$ (`K_AB(K_AB(M)) = M`) | Matched inverse pair $(K_{A,\text{pub}}, K_{A,\text{priv}})$ |
| **Inverse Property** | Same key locks & unlocks | $K_{A,\text{priv}}(K_{A,\text{pub}}(M)) = M$ **and** $K_{A,\text{pub}}(K_{A,\text{priv}}(M)) = M$ (`QuizNotes.md` Q3) |
| **Speed** | **Fast** (bulk traffic) | **Expensive** in at least one direction (encrypt or decrypt) |
| **Key Distribution & Revocation** | $O(N^2)$ pairwise keys without AS; **hard group revocation** (kicking out 1 member forces all others to re-key) | $O(N)$ key pairs; **easier revocation** (rotate only affected principal's key); requires **PKI/CAs** to bind identity to $K_{\text{pub}}$ |
| **Examples (L27)** | **DES** (56-bit key, 64-bit blocks), **AES-256** (current standard) | **RSA**, **PGP** (hundreds–thousands of bits; longer = harder brute force) |

- **Hybrid Encryption (SSL/TLS pattern):** Real distributed systems use **asymmetric crypto** at connection setup to authenticate and negotiate a fresh **symmetric session key** $K_{AB}$, then use **$K_{AB}$** for fast bulk encryption. This satisfies both security policy and common-case performance.

### 2.2 Hash Functions, MAC/HMAC, and Digital Signatures

- **Cryptographic Hash Functions ($\text{Hash}(M)$):** Fast, deterministic, one-way (preimage-resistant), collision-resistant functions mapping arbitrarily large messages to a small fixed-size digest. *(L27 slides cite historical examples SHA-1, MD-5; modern systems use SHA-256/SHA-3.)*
- **MAC / HMAC *(textbook conceptual contrast; see Gaps)*:** $\text{MAC} = H(K_{AB}, M)$ uses a **shared secret key** $K_{AB}$ + hash.
  - Gives **Integrity + Authentication** (fast, symmetric-speed).
  - Does **NOT** give **Non-Repudiation**: because both Alice and Bob possess $K_{AB}$, Bob could compute $\text{MAC}(K_{AB}, M')$ himself and claim Alice sent it — no third party can adjudicate.
- **Digital Signatures (L27 core):** Must satisfy four properties: **Authentic**, **Unforgeable**, **Verifiable**, and **Non-repudiable**.
  - **Direct (slow):** $[M,\; K_{A,\text{priv}}(M)]$.
  - **Efficient hashed form (standard):** $[M,\; K_{A,\text{priv}}(\text{Hash}(M))]$ (`FinalQuizNotes.md` Q9).
  - **Why hash first? (`QuizNotes.md` Q6):** Hashing is **fast** and produces a **small** fixed-size digest so expensive asymmetric encryption runs only on a tiny digest (raw messages *can* be encrypted directly, just way too slowly).
  - **Verification:** Receiver computes $\text{Hash}(M)$, decrypts signature with $K_{A,\text{pub}}$, and checks equality.
  - **Signed-field boundary rule (`QuizNotes.md` Q7):** A signature protects **only the fields fed into the hash**. Any plaintext field left out of the hash (e.g., `certificate type` in a payment cert whose hash only covers `name + card number + CVV`) can be modified by an attacker without invalidating the signature!

### 2.3 Authentication Protocols: Nonces, Reflection Attacks, Tickets & Kerberos

#### A. Direct Shared-Key Authentication (5 Messages) — Safe
Alice and Bob already share $K_{AB}$ and exchange fresh random **nonces** ($R_A, R_B$ = *"number used once"*) to prove live possession of $K_{AB}$:
1. $A \to B: A$
2. $B \to A: R_B$
3. $A \to B: K_{AB}(R_B)$ *(Bob verifies Alice is live)*
4. $A \to B: R_A$
5. $B \to A: K_{AB}(R_A)$ *(Alice verifies Bob is live)*

#### B. Broken 3-Message "Optimized" Protocol → Reflection / Replay Attack
Piggybacking nonces compresses the handshake to 3 messages:
1. $A \to B: A, R_A$
2. $B \to A: R_B, K_{AB}(R_A)$
3. $A \to B: K_{AB}(R_B)$

**How Eve impersonates Alice without knowing $K_{AB}$ (2 parallel sessions):**
1. *(Session 1)* $\text{Eve} \to B: A, R_A$ *(Eve claims to be Alice)*
2. *(Session 1)* $B \to \text{Eve}: R_B, K_{AB}(R_A)$ *(Bob issues challenge $R_B$)*
3. *(Session 2)* $\text{Eve} \to B: A, R_B$ *(Eve opens a second session and sends Bob's own $R_B$ back as her challenge!)*
4. *(Session 2)* $B \to \text{Eve}: R_{B2}, K_{AB}(R_B)$ *(Bob obligingly encrypts his own challenge under $K_{AB}$)*
5. *(Session 1)* $\text{Eve} \to B: K_{AB}(R_B)$ *(Eve finishes Session 1; Bob accepts Eve as Alice!)*

> **Core Lesson:** Never design a protocol that turns a principal into an **encryption oracle for its own challenges** (fix by distinguishing initiator/responder roles inside encrypted payloads, using directional keys, or keeping responder verification before answering).

#### C. Indirect Authentication via an Authentication Server (AS), Needham–Schroeder & Kerberos
When Alice and Bob do not share a key, a trusted third-party **Authentication Server (AS)** (e.g., Kerberos KDC) shares $K_{A,AS}$ with Alice and $K_{B,AS}$ with Bob.

- **Simplified L27 Ticket Protocol (slide 21):**
  1. $A \to AS: A, B$
  2. $AS \to A: \underbrace{K_{A,AS}(K_{AB}),\; K_{B,AS}(K_{AB})}_{\text{Ticket}}$
  3. $A \to B: A,\; K_{B,AS}(K_{AB})$
  - **Ticket (`QuizNotes.md` Q5):** an encrypted token issued by a trusted third party containing identity info and a fresh shared session key so two clients can authenticate over an insecure channel.

- **Full Needham–Schroeder (1978) (cited in L27 & Coulouris §11.6):**
  1. $A \to AS: A, B, N_A$
  2. $AS \to A: \{N_A, B, K_{AB}, \{K_{AB}, A\}_{K_{B,AS}}\}_{K_{A,AS}}$
     - Including $B$ stops an intruder from substituting another party $X$.
     - Including $N_A$ stops replay of an old AS reply forcing reuse of an old session key.
  3. $A \to B: \{K_{AB}, A\}_{K_{B,AS}}$
  4. $B \to A: \{N_B\}_{K_{AB}}$; then $A \to B: \{N_B - 1\}_{K_{AB}}$.
  - **Remaining Needham–Schroeder gap:** $B$ cannot tell whether a ticket's $K_{AB}$ is fresh (an old compromised session key could be replayed) unless $B$ stores all past keys forever.
  - **Kerberos fix:** Embeds **timestamps and lifetimes** in tickets (using loosely synchronized clocks) and separates AS + Ticket-Granting Service (TGS).

### 2.4 Digital Certificates & PKI Chains of Trust

- **Purpose:** Prevent key-substitution (MitM) attacks by cryptographically binding an identity to an attribute (public key or account number).
- **Three defining properties:** **Standard format**, **transitivity** (chained certs), and **termination at a trusted root authority**.
- **Exact L27 3-Hop Chain Example:**
  1. **Alice's Account Cert** (`Alice`, Acct `12345`, CA: Charlie's Bank) → signed with $K_{C,\text{priv}}(\text{Hash}(\text{Name} + \text{Account}))$.
  2. **Charlie's Bank Public Key Cert** (`Charlie's Bank`, $K_{C,\text{pub}}$, CA: Banker's Federation) → signed with $K_{F,\text{priv}}(\text{Hash}(\text{Name} + K_{C,\text{pub}}))$.
  3. **Banker's Federation Public Key Cert** (`Banker's Federation`, $K_{F,\text{pub}}$, CA: Verisign) → signed with $K_{\text{Verisign},\text{priv}}(\text{Hash}(\text{Name} + K_{F,\text{pub}}))$.
- Verification walks backward (`Alice ← Charlie's Bank ← Banker's Federation ← Verisign`) until hitting Verisign's pre-installed trusted root public key.

### 2.5 Authorization: Access Control Matrix, ACLs vs. Capabilities

A full 2D **Access Control Matrix** (`principals × objects`) is huge and sparse, so distributed systems slice it ([Lec3ImplementingMechanismUsingCryptography.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%201%20Security/Lec3ImplementingMechanismUsingCryptography.md), [QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Gen/QuizNotes.md) Q1–Q2):

| Mechanism | Matrix Slice | Stored Where | Key Characteristic |
| --- | --- | --- | --- |
| **Access Control List (ACL)** | **Column** (per file/object) | At the server | Lists allowed users + permissions for each file/directory |
| **Capability List** | **Row** (per user/principal) | Held by principal/client | Lists files + permissions a user can access; splittable into unforgeable per-`(user, file)` **capabilities** handed to clients like signed certificates |

---

## Section 3: Datacenter Outage Case Studies & Lessons

*Sources: [Lec1WhatCausesDisasters.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%202%20Datacenter%20Outage%20Studies/Lec1WhatCausesDisasters.md) through [Lec5WrapUp.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%202%20Datacenter%20Outage%20Studies/Lec5WrapUp.md), [QuizNotes.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Gen/QuizNotes.md) Q9–Q10.*

### 3.1 General Taxonomy: What Causes Datacenter Disasters?

- **#1 Cause (~70%): Human Error** — far exceeding power outages, overheating, fire, and DoS attacks ([Lec1WhatCausesDisasters.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%202%20Datacenter%20Outage%20Studies/Lec1WhatCausesDisasters.md)).
- **Why redundancy still fails:** correlated human mistakes hit primary and backup simultaneously:
  - Deleted $38B Alaska Permanent Fund DB *and* its backup.
  - Pulled the wrong controller / unauthorized repair on redundant SANs (State of Virginia, DBS Bank).
  - Drained one server in an active/active pair for upgrade, then shut down the *operating* server.
  - Wrong breaker sequence killed UPS (`hosting.com`, 1–5 hrs); contractor tripped Oakland ATC.
  - Fire-suppression test left alarm actuator enabled → loud siren vibrated and damaged hard disks + virtual backup disks (Brendan Gregg's *"Shouting in the Datacenter"*).
  - Empty DNS zone file upload took down 13 million German websites.
- **Why outages get prolonged (`QuizNotes.md` Q9):** (1) latent bugs surfaced only under failure states, (2) continuing incoming traffic/retries, and (3) aggressive unthrottled automated recovery without backoff.
- **FA2025 Shift Toward Automation ("Agents"):** As ops shift to automated scripts/AI agents, the ~70% human-error share migrates into automated software bugs — demanding formal safety checks and guardrails.

### 3.2 Case Study 1: AWS EBS Outage (April 21, 2011)

- **Setup:**
  - **Topology:** AWS Region (`us-east-1`) contains multiple **Availability Zones (AZs)**; each EBS cluster ran inside **one AZ**.
  - **Two unequal networks:** A high-bandwidth **primary network** (EC2 I/O, node-to-node, control plane) and a low-capacity **secondary (replication) network**.
  - **Design priorities:** EBS prioritized durability (aggressive re-mirroring) and consistency (blocking/"stuck" volumes until the regional **EBS control plane** elected a new primary).
- **Exact Cascade:**
  1. **12:47 AM PDT (Human Trigger):** Routine primary-network capacity upgrade mistakenly shifted traffic from a primary router onto the low-capacity **secondary network** instead of another primary router. Primary traffic broke and the secondary network collapsed, isolating EBS nodes.
  2. **Re-Mirroring Storm (13% AZ volumes stuck):** Even after routing rollback, isolated primaries assumed mirrors had failed and aggressively hunted for free space simultaneously → free capacity ran out immediately.
  3. **Regional Control-Plane Thread Starvation:** Exhausted cluster stalled `CreateVolume` APIs; **long timeouts** filled the regional thread pool, breaking EBS APIs across *all* `us-east-1` AZs (disabling `CreateVolume` at 2:40 AM briefly restored APIs at 2:50 AM).
  4. **5:30 AM Second Wave (No Backoff + Race Condition):** Unthrottled retries (no backoff) drove extreme connection load, activating a low-probability **race condition** that crashed EBS nodes → more primary re-negotiations → regional API brown-out.
  5. **Containment:** 8:20 AM severed degraded AZ from regional control plane; 11:30 AM halted futile re-mirroring; noon fixed a shadowed EBS-attach API bug.
- **Impact & Long Tail:** Recovery lasted **$\ge 3.5$ days** (physically adding storage; refusing to reuse failed nodes until volumes recovered). **0.07%** of volumes were permanently lost; **multi-AZ** customer deployments mostly escaped while single-AZ EC2/RDS went down.

### 3.3 Case Study 1B (UIUC FA2025 Update): AWS `us-east-1` DynamoDB Outage (Oct 19–20, 2025)

*Added in UIUC FA2025 L28 slides 30–37; high-value CS 425 concurrency case study ([Lec2AWSOutage.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%202%20Datacenter%20Outage%20Studies/Lec2AWSOutage.md)).*

- **Root Cause (Check-Then-Act / TOCTOU Race):** DynamoDB DNS used a **DNS Planner** and three independent **DNS Enactors** (one per AZ). Each Enactor performed only a **one-time freshness check** at startup:
  1. **Slow Enactor** checked `plan_old`, started applying `plan_new`, and stalled.
  2. **Fast Enactor** applied `plan_newest` and ran **plan cleanup**, deleting old plans (including `plan_new`).
  3. **Slow Enactor** finally wrote its stale `plan_new` over `plan_newest` (bypassing its stale startup check); cleanup deleted that now-active plan → left `dynamodb.us-east-1.amazonaws.com` **empty**.
- **Three-Stage Cascade (~14.5 hrs):**
  1. **DynamoDB DNS dark (11:48 PM–2:32 AM):** Regional services couldn't resolve DynamoDB.
  2. **EC2 DWFM (DropletWorkflow Manager) congestive collapse (2:25–5:28 AM):** Health checks depended on DynamoDB → droplet **leases** expired → DWFM refused to renew expired leases and tried to create brand-new leases for every droplet at once → congestive collapse.
  3. **Network Manager & NLB flip-flopping (5:28 AM–2:09 PM):** Lease flood backlogged Network Manager; delayed network state caused **NLB** health checks to flip-flop failed/healthy, churning DNS even on **multi-AZ NLBs** until automated health checks were disabled.
- **Core CS 425 Lesson:** Never assume code runs "fast enough" to omit concurrency control — **"asynchrony is a way of life"** (re-validate version at *write time*, like Week 10 Optimistic Concurrency Control).

### 3.4 Case Study 2: Facebook Outage (September 23, 2010)

- **Architecture:** Persistent DB cluster + distributed cache + automated config-verification system that replaced invalid cached entries from the DB.
- **Exact Cascade ([Lec3FacebookOutage.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%202%20Datacenter%20Outage%20Studies/Lec3FacebookOutage.md)):**
  1. **Trigger:** Engineers pushed an **invalid configuration value** directly to the **persistent store**.
  2. **DB Stampede:** Every client saw the invalid value and tried to "self-heal" by querying the DB cluster → **hundreds of thousands of QPS**.
  3. **Self-Sustaining Feedback Loop:** Even *after* fixing the bad config value, overloaded DBs returned **errors**. Clients treated DB errors as invalid values, **deleted the cache entry**, and retried immediately with **no backoff** ("rinse-n-repeat").
  4. **Recovery (~2.5 hrs):** Engineers had to **shut down the entire website** to cut load to zero, let DBs recover, and slowly re-admit users to warm caches.
- **Lessons:** Redesign naive self-healing; never treat a backend error/timeout as invalid data to delete from cache; enforce **client-side exponential backoff** (wait 2× longer after each failure, as in IEEE 802.11).

### 3.5 Case Study 3: The Planet Outage (May 31, 2008)

- **Background:** 4th-largest web host (~22,000 businesses/customers across 6 DCs: 2 Houston, 4 Dallas) (corrected 2026-12-11: was ~22,000 websites; source T2, Availability Digest "The Planet Blows Up" Sept 2008, cited on CS 425 L28 slide 25).
- **Exact Sequence ([Lec4ThePlanetOutage.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%202%20Datacenter%20Outage%20Studies/Lec4ThePlanetOutage.md)):**
  1. **5:55 PM** *(slide time; ~4:55 PM CDT local)*: **Transformer short circuit** in H1 Houston DC ignited a fire → secondary **UPS battery-fume explosion** blew out three first-floor walls.
  2. **Physical Lockout:** **Zero customer servers were damaged**, yet all **9,000 servers** (7,500 businesses) went dark because the **fire department evacuated the building**, **forbade running backup generators**, and barred entry until 10:00 PM.
  3. **Slow Restoration:** Critical servers were manually moved via **pickup trucks** (bottlenecked by destination power/cooling). Second-floor power returned June 2 (5:00 PM); first-floor racks restored through **June 4**. Frequent updates (every **15 min – 1 hr**) preserved trust.
- **Lessons:** In-building redundancy (UPS, diesel generators) fails together under a physical lockout → requires cross-DC or cross-provider **Business Continuity Plans (BCP)**, trading off cost (**"insurance premiums"**) against **vendor data lock-in** (FA2025 slide 29 cites UC Berkeley's **Sky Computing**).

### 3.6 Course Wrap-Up Themes & Cross-Week Connections

- **Communication vs. Active Downtime (`QuizNotes.md` Q10!):**
  - *Preserves trust (does NOT directly reduce downtime):* frequent status updates, real-time dashboards, service credits, and candid post-mortems (AWS/FB/The Planet vs. **RIM Apr 2007** [no technical details] and **Hostway Jul 2007** [promised 12h move, took 3–7 days]).
  - *Directly reduces downtime:*
    - Cross-DC / cross-provider replication (BCP).
    - **Testing failover in advance** (**American Eagle** failed to fail over during a real disaster).
    - **Upgrade fallback plans** and **circuit-breakers/backoff** to break cascading chains.
    - Unambiguous runbooks — **Google App Engine** outage was prolonged by conflicting doc versions → mark obsolete docs **"deprecated"**.
- **External & Planned Outages:**
  - *DoS attacks:* Lesson 1 Availability threat.
  - *Undersea cable cuts & DNS outages / government blocking:* mitigated via **alternate DNS services**.
  - *Planned maintenance (OS/kernel upgrades):* demands strict documented steps + rollback plans.
- **How Outages Tie Back to Earlier CS 425 Weeks:**
  - *Failure Detectors & Partitions (Weeks 2–3):* Network partition looked like node death → triggered EBS re-mirroring storm.
  - *CAP / Strong Consistency (Weeks 5–6):* EBS blocked ("stuck") volumes to preserve consistency during primary election.
  - *Leases (Week 9 Chubby):* Mass lease expiration in Oct 2025 AWS DWFM caused congestive collapse when expired leases couldn't be renewed.
  - *Optimistic Concurrency Control (Week 10):* Oct 2025 Enactor bug was a classic missing write-time validation (TOCTOU) race.

---

## How Indy Could Twist This on the Final ("Exam Traps" & Scenario Twists)

1. **Key-Swap Trap in Asymmetric Encryption / Combined Sign-and-Encrypt**
   - *Twist:* Alice encrypts $M$ with **Alice's private key** thinking only Bob can read it (or swaps $K_1, K_2$ when combining secrecy + authentication).
   - *Trap Defense:* Encrypting with $K_{A,\text{priv}}$ gives **zero confidentiality** because *anyone* has $K_{A,\text{pub}}$ (`QuizNotes.md` Q4). For Bob → Charlie with confidentiality + authentication (`FinalQuizNotes.md` Q30), use **inner = Bob's private key ($K_1$)** and **outer = Charlie's public key ($K_2$)**: $K_{C,\text{pub}}(K_{B,\text{priv}}(M))$. (Remember: Bob doesn't even *have* Charlie's private key!)

2. **Partial-Field Signature Forgery Trap**
   - *Twist:* A digital certificate has fields `{A, B, C, D}` sent in plaintext, but the CA's signature is $K_{CA,\text{priv}}(\text{Hash}(A, B, C))$. What can Mallory modify?
   - *Trap Defense:* Mallory can freely alter **$D$** without invalidating the signature (`QuizNotes.md` Q7). Never assume a valid signature protects every field in a packet — check *exactly* what went into `Hash(...)`.

3. **MAC vs. Digital Signature Non-Repudiation Trap**
   - *Twist:* Alice and Bob share $K_{AB}$ and authenticate messages using a MAC/HMAC (or symmetric encryption). Alice later denies sending $M$. Can Bob prove to a judge that Alice sent $M$?
   - *Trap Defense:* **No.** Symmetric mechanisms (MAC/HMAC, $K_{AB}(M)$) never provide **non-repudiation** because Bob also holds $K_{AB}$ and could have forged the tag himself. Only an asymmetric **digital signature** ($K_{A,\text{priv}}(\text{Hash}(M))$) provides non-repudiation.

4. **Protocol Shortcut / Missing Nonce Trap (Replay & Reflection)**
   - *Twist:* Indy removes a nonce from Needham–Schroeder / challenge-response or compresses the 5-message handshake into 3 messages and asks what breaks.
   - *Trap Defense:* Removing nonces enables **replay attacks** (re-sending old encrypted replies or stale tickets). Compressing to 3 messages enables Eve's **two-session reflection attack** where Bob acts as an encryption oracle for his own challenge $R_B$.

5. **Self-Healing Amplification & "What Actually Cuts Downtime?" Trap**
   - *Twist:* A scenario asks whether aggressive automated recovery (immediate cache-miss DB reload / immediate re-mirroring without backoff) or frequent post-mortems/status updates reduces outage duration.
   - *Trap Defense:* Unthrottled self-healing **amplifies** outages (AWS 2011 re-mirroring storm + Facebook 2010 DB error feedback loop — fix requires **client-side exponential backoff** and never deleting cache on DB error). Meanwhile, frequent status updates and post-mortems build **customer trust** but do **NOT** directly reduce active downtime (`QuizNotes.md` Q10).

---

## Local Note Gaps & Gotchas

- **MAC / HMAC & SSL/TLS Handshake Internals Not Detailed in L27 Slides:** Local notes ([Lec2BasicCryptographyConcepts.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%201%20Security/Lec2BasicCryptographyConcepts.md), [Lec3ImplementingMechanismUsingCryptography.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%201%20Security/Lec3ImplementingMechanismUsingCryptography.md)) cover hybrid encryption conceptually (referencing Coulouris §11.6 for TLS/Kerberos) and cover hashes + digital signatures, but have no dedicated slide on HMAC construction or TLS handshake message steps. The MAC non-repudiation contrast above is included for completeness against conceptual exam questions.

- **Legacy Hash Algorithms on L27 Slides:** L27 cites **MD-5** and **SHA-1** as hash examples (and **DES** for symmetric). Know them as the lecture's named examples, while recognizing **AES-256** and **SHA-256/SHA-3** as modern secure standards.

- **FA2025 On-Campus Additions Missing from Older Coursera Videos:** The **October 2025 AWS `us-east-1` DynamoDB Enactor outage**, the **Sky Computing** note on The Planet slide, and the **operational "agents" guardrails** update (L28 slides 29–37) appear in UIUC's FA2025 decks and local Week 13 notes, even though they post-date the recorded Coursera MOOC videos.

- **Simplified Slide Ticket vs. Full Needham–Schroeder / Kerberos:** L27 slide 21 shows a minimal 3-step ticket flow without nonces or timestamps; full Needham–Schroeder (1978) adds $N_A, B, N_B$, and **Kerberos** adds **timestamps/lifetimes** to stop replay of old tickets. Know both levels.

- **Timestamp Discrepancy in The Planet Notes:** L28 slides list **5:55 PM** on May 31, 2008, whereas local Houston time was ~**4:55 PM CDT** (explicitly noted in [Lec4ThePlanetOutage.md](file:///Users/isaacsimms/Desktop/repos/MCS-UIUC/Distributed%20Systems%20-%20CS425/Week13/Lesson%202%20Datacenter%20Outage%20Studies/Lec4ThePlanetOutage.md)) — neither exact minute is exam-critical; focus on the **transformer short → UPS fume explosion → fire-dept generator lockout** chain.
