# Lecture 1.2: Basic Cryptography Concepts (Lesson 1: Security)

Cloud Computing Concepts, Part 2 (Indranil Gupta). CS425 Week 13 (matches UIUC L27 Security, slides 9–16).

(Agent generated)

## TLDR

Cryptography locks messages with keys so only authorized principals can read or prove who sent them. Symmetric (shared-key) cryptography is fast but hard to manage and revoke across groups, while asymmetric (public-private) cryptography solves key distribution and supports signing at a much higher computational cost — so real systems combine both, using public-key crypto to agree on a shared session key and symmetric crypto for the bulk traffic.

**Key:** a sequence of bytes assigned to a principal that locks (encrypts) plaintext into ciphertext or unlocks (decrypts) ciphertext back into plaintext. **Principal:** a process that carries out actions on behalf of a user (standard cast: Alice, Bob, Carol, Dave; Eve = evil, Mallory = malicious, Sara = server).

## Key sections and what to retain

### 1. Principals, keys, and encryption

Before discussing protocols, security uses a standard cast of actors and treats messages and keys simply as byte sequences transformed by locking and unlocking functions.

- **Principals** are processes acting on behalf of users: Alice, Bob, Carol, Dave (legitimate parties), **Eve** (typically evil/eavesdropper), **Mallory** (typically malicious/active attacker), and **Sara** (typically server).
- **Encryption** takes `Plaintext (message bytes) + Key → Ciphertext (encoded bytes)`.
- **Decryption** takes `Ciphertext + Key → Plaintext (original message bytes)`.
- Without the matching key, no one can decode the ciphertext.

**Retain:** encryption maps plaintext to ciphertext with a key; security rests on keeping the decryption key secret, not on hiding the algorithm.

### 2. Symmetric (shared-key) cryptography

In a symmetric system, two communicating parties share a single secret key that both locks and unlocks their messages — like a house key copied for two people.

- Notation: `K_A` is Alice's private secret key; `K_AB` is a key shared *only* by Alice and Bob.
- The **same key** (`K_AB`) encrypts and decrypts: `K_AB(K_AB(M)) = M`.
- Lecture examples:
  - **DES (Data Encryption Standard):** historical standard using a 56-bit key operating on 64-bit message blocks.
  - **AES (Advanced Encryption Standard):** state-of-the-art symmetric cipher using 256-bit keys.

**Retain:** symmetric cryptography uses one shared secret key for both encryption and decryption, and is fast enough for bulk data.

### 3. Asymmetric (public-private) cryptography

In an asymmetric system, every principal holds a matched pair of keys — one published to the world and one kept strictly secret — and whatever one key locks, *only* the other key can open.

- Notation: `K_Apriv` is Alice's **private key** (known only to Alice); `K_Apub` is Alice's **public key** (known to everyone, distributed via **PKI** — Public Key Infrastructure).
- **Confidentiality direction:** to send a secret message `M` readable only by Bob, Alice encrypts with **Bob's public key** (`K_Bpub(M)`), and only Bob can decrypt it with his private key: `K_Bpriv(K_Bpub(M)) = M`.
- **Reverse direction (basis for signatures):** encrypting with Alice's private key can be decrypted only with her public key: `K_Apub(K_Apriv(M)) = M`.
- Lecture examples: **RSA** (Rivest–Shamir–Adleman) and **PGP** (Pretty Good Privacy). Keys are hundreds or thousands of bits long; longer keys make brute-force breaking harder.

**Retain:** to send a secret to Bob, encrypt with **Bob's public key** (`K_Bpub`); encrypting with your own private key (`K_Apriv`) is the opposite direction used later for signatures, not secrecy.

### 4. Symmetric vs. asymmetric trade-off and hybrid systems

Neither key system wins on every axis, so production protocols pair them together to get the best of both worlds.

| Dimension | Symmetric (Shared Key) | Asymmetric (Public-Private) |
| --- | --- | --- |
| Keys used | One shared secret (`K_AB`) | Matched pair (`K_pub`, `K_priv`) |
| Speed | Fast | Costly in at least one direction (encryption or decryption) |
| Revocation / groups | Hard — removing one group member forces everyone to change keys | Easier — revoke/rotate only the affected principal's key |
| Examples | DES (56-bit), AES (256-bit) | RSA, PGP (hundreds–thousands of bits) |

- **Why shared keys hurt revocation:** shared keys expose too much shared state across a group; kicking out one principal requires re-keying every remaining member.
- **Hybrid pattern:** real distributed systems use **public-private keys** to authenticate and establish a fresh **shared session key**, then use that **shared key** to encrypt the actual message stream.

**Builds on:** the separation of policy and mechanism from Lecture 1.1; cryptography is the mechanism, and hybrid encryption satisfies confidentiality without breaking common-case performance.

**Retain:** use asymmetric crypto to establish a shared session key, and symmetric crypto for bulk traffic.

*Next:* Lecture 1.3 applies symmetric and asymmetric cryptography to build authentication protocols, digital signatures, digital certificates, and authorization.

## Recap

- Principals are processes acting for users (Alice, Bob, Eve, Mallory, Sara); encryption maps plaintext + key → ciphertext.
- Symmetric systems (DES 56-bit, AES 256-bit) use one shared key `K_AB` for both directions — fast, but hard to revoke in groups.
- Asymmetric systems (RSA, PGP, PKI) use a public/private pair where `K_Bpriv(K_Bpub(M)) = M` (secrecy) and `K_Apub(K_Apriv(M)) = M` (signing), with hundreds–thousands of bits per key.
- Public-key operations are computationally expensive in at least one direction.
- Real systems are **hybrid**: asymmetric crypto negotiates a shared key, and symmetric crypto encrypts bulk messages.

## Sources

- Indranil Gupta & Aishwarya Ganesan, *CS 425 / ECE 428 Distributed Systems (Fall 2025), Lecture 27: Security*, slides 9–16 ([L27.FA25.pdf](https://courses.grainger.illinois.edu/cs425/fa2025/L27.FA25.pdf)).
- Coulouris, Dollimore, Kindberg, & Blair, *Distributed Systems: Concepts and Design* (5th ed.), Ch. 11 Security, §11.3 Cryptographic algorithms ([CDK5 contents](https://www.cdk5.net/contents)).
