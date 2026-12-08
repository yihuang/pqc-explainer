# A Signature From Nothing

Hash-based signatures, from first principles — narration script.

Runtime: 11:40.3 · 1920×1080 · 30 fps · voice: stella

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

**0:43.4**  A signature is a commitment with two extra demands: only you could have made it, and it opens to exactly one message.

**0:51.7**  Everything else in this film is a way of meeting those two demands using nothing but hashes.

## III. One Bit — 0:58.5

**0:58.5**  So start as small as possible. Can you sign a single bit?

**1:02.7**  Pick two secrets. Hash each one. Publish both hashes.

**1:07.9**  The two hashes are the public key. The two secrets are the private key.

**1:13.4**  To sign a one, reveal the second secret. To sign a zero, reveal the first.

**1:18.9**  The verifier hashes what you sent, and compares it with the public key.

**1:23.7**  To forge the other bit, someone would need a secret that hashes to the other public value. That is a preimage — the one thing a hash will not give you.

**1:32.8**  One bit, signed. The message carried no secrets. It chose which lock you opened.

## IV. Lamport — 1:41.3

**1:41.3**  Now do it for every bit. Two secrets per bit. Five hundred twelve secrets. Sixteen kilobytes of public key.

**1:49.2**  To sign, reveal one secret per column. Two hundred fifty-six values. Eight kilobytes.

**1:57.1**  The verifier hashes each one, and checks its column. Two hundred fifty-six hashes.

**2:03.3**  This is Lamport's one-time signature. Still the cleanest idea in the field.

**2:08.4**  But the name is a warning. Sign one zero one one. Four secrets are out.

**2:13.8**  Now sign zero one zero zero. Four more. Every secret is out.

**2:19.8**  Nothing was inverted. No hash was broken. You simply handed over the other half.

**2:25.4**  With all eight secrets, anyone can sign anything. The signature did not fail. It was used twice.

**2:31.9**  So one-time is not a suggestion. It is the hypothesis. Everything that follows is a way of honoring it.

## V. Chains — 2:40.7

**2:40.7**  The first problem is size. Sixteen kilobytes to sign once is not something you can put on a blockchain.

**2:47.5**  So replace two secrets per bit with one chain per digit.

**2:52.7**  Hash a value to step forward. Hash it again, and step again.

**2:57.0**  The start of the chain is the secret. The end is the public key. Everything between is a signature waiting to be chosen.

**3:05.4**  To sign the digit nine, reveal the value at nine. The verifier walks the remaining six steps, and checks the end.

**3:13.3**  One value signs a four-bit digit. With thirty-two-byte values, that is sixty-four chains, instead of five hundred twelve secrets.

**3:22.6**  A four-bit digit is exactly a hexadecimal digit, and fifteen steps is exactly its range.

**3:29.1**  But the signature now leaks something new: the ability to move forward.

**3:33.9**  Anyone who sees the value at nine can compute ten, eleven, twelve. A signature at nine is also a signature at every larger digit.

**3:44.1**  A forgery would need a larger digit in every position. So we add a checksum.

**3:48.8**  Each digit is paired with a correction, so that the message digits plus the checksum digits always sum to nine hundred sixty.

**3:56.8**  With sixty-four digits, that total is nine hundred sixty. The checksum is the number that makes up the difference.

**4:03.9**  Say a forger wants to change a nine into a ten. The checksum has to drop by one. In hexadecimal, zero one three zero becomes zero one two F.

**4:15.5**  The last digit goes up, from zero to F. That is easy: it only needs more hashing. But the middle digit goes down, from three to two. That means walking a chain backwards.

**4:27.5**  So forgery implies a preimage. Not probably — necessarily. This is WOTS: Winternitz one-time signatures.

## VI. Trees — 4:38.4

**4:38.4**  Still one-time. To sign twice, you need two keys. To sign a billion times, you would need a billion keys. And a signature scheme cannot ask you to publish them all.

**4:49.6**  Merkle's answer: put the public keys at the leaves of a tree, and hash upward.

**4:55.1**  Each parent is the hash of its two children. At the top, one value: the root. Thirty-two bytes.

**5:02.5**  The root is the public key. It commits to every leaf at once, and it never changes size.

**5:08.0**  The verifier never needs the other leaves. Only the ones on the path.

**5:12.3**  To sign with leaf three, send its one-time signature, and the three sibling hashes on the path up.

**5:18.3**  The verifier rebuilds the leaf, hashes upward three times, and compares the result with the root.

**5:25.4**  The signature grew by ninety-six bytes, not by a new key.

**5:29.5**  One more level doubles the number of signatures, and adds only thirty-two bytes.

**5:34.8**  Height ten gives one thousand twenty-four signatures, and a two and a half kilobyte signature.

## VII. State — 5:41.3

**5:41.3**  But the tree has a cost that has nothing to do with size.

**5:45.1**  To sign with leaf three, the signer has to remember that leaf three is the next unused one.

**5:51.8**  The key is no longer just data. It is data, plus a position.

**5:57.4**  The key is deterministic. The index is not.

**6:01.3**  Now restore from a backup. Clone a container. Run two signers behind a load balancer.

**6:07.8**  Both think the next leaf is three. Both sign. Both use leaf three.

**6:13.1**  And you already know what happens when a one-time key signs twice.

**6:18.0**  This is why X-M-S-S is excellent for firmware, and terrible for a public account. Nothing cryptographic failed. The bookkeeping failed.

## VIII. Hypertree — 6:26.9

**6:26.9**  To escape, remove the memory. The signer must derive any key on demand. The verifier must learn which key was used, without being told.

**6:36.8**  Derive every secret from one seed and an address. A few bytes in. A secret out.

**6:42.9**  The seed never leaves the signer. The address is public: a tree index, and a leaf index.

**6:49.7**  Take the address from the message itself. The verifier can recompute it. Nothing needs to be remembered.

**6:56.2**  The tree can now be enormous, because you never build all of it. Only the path you use.

**7:02.6**  But a single tree still has a limit. Two to the sixty-three leaves would give two to the sixty-three signatures, and computing its root would cost two to the sixty-three hashes.

**7:12.2**  No machine will ever compute that root. So the tree has to be small.

**7:17.6**  Nine levels. Five hundred twelve leaves. The top tree takes milliseconds to build.

**7:23.5**  Its root is sixteen bytes, and sixteen bytes is exactly what one one-time key can sign.

**7:30.0**  So put a second small tree above the first, and let one of its leaves sign the lower root.

**7:35.8**  Repeat that seven times. Each layer certifies the one below it. The top root is the public key.

## IX. Fors — 7:43.7

**7:43.7**  The variant we build is the small one: sixteen-byte values, one hundred twenty-eight bits. So its one-time keys sign sixteen bytes: thirty-two message chains, plus three checksum chains.

**7:55.9**  The obvious thing is to hash the message down to sixteen bytes, and sign that. It does not work.

**8:03.2**  WOTS can only move forward along a chain. A signature shows one point per chain. So an attacker can grind messages until every digit is at least as large as the one you revealed.

**8:13.6**  About four billion tries, and he has a forgery. The value we sign must not be something he can grind and then use directly.

**8:22.5**  FORS fixes this. Each chunk of the digest gets its own tree of four thousand ninety-six leaves. The root commits to all of them; opening one leaf proves which one the chunk chose.

**8:35.3**  So hash the message: two hundred fifty-six bits.

**8:39.2**  Take the first one hundred sixty-eight bits, and cut them into fourteen chunks of twelve.

**8:44.9**  Twelve bits is an index from zero to four thousand ninety-five. Read the twelve bits as twelve left-or-right choices: that walks you to one leaf.

**8:55.2**  Open that leaf, and the twelve sibling hashes on the way up. Thirteen values prove one chunk.

**9:02.5**  Fourteen chunks, fourteen paths. The fourteen roots hash into sixteen bytes: F. And F is what layer zero signs.

**9:12.1**  A forged F, ground out from the digest, is useless without the fourteen paths. That is why FORS is here. It is few-time, not one-time: another signature opens more leaves.

## X. The Signature — 9:23.5

**9:23.5**  Now layer zero signs F. Its signature, plus a nine-node path, produces R zero.

**9:30.7**  Layer one signs R zero. Its signature, plus a path, produces R one. And so on, seven times, up to the public key.

**9:41.2**  To verify, run it upward: recompute F from the FORS paths, then each root from the layer below, and compare the last one with the public key.

**9:52.2**  Count the bytes: sixteen of randomness, fourteen FORS paths of thirteen nodes, and seven layers of a WOTS signature plus a nine-node path.

**10:03.6**  Sixteen times one, plus fourteen times thirteen, plus seven times forty-four. Seven thousand eight hundred fifty-six bytes.

**10:12.6**  This is S-L-H-D-S-A, the small variant. And there is no counter anywhere.

**10:18.1**  Sign the same message twice, from two machines, and nothing leaks.

## XI. The Bill — 10:24.0

**10:24.0**  The price is size and time. Seven thousand eight hundred fifty-six bytes, against sixty-four.

**10:30.5**  Signing costs hundreds of thousands of hashes. Verification costs thousands. Both are predictable.

**10:37.6**  In exchange, the assumption shrinks to almost nothing: that this hash resists preimages and collisions.

**10:45.1**  Grover's algorithm halves it, so a two hundred fifty-six bit digest still gives a hundred twenty-eight bits of quantum security.

**10:53.4**  Compare that with lattices: faster, smaller, and resting on a younger assumption.

**10:59.1**  Hash-based signatures are not the fastest, or the smallest. They are the ones you can still believe when everything else is in question.

## XII. Close — 11:09.0

**11:09.0**  Look at what we built. A secret, hashed. Many secrets, chained. Many chains, treed. Many trees, stacked.

**11:18.2**  A signature is not a proof of who you are. It is a set of openings that walk from a message to a public root.

**11:25.6**  No new mathematics. Only the oldest one-way function we have, used with enough care.

**11:32.8**  That is hash-based cryptography. Thank you for watching.
