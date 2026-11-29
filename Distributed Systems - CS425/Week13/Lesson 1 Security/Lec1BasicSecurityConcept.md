# Lecture 1.1: Basic Security Concept (Lesson 1: Security)

Cloud Computing Concepts, Part 2 (Indranil Gupta). CS425 Week 13 (matches UIUC L27 Security, slides 2–8).

(Agent generated)

## TLDR

Securing a distributed system starts by naming what can go wrong, deciding *what* guarantees the system must uphold (policy), and separating that from *how* those guarantees are enforced (mechanism). Because you never know exactly how strong a real attacker is, every security design begins with an explicit attacker model and must be evaluated both for correctness under that model and for overhead in the normal no-attack case.

**Security policy:** a specification of *what* a secure system must accomplish (such as preserving confidentiality, integrity, and availability). **Security mechanism:** the concrete technical tool or protocol that defines *how* the policy is enforced (such as encryption, access control lists, or capabilities).

## Key sections and what to retain

### 1. Security threats and the CIA properties

Every security risk in a distributed system boils down to someone seeing what they shouldn't, changing what they shouldn't, or stopping legitimate users from getting work done.

- The lecture defines three fundamental **threats** and maps each directly to one **CIA property**:
  - **Leakage** — unauthorized access to a service or data (e.g., someone learns your bank balance) → countered by **Confidentiality** (protection against disclosure to unauthorized individuals).
  - **Tampering** — unauthorized modification of a service or data (e.g., someone alters your bank balance) → countered by **Integrity** (protection against unauthorized alteration or corruption).
  - **Vandalism** — interference with normal service without direct gain to the attacker (e.g., Denial of Service) → countered by **Availability** (ensuring the service and data remain readable and writable).

**Retain:** CIA is a 1-to-1 counter to the three threats: Confidentiality → Leakage, Integrity → Tampering, Availability → Vandalism.

### 2. Common network attacks

Because distributed systems communicate over networks that attackers can observe or inject into, abstract threats show up as five recurring concrete attacks.

- **Eavesdropping:** tapping into the network to passively read traffic (causes leakage).
- **Masquerading:** pretending to be another user or process, i.e., identity theft.
- **Message tampering:** intercepting and modifying messages in flight.
- **Replay attack:** recording legitimate past messages and re-sending them later to trick a receiver.
- **Denial of service (DoS):** bombarding a server or port with traffic so legitimate requests cannot be served.

**Retain:** network attackers are not just passive readers; protocols must defend against impersonation, modified packets, replayed old packets, and traffic floods.

### 3. Separating policy from mechanism — and the Golden A's

Just as you separate *what* rules a building must enforce from *how* locks and badge readers enforce them, secure systems keep policy independent of mechanism so mechanisms can change without redefining the goal.

- Following Per Brinch Hansen's separation principle:
  - **Policy** states *what* must hold (e.g., in a file system, only authorized individuals may access files — enforcing CIA properties).
  - **Mechanism** states *how* it is achieved (e.g., encryption, capabilities, ACLs).
- Core mechanisms center on the **Three "Golden A's"**:
  - **Authentication:** verifying identity — *is the user over the network claiming to be Alice really Alice?*
  - **Authorization:** checking permissions — *we know this is Alice, but is she allowed to perform this operation on this object?*
  - **Auditing:** post-hoc accountability — *how did Eve breach defenses?* Typically implemented by continuously logging all operations.

**Retain:** policy is *what* (CIA); mechanism is *how* (Golden A's: Authentication = who you are, Authorization = what you may do, Auditing = what happened).

### 4. Designing secure systems

You cannot design a meaningful defense against an undefined enemy, and a defense that makes everyday operation too slow will never be deployed.

- Because you never know an attacker's exact power, the lecture gives a four-step design methodology:
  1. **Specify an Attacker Model:** state the attacker's capabilities explicitly, tied to reality.
  2. **Design mechanisms** that satisfy the security policy under that attacker model.
  3. **Prove** that the mechanisms satisfy the policy under the attacker model.
  4. **Measure performance impact** (e.g., throughput) in the common case — when no attack is occurring.

**Retain:** security is always relative to an explicit attacker model, and its cost must be acceptable in the no-attack common case.

*Next:* Lecture 1.2 introduces basic cryptography as the core building block for implementing these mechanisms.

## Recap

- Three threats map directly to CIA: Leakage → Confidentiality, Tampering → Integrity, Vandalism → Availability.
- Five common attacks: eavesdropping, masquerading, message tampering, replay, and denial of service.
- Keep **policy** (*what* must be achieved) separate from **mechanism** (*how* it is enforced).
- The **Golden A's** are Authentication (verify identity), Authorization (check permission), and Auditing (continuous logging to trace breaches).
- Secure design follows four steps: state a realistic attacker model, design mechanisms, prove they meet policy under that model, and measure common-case (no-attack) performance overhead.

## Sources

- Indranil Gupta & Aishwarya Ganesan, *CS 425 / ECE 428 Distributed Systems (Fall 2025), Lecture 27: Security*, slides 2–8 ([L27.FA25.pdf](https://courses.grainger.illinois.edu/cs425/fa2025/L27.FA25.pdf)).
- Coulouris, Dollimore, Kindberg, & Blair, *Distributed Systems: Concepts and Design* (5th ed.), Ch. 11 Security, §§11.1–11.2 ([CDK5 contents](https://www.cdk5.net/contents)).
