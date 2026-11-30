# CS425 Week 13 Quiz

## 1. A file system design maintains per-user lists of files and directories they are allowed to access along with permissions for each. What is this approach called?

**Context.** An Access Control Matrix is a 2D table of permissions with subjects (users or processes) as rows and objects (files or directories) as columns. Because the full matrix is usually large and sparse, systems decompose it either row-wise (per-user lists called Capabilities) or column-wise (per-object lists called Access Control Lists).

**Correct answer.** Capabilities

**Why.** Maintaining a per-user list of accessible files, directories, and permissions stores the Access Control Matrix by row, which is a capability list (Capabilities). Access Control Lists instead store the matrix by column as a per-file list of allowed users and permissions, and an Access Control Matrix is the full 2D table of all subjects against all objects.

---

## 2. A file system design maintains, for each file or directory, the list of all users who are allowed to access it, along with permissions for each. What is this approach called?

**Context.** Access Control Matrix representations separate per-object lists (Access Control Lists), per-user lists (Capabilities), and the full 2D users-by-objects table (Access Control Matrix).

**Correct answer.** Access Control Lists

**Why.** Storing a list of allowed users and their permissions for each file or directory organizes permissions by object (column-wise), which is the definition of Access Control Lists. An Access Control Matrix instead stores the full 2D table of all users against all files and directories together.

---

## 3. Which of the following is true of public-private key (asymmetric) cryptography (select the best option)?

**Context.** Standard asymmetric (RSA-style) cryptography uses a distinct public and private key pair that act as inverses. Encrypting with the public key provides confidentiality (decrypted only by the matching private key), while encrypting with the private key provides authentication and digital signatures (decrypted only by the matching public key).

**Correct answer.** All these options are true.

**Why.** In an asymmetric key pair, the public and private keys are different; anything encrypted with a public key can be decrypted only with the matching private key; and anything encrypted with a private key can be decrypted only with the matching public key. Because all three statements hold, "All these options are true." is the best option.

---

## 4. Alice needs to send a message to Bob. She creates the message and then encrypts it with Alice's private key and sends it to Bob, knowing that Bob is the only one who will be able to decrypt it. What happens?

**Context.** In asymmetric cryptography, confidentiality requires encrypting with the recipient's public key so only the recipient's private key can decrypt it. Encrypting with the sender's private key authenticates the sender, but leaves the message decryptable by anyone who has the sender's public key.

**Correct answer.** This does not work as the message is open to violation of confidentiality since anyone with Alice's public key can decrypt the message.

**Why.** Anything encrypted with Alice's private key is decrypted with Alice's public key, which is public, so anyone holding Alice's public key can read the message and break confidentiality. Saying Bob cannot decrypt the message because he lacks Alice's private key is wrong because Bob decrypts it with Alice's public key, not her private key.

---

## 5. In authentication systems, what is a "ticket"?

**Context.** Ticket-based authentication protocols such as Needham-Schroeder and Kerberos rely on a trusted third-party authentication server (KDC) to establish secure communication between two principals. A ticket is an encrypted token issued by that third party carrying identity information and a shared session key.

**Correct answer.** Contains encrypted information, such as a shared key, for a pair of clients to communicate with each other over an insecure channel

**Why.** In protocols like Needham-Schroeder and Kerberos, the KDC issues a ticket encrypted with the target principal's secret key (e.g., $\{K_{AB}, A\}_{K_B}$) containing identity data and a fresh shared session key so the two clients can authenticate and communicate over an insecure channel. Because a trusted third party issues it, it is not direct authentication between two clients and it is not restricted from being issued by a third-party server.

---

## 6. While creating a digital signature, why should one hash the message first and then encrypt it?

**Context.** Digital signatures pair fast cryptographic hash functions with expensive asymmetric (private-key) encryption so signing stays efficient and compact.

**Correct answer.** Hash is fast and its output is small, thus the encryption needs to work on only a small piece of data.

**Why.** A cryptographic hash quickly compresses an arbitrarily large message into a small fixed-size digest, avoiding the cost of running slow asymmetric encryption over the entire message. Claiming decryption would not work or that a raw message cannot be encrypted without hashing first is wrong because raw messages can be encrypted and decrypted directly.

---

## 7. In a digital certificate given by a credit card company to your phone (e.g., Apple Pay or Google Wallet) containing name, credit card number, CVV number, issuing bank, and certificate type, where the signature is constructed by mixing and encrypting only name, credit card number, and CVV number with the issuing authority's private key and the entire certificate is sent in plain text, what can an attacker do?

**Context.** A digital signature protects the integrity of only the fields included in its signed input. Any field sent in plaintext and omitted from the signature can be altered without invalidating verification.

**Correct answer.** Can modify the certificate type without invalidating the certificate

**Why.** Because the signature is computed only over `name`, `credit card number`, and `CVV number`, and `certificate type` is omitted and sent in plaintext, an attacker can change the certificate type while keeping the signature valid. Modifying the name, CVV number, or signed hash/digest would break signature verification.

---

## 8. Alice would like Charlie to be able to access Alice's file, and any other principal should be able to verify this certificate. Alice creates a digital certificate and includes a digital signature therein. What key should the digital signature use for encryption?

**Context.** Creating a publicly verifiable digital signature on a certificate requires the signer's private key so that anyone with the signer's public key can verify authenticity. Encrypting with a recipient's public key is for confidentiality, not for creating a digital signature.

**Correct answer.** Alice's private key

**Why.** Because Alice is issuing the certificate, encrypting the signature with Alice's private key proves that only Alice could have created it while allowing any other principal to decrypt and verify it using Alice's public key. Encrypting with the accessing party's public key would provide confidentiality rather than a publicly verifiable signature.

---

## 9. When a datacenter outage starts, which of the following factors typically contributes to the outage being prolonged (select the best option)?

**Context.** Real-world cloud and datacenter outages are prolonged by compounding effects: latent bugs triggered under failure states, continuing incoming traffic, and aggressive unthrottled recovery actions such as re-mirroring without backoff.

**Correct answer.** All of these options

**Why.** Existing and undiscovered bugs surface during unusual failure conditions, incoming traffic and retries continue stressing degraded servers, and aggressive automated recovery without backoff can cause cascading load storms, so all three factors prolong an outage.

---

## 10. Which of the following approaches will likely NOT directly reduce the downtime suffered by customers or applications due to a datacenter outage?

**Context.** Outage-mitigation strategies separate technical and operational measures that directly prevent or shorten downtime—such as replication across datacenters or providers and actionable outage runbooks—from customer-communication practices that improve transparency and post-incident learning.

**Correct answer.** Providing frequent updates and post-mortems to customers

**Why.** Frequent status updates inform customers and post-mortems occur after an outage has ended, so neither directly reduces active downtime. Replicating data and services across datacenters or across providers directly enables failover to stay available, and better documentation of steps to take during an outage directly helps operators recover faster.
