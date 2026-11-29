# Lecture 1.3: Implementing Mechanism using Cryptography (Lesson 1: Security)

Cloud Computing Concepts, Part 2 (Indranil Gupta). CS425 Week 13 (matches UIUC L27 Security, slides 17–28).

(Agent generated)

## TLDR

Cryptography turns the abstract Golden A's into concrete protocols: nonces and shared keys (or trusted authentication servers) prove live identity, private-key encryption of a message hash creates unforgeable digital signatures, chained signatures anchored at a trusted root form digital certificates, and ACLs or capability lists enforce authorization. The central warning of the lecture is that subtle protocol shortcuts — such as compressing a 5-message handshake into 3 messages — can accidentally turn a victim into an encryption oracle for a reflection/replay attack.

**Nonce:** a fresh random number used once in a protocol exchange so a party can prove live possession of a key rather than replaying an old message. **Digital certificate:** a standardized statement signed by a certifying authority that binds an identity to an attribute (such as a public key or account number) and chains back to a trusted root authority.

## Key sections and what to retain

### 1. Direct authentication and why the 3-message optimization breaks

Two parties who already share a secret key can prove each other's identity by challenging each other with fresh random numbers — but trimming messages carelessly lets an attacker bounce a victim's own challenge back at them.

- **Direct authentication using a shared key `K_AB` (5 messages):**
  1. `A -> B: A`
  2. `B -> A: R_B` *(fresh random nonce)*
  3. `A -> B: K_AB(R_B)` *(Bob computes `K_AB(R_B)` and matches; Bob now knows Alice is Alice)*
  4. `A -> B: R_A` *(fresh random nonce)*
  5. `B -> A: K_AB(R_A)` *(Alice checks; Alice now knows Bob is Bob)*
- **Attempted 3-message optimization (piggybacking nonces):**
  1. `A -> B: A, R_A`
  2. `B -> A: R_B, K_AB(R_A)`
  3. `A -> B: K_AB(R_B)`
- **Reflection / replay attack by Eve on the 3-message protocol:** Eve does not know `K_AB`, yet impersonates Alice to Bob by opening two parallel sessions:
  1. *(Session 1)* `Eve -> B: A, R_A` *(Eve pretends to be Alice)*
  2. *(Session 1)* `B -> Eve: R_B, K_AB(R_A)` *(Bob replies with challenge `R_B`)*
  3. *(Session 2)* `Eve -> B: A, R_B` *(Eve opens a second session and sends Bob's own `R_B` as her challenge)*
  4. *(Session 2)* `B -> Eve: R_B2, K_AB(R_B)` *(Bob encrypts `R_B` under `K_AB` for her)*
  5. *(Session 1)* `Eve -> B: K_AB(R_B)` *(Eve returns `K_AB(R_B)` to finish Session 1; Bob accepts Eve as Alice)*

**Builds on:** replay and masquerading attacks from Lecture 1.1 and shared keys from Lecture 1.2.

**Retain:** encryption alone does not guarantee authentication without freshness (nonces), and a protocol must never allow an attacker to use a principal as an encryption oracle for its own challenges.

### 2. Indirect authentication via an Authentication Server (AS)

When Alice and Bob do not already share a key, they rely on a trusted third party — an Authentication Server (such as Verisign or a Kerberos KDC) — that already shares a long-term key with each of them.

- Alice shares `K_{A,AS}` with AS; Bob shares `K_{B,AS}` with AS.
- **Simplified ticket-based flow (slide 21):**
  1. `A -> AS: A, B` *(Alice asks AS to talk to Bob)*
  2. `AS -> A: K_{A,AS}(K_{A,B}), K_{B,AS}(K_{A,B})` *(AS mints a fresh session key `K_{A,B}` and returns a **Ticket**)*
  3. `A -> B: A, K_{B,AS}(K_{A,B})` *(Alice decrypts her half to get `K_{A,B}` and forwards Bob's encrypted half to Bob)*
- Only Alice can decrypt `K_{A,AS}(K_{A,B})` and only Bob can decrypt `K_{B,AS}(K_{A,B})`, so both end up holding `K_{A,B}`.
- **Primary-source depth (Needham & Schroeder 1978 / Coulouris §11.6):** the full Needham–Schroeder protocol binds Alice's nonce `N_A` and Bob's name `B` inside Alice's encrypted reply (`{N_A, B, K_{A,B}, {K_{A,B}, A}_{K_{B,AS}}}_{K_{A,AS}}`) and finishes with a nonce handshake under `K_{A,B}` (`{N_B}_{K_{A,B}}`, `{N_B - 1}_{K_{A,B}}`). Because Bob still cannot tell if an old ticket is being replayed without remembering all past keys, systems like **Kerberos** add timestamps/lifetimes to tickets.

**Retain:** an Authentication Server avoids pairwise pre-shared keys by issuing a **ticket** whose two halves let only Alice and Bob recover a fresh session key `K_{A,B}`.

### 3. Digital signatures

A digital signature plays the exact role of a handwritten signature on paper — proving who authored a document and that it has not been altered — by locking a short fingerprint of the message with the sender's private key.

- Four required properties: **Authentic**, **Unforgeable**, **Verifiable**, and **Non-repudiable** (Alice cannot later deny signing it).
- **Direct form:** Alice encrypts the message with her **own private key**, sending `[M, K_{A,priv}(M)]`; anyone can verify it with `K_{A,pub}`.
- **Efficient hashed form:** because public-key crypto is slow on large messages, Alice computes a fast one-way cryptographic hash (slides cite SHA-1, MD-5) and signs only the small digest: `[M, K_{A,priv}(Hash(M))]`. Verifiers hash `M`, decrypt the signature with `K_{A,pub}`, and check that the two digests match.

**Builds on:** the `K_Apub(K_Apriv(M)) = M` property and asymmetric cost trade-off from Lecture 1.2.

**Retain:** secrecy uses the *receiver's public key*; signing uses the *sender's private key* over `Hash(M)` — `[M, K_{A,priv}(Hash(M))]`.

### 4. Digital certificates and chains of trust

A public key is useless if an attacker can substitute their own key and claim it belongs to Alice's bank, so certificates use digital signatures to vouch for identity-to-key bindings all the way up to an authority you already trust.

- **Digital certificates** have three defining traits: a **standard format**, **transitivity** (chains of certificates), and a chain that **must terminate at a trusted root authority**.
- **Lecture 3-hop chain example (Alice's bank account):**
  1. **Alice's Account Certificate** (Name: Alice, Account: 12345, CA: Charlie's Bank) → signed with `K_{C,priv}(Hash(Name + Account number))`.
  2. **Charlie's Bank Public Key Certificate** (Name: Charlie's Bank, Public Key: `K_{C,pub}`, CA: Banker's Federation) → signed with `K_{F,priv}(Hash(Name + Public key))`.
  3. **Banker's Federation Public Key Certificate** (Name: Banker's Federation, Public Key: `K_{F,pub}`, CA: Verisign) → signed with `K_{Verisign,priv}(Hash(Name + Public key))`.
- Verification traces backward (`Alice ← Charlie's Bank ← Banker's Federation ← Verisign`) until reaching Verisign's trusted root key.

**Retain:** certificates make trust transitive via signed chains, but verification always bottoms out at a root authority whose public key you already trust.

### 5. Authorization: Access Control Matrix, ACLs, and Capabilities

Once the system knows *who* is calling, it still needs a compact way to decide *which* operations that principal is allowed to run on which objects.

- Conceptually, permissions form an **Access Control Matrix** with one entry per `(principal, object)` pair stating allowed access modes. In real systems this matrix is **huge** (thousands of principals × millions of objects) and **sparse** (mostly "no access"), so systems store compressed slices:

| Mechanism | Matrix Slice | Stored Where | How It Works |
| --- | --- | --- | --- |
| **Access Control List (ACL)** | Per object (column) | At the server | Each object keeps a list of allowed principals and their access modes |
| **Capability List** | Per principal (row) | Held by principal / client | Lists objects a principal may access and modes; can be split into per-`(principal, file)` **capabilities** and handed to clients like signed certificates |

**Builds on:** the per-file ACL header metadata from Week 12 (Lecture 1.1, File System Abstraction).

**Retain:** ACLs store permissions *per object at the server*; capability lists store permissions *per principal* and can be split into unforgeable per-object tokens handed to clients.

## Recap

- Direct shared-key authentication uses 5 messages with fresh nonces (`R_A`, `R_B`); shrinking it to 3 messages enables Eve's interleaved **reflection/replay attack**.
- Indirect authentication uses an **Authentication Server** to issue a ticket (`K_{A,AS}(K_{A,B}), K_{B,AS}(K_{A,B})`) giving Alice and Bob a shared session key (Needham–Schroeder / Kerberos).
- Digital signatures are authentic, unforgeable, verifiable, and non-repudiable, computed efficiently as `[M, K_{A,priv}(Hash(M))]`.
- Digital certificates chain signed bindings backward until reaching a **trusted root authority** (e.g., Alice ← Charlie's Bank ← Banker's Federation ← Verisign).
- Because an Access Control Matrix is large and sparse, authorization uses **ACLs** (per object, at server) or **Capability Lists** (per principal, splittable into client-held tokens).

## Sources

- Indranil Gupta & Aishwarya Ganesan, *CS 425 / ECE 428 Distributed Systems (Fall 2025), Lecture 27: Security*, slides 17–28 ([L27.FA25.pdf](https://courses.grainger.illinois.edu/cs425/fa2025/L27.FA25.pdf)).
- R. M. Needham & M. D. Schroeder, "Using Encryption for Authentication in Large Networks of Computers," *Communications of the ACM* 21(12), Dec. 1978 ([ACM DL](https://dl.acm.org/doi/10.1145/359657.359659)).
- Coulouris, Dollimore, Kindberg, & Blair, *Distributed Systems: Concepts and Design* (5th ed.), Ch. 11 Security, §§11.4, 11.6 ([CDK5 contents](https://www.cdk5.net/contents)).
