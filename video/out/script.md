# A Signature From Nothing

Hash-based signatures, from first principles — narration script.

Runtime: 12:21.0 · 1920×1080 · 30 fps · voice: stella

## I. The Construction — 0:00.0

**0:00.0**  This is a film about one construction: a digital signature built from nothing but a hash function.

**0:06.5**  We start with Lamport's idea from 1979, one bit at a time, and end with S-L-H-D-S-A, the scheme NIST standardized in 2024.

**0:16.5**  Each step exists because the previous one failed. Nothing here is arbitrary.

## A Signature From Nothing (0:22.6)

*(title card, no narration)*

## II. The Commitment — 0:27.2

**0:27.2**  A hash function does more than hide. It lets you commit.

**0:31.2**  Announce the hash of a secret today. Reveal the secret tomorrow. Anyone can check that you did not change your mind.

**0:38.8**  You are locked in, but you were never exposed.

**0:43.4**  A signature is a commitment with a selective reveal. Commit to everything; then open only what the message asks for.

**0:51.2**  Two demands. Only you could have made it. And it opens to exactly one message.

**0:56.4**  Everything else in this film is a way of meeting those demands using nothing but hashes.

## III. One Bit — 1:03.3

**1:03.3**  So start as small as possible. Can you sign a single bit?

**1:07.5**  Pick two secrets. Hash each one. Publish both hashes.

**1:12.7**  The two hashes are the public key. The two secrets are the private key.

**1:18.2**  To sign a one, reveal the second secret. To sign a zero, reveal the first.

**1:23.7**  The verifier hashes what you sent, and compares it with the public key.

**1:28.4**  To forge the other bit, someone would need a secret that hashes to the other public value. That is a preimage — the one thing a hash will not give you.

**1:37.6**  One bit, signed. The message carried no secrets. It chose which lock you opened.

## IV. Lamport — 1:46.0

**1:46.0**  Now do it for every bit. Two secrets per bit. Five hundred twelve secrets. Sixteen kilobytes of public key.

**1:53.9**  To sign, reveal one secret per column. Two hundred fifty-six values. Eight kilobytes.

**2:01.8**  The verifier hashes each one, and checks its column. Two hundred fifty-six hashes.

**2:08.1**  This is Lamport's one-time signature. Still the cleanest idea in the field.

**2:13.2**  But the name is a warning. Sign one zero one one. Four secrets are out.

**2:18.6**  Now sign zero one zero zero. Four more. Every secret is out.

**2:24.6**  Nothing was inverted. No hash was broken. You simply handed over the other half.

**2:30.2**  With all eight secrets, anyone can sign anything. The signature did not fail. It was used twice.

**2:36.7**  So one-time is not a suggestion. It is the hypothesis. Everything that follows is a way of honoring it.

## V. Chains — 2:45.5

**2:45.5**  The first problem is size. Sixteen kilobytes to sign once is not something you can put on a blockchain.

**2:52.2**  So replace two secrets per bit with one chain per digit.

**2:57.5**  Hash a value to step forward. Hash it again, and step again.

**3:01.8**  The start of the chain is the secret. The end is the public key. Everything between is a signature waiting to be chosen.

**3:10.1**  To sign the digit nine, reveal the value at nine. The verifier walks the remaining six steps, and checks the end.

**3:18.1**  One value signs a four-bit digit. With thirty-two-byte values, that is sixty-four chains, instead of five hundred twelve secrets.

**3:27.4**  A four-bit digit is exactly a hexadecimal digit, and fifteen steps is exactly its range.

**3:33.8**  But the signature now leaks something new: the ability to move forward.

**3:38.7**  Anyone who sees the value at nine can compute ten, eleven, twelve. A signature at nine is also a signature at every larger digit.

**3:48.9**  A forgery would need a larger digit in every position. So we add a checksum.

**3:53.6**  Each digit is paired with a correction, so that the message digits plus the checksum digits always sum to nine hundred sixty.

**4:01.6**  With sixty-four digits, that total is nine hundred sixty. The checksum is the number that makes up the difference.

**4:08.7**  Say a forger wants to change a nine into a ten. The checksum has to drop by one. In hexadecimal, zero one three zero becomes zero one two F.

**4:20.3**  The last digit goes up, from zero to F. That is easy: it only needs more hashing. But the middle digit goes down, from three to two. That means walking a chain backwards.

**4:32.3**  The chain is ordered. That is why it needs a checksum. Lamport's two secrets are not ordered: revealing one tells you nothing about the other, so it needs no checksum.

**4:44.3**  So forgery implies a preimage. Not probably — necessarily. This is WOTS: Winternitz one-time signatures.

## VI. Trees — 4:55.1

**4:55.1**  Still one-time. To sign twice, you need two keys. To sign a billion times, you would need a billion keys. And a signature scheme cannot ask you to publish them all.

**5:06.4**  Merkle's answer: put the public keys at the leaves of a tree, and hash upward.

**5:11.9**  Each parent is the hash of its two children. At the top, one value: the root. Thirty-two bytes.

**5:19.3**  The root is the public key. It commits to every leaf at once, and it never changes size.

**5:24.8**  The verifier never needs the other leaves. Only the ones on the path.

**5:29.0**  To sign with leaf three, send its one-time signature, and the three sibling hashes on the path up.

**5:35.0**  The verifier rebuilds the leaf, hashes upward three times, and compares the result with the root.

**5:42.2**  The signature grew by ninety-six bytes, not by a new key.

**5:46.3**  One more level doubles the number of signatures, and adds only thirty-two bytes.

**5:51.6**  Height ten gives one thousand twenty-four signatures, and a two and a half kilobyte signature.

## VII. State — 5:58.1

**5:58.1**  But the tree has a cost that has nothing to do with size.

**6:01.9**  To sign with leaf three, the signer has to remember that leaf three is the next unused one.

**6:08.5**  The key is no longer just data. It is data, plus a position.

**6:14.2**  The key is deterministic. The index is not.

**6:18.1**  Now restore from a backup. Clone a container. Run two signers behind a load balancer.

**6:24.5**  Both think the next leaf is three. Both sign. Both use leaf three.

**6:29.9**  And you already know what happens when a one-time key signs twice.

**6:34.7**  This is why X-M-S-S is excellent for firmware, and terrible for a public account. Nothing cryptographic failed. The bookkeeping failed.

## VIII. Hypertree — 6:43.7

**6:43.7**  To escape, remove the memory. The signer must derive any key on demand. The verifier must learn which key was used, without being told.

**6:53.6**  Derive every secret from one seed and an address. A few bytes in. A secret out.

**6:59.6**  The seed never leaves the signer. The address is public: a tree index, and a leaf index.

**7:06.4**  Take the address from the message itself. The verifier can recompute it. Nothing needs to be remembered.

**7:13.0**  The tree can now be enormous, because you never build all of it. Only the path you use.

**7:19.4**  But a single tree still has a limit. Two to the sixty-three leaves would give two to the sixty-three signatures, and computing its root would cost two to the sixty-three hashes.

**7:29.0**  No machine will ever compute that root. So the tree has to be small.

**7:34.3**  Nine levels. Five hundred twelve leaves. The top tree takes milliseconds to build.

**7:40.3**  Its root is sixteen bytes, and sixteen bytes is exactly what one one-time key can sign.

**7:46.8**  So put a second small tree above the first, and let one of its leaves sign the lower root.

**7:52.5**  Repeat that seven times. Each layer certifies the one below it. The top root is the public key.

## IX. Fors — 8:00.4

**8:00.4**  The variant we build is the small one: sixteen-byte values, one hundred twenty-eight bits. So its one-time keys sign sixteen bytes: thirty-two message chains, plus three checksum chains.

**8:12.6**  SPHINCS+ is stateless. The bottom of the tree is chosen by the message, so two different messages can land on the same bottom leaf.

**8:21.1**  So the value the bottom key signs must not change with the message. If it signed the message digest, two messages on the same leaf would make it sign two different values — and WOTS breaks. The checksum cannot help across two different signatures.

**8:36.5**  The fixed value is the FORS public key F. It depends only on the seed and the address, not on the message. The bottom WOTS key signs F; signing the same F twice leaks nothing.

**8:50.6**  FORS signs the message itself, and it is few-time: each signature opens one secret per tree, so a few signatures are safe.

**8:59.9**  Lamport had one pair of secrets per bit. FORS gives each chunk its own tree of four thousand ninety-six leaves.

**9:07.7**  Hash the message: two hundred fifty-six bits.

**9:11.2**  Take the first one hundred sixty-eight bits, and cut them into fourteen chunks of twelve.

**9:16.9**  Twelve bits is twelve left-or-right choices. That walks you to one leaf. Open that leaf, and the twelve sibling hashes on the way up.

**9:25.9**  Fourteen chunks, fourteen paths. The fourteen roots hash into sixteen bytes: F. And F is what layer zero signs.

**9:35.4**  After q signatures, an attacker knows q secrets per tree. The chance of forging is q over four thousand ninety-six, to the fourteenth. One signature: two to the minus one sixty-eight. Ten signatures: about two to the minus one twenty-two. That is what few-time means.

## X. The Signature — 9:55.4

**9:55.4**  Now layer zero signs F. Its signature, plus a nine-node path, produces R zero.

**10:02.5**  Layer one signs R zero. Its signature, plus a path, produces R one. And so on, seven times, up to the public key.

**10:13.1**  So the signature has two kinds of parts: the FORS paths that sign the message, and seven WOTS signatures that sign the roots.

**10:21.9**  To verify, run it upward: recompute F from the FORS paths, then each root from the layer below, and compare the last one with the public key.

**10:32.9**  Count the bytes: sixteen of randomness, fourteen FORS paths of thirteen nodes, and seven layers of a WOTS signature plus a nine-node path.

**10:44.2**  Sixteen times one, plus fourteen times thirteen, plus seven times forty-four. Seven thousand eight hundred fifty-six bytes.

**10:53.3**  This is S-L-H-D-S-A, the small variant. And there is no counter anywhere.

**10:58.7**  Sign the same message twice, from two machines, and nothing leaks.

## XI. The Bill — 11:04.7

**11:04.7**  The price is size and time. Seven thousand eight hundred fifty-six bytes, against sixty-four.

**11:11.1**  Signing costs hundreds of thousands of hashes. Verification costs thousands. Both are predictable.

**11:18.3**  In exchange, the assumption shrinks to almost nothing: that this hash resists preimages and collisions.

**11:25.7**  Grover's algorithm halves it, so a two hundred fifty-six bit digest still gives a hundred twenty-eight bits of quantum security.

**11:34.0**  Compare that with lattices: faster, smaller, and resting on a younger assumption.

**11:39.8**  Hash-based signatures are not the fastest, or the smallest. They are the ones you can still believe when everything else is in question.

## XII. Close — 11:49.7

**11:49.7**  Look at what we built. A secret, hashed. Many secrets, chained. Many chains, treed. Many trees, stacked.

**11:58.9**  A signature is not a proof of who you are. It is a set of openings that walk from a message to a public root.

**12:06.3**  No new mathematics. Only the oldest one-way function we have, used with enough care.

**12:13.4**  That is hash-based cryptography. Thank you for watching.
