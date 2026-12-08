# A Signature From Nothing

Hash-based signatures, from first principles — narration script.

Runtime: 9:59.1 · 1920×1080 · 30 fps · voice: Daniel

## I. The Construction — 0:00.0

**0:00.0**  This is a film about one construction: a digital signature built from nothing but a hash function.

**0:06.3**  We start with Lamport's idea from 1979, one bit at a time, and end with S-L-H-D-S-A, the scheme NIST standardized in 2024.

**0:17.3**  Each step exists because the previous one failed. Nothing here is arbitrary.

## A Signature From Nothing (0:23.7)

*(title card, no narration)*

## II. The Commitment — 0:28.3

**0:28.3**  A hash function does more than hide. It lets you commit.

**0:32.2**  Announce the hash of a secret today. Reveal the secret tomorrow. Anyone can check that you did not change your mind.

**0:39.8**  You are locked in, but you were never exposed.

**0:43.0**  A signature is a commitment with two extra demands: only you could have made it, and it opens to exactly one message.

**0:50.6**  Everything else in this film is a way of meeting those two demands using nothing but hashes.

## III. One Bit — 0:57.2

**0:57.2**  So start as small as possible. Can you sign a single bit?

**1:01.5**  Pick two secrets. Hash each one. Publish both hashes.

**1:06.3**  The two hashes are the public key. The two secrets are the private key.

**1:11.1**  To sign a one, reveal the second secret. To sign a zero, reveal the first.

**1:17.0**  The verifier hashes what you sent, and compares it with the public key.

**1:21.9**  To forge the other bit, someone would need a secret that hashes to the other public value. That is a preimage — the one thing a hash will not give you.

**1:31.0**  One bit, signed. The message carried no secrets. It chose which lock you opened.

## IV. Lamport — 1:38.2

**1:38.2**  Now do it for every bit. Two secrets per bit. Five hundred twelve secrets. Sixteen kilobytes of public key.

**1:46.3**  To sign, reveal one secret per column. Two hundred fifty-six values. Eight kilobytes.

**1:53.1**  The verifier hashes each one, and checks its column. Two hundred fifty-six hashes.

**1:59.3**  This is Lamport's one-time signature. Still the cleanest idea in the field.

**2:04.5**  But the name is a warning. Sign one zero one one. Four secrets are out.

**2:09.9**  Now sign zero one zero zero. Four more. Every secret is out.

**2:15.3**  Nothing was inverted. No hash was broken. You simply handed over the other half.

**2:21.0**  With all eight secrets, anyone can sign anything. The signature did not fail. It was used twice.

**2:28.3**  So one-time is not a suggestion. It is the hypothesis. Everything that follows is a way of honoring it.

## V. Chains — 2:36.4

**2:36.4**  The first problem is size. Sixteen kilobytes to sign once is not something you can put on a blockchain.

**2:43.4**  So replace two secrets per bit with one chain per digit.

**2:47.3**  Hash a value to step forward. Hash it again, and step again.

**2:51.9**  The start of the chain is the secret. The end is the public key. Everything between is a signature waiting to be chosen.

**2:59.5**  To sign the digit nine, reveal the value at nine. The verifier walks the remaining six steps, and checks the end.

**3:07.4**  One value signs a four-bit digit. Sixty-four chains, instead of five hundred twelve secrets.

**3:14.5**  A four-bit digit is exactly a hexadecimal digit, and fifteen steps is exactly its range.

**3:21.2**  But the signature now leaks something new: the ability to move forward.

**3:25.9**  Anyone who sees the value at nine can compute ten, eleven, twelve. A signature at nine is also a signature at every larger digit.

**3:35.1**  A forgery would need a larger digit in every position. So we add a checksum.

**3:40.3**  Each digit is paired with a correction, so that the message digits plus the checksum digits always sum to nine hundred sixty.

**3:48.0**  With sixty-four digits, that total is nine hundred sixty. The checksum is the number that makes up the difference.

**3:55.3**  Say a forger wants to change a nine into a ten. The checksum has to drop by one. In hexadecimal, zero one three zero becomes zero one two F.

**4:05.5**  The last digit goes up, from zero to F. That is easy: it only needs more hashing. But the middle digit goes down, from three to two. That means walking a chain backwards.

**4:16.8**  So forgery implies a preimage. Not probably — necessarily. This is WOTS: Winternitz one-time signatures.

## VI. Trees — 4:26.0

**4:26.0**  Still one-time. To sign twice, you need two keys. To sign a billion times, you would need a billion keys. And a signature scheme cannot ask you to publish them all.

**4:37.2**  Merkle's answer: put the public keys at the leaves of a tree, and hash upward.

**4:42.6**  Each parent is the hash of its two children. At the top, one value: the root. Thirty-two bytes.

**4:49.6**  The root is the public key. It commits to every leaf at once, and it never changes size.

**4:55.9**  The verifier never needs the other leaves. Only the ones on the path.

**5:00.6**  To sign with leaf three, send its one-time signature, and the three sibling hashes on the path up.

**5:07.1**  The verifier rebuilds the leaf, hashes upward three times, and compares the result with the root.

**5:13.7**  The signature grew by ninety-six bytes, not by a new key.

**5:18.1**  One more level doubles the number of signatures, and adds only thirty-two bytes.

**5:23.3**  Height ten gives one thousand twenty-four signatures, and a two and a half kilobyte signature.

## VII. State — 5:30.3

**5:30.3**  But the tree has a cost that has nothing to do with size.

**5:34.0**  To sign with leaf three, the signer has to remember that leaf three is the next unused one.

**5:39.8**  The key is no longer just data. It is data, plus a position.

**5:44.6**  The key is deterministic. The index is not.

**5:48.1**  Now restore from a backup. Clone a container. Run two signers behind a load balancer.

**5:54.0**  Both think the next leaf is three. Both sign. Both use leaf three.

**5:59.3**  And you already know what happens when a one-time key signs twice.

**6:03.9**  This is why X-M-S-S is excellent for firmware, and terrible for a public account. Nothing cryptographic failed. The bookkeeping failed.

## VIII. Hypertree — 6:14.3

**6:14.3**  To escape, remove the memory. The signer must derive any key on demand. The verifier must learn which key was used, without being told.

**6:23.4**  Derive every secret from one seed and an address. A few bytes in. A secret out.

**6:29.3**  The seed never leaves the signer. The address is public: a tree index, and a leaf index.

**6:35.5**  Take the address from the message itself. The verifier can recompute it. Nothing needs to be remembered.

**6:42.3**  The tree can now be enormous, because you never build all of it. Only the path you use.

**6:48.0**  But a single tree still has a limit. Two to the sixty-three leaves would give two to the sixty-three signatures, and computing its root would cost two to the sixty-three hashes.

**6:58.5**  No machine will ever compute that root. So the tree has to be small.

**7:03.1**  Nine levels. Five hundred twelve leaves. The top tree takes milliseconds to build.

**7:09.1**  Its root is sixteen bytes, and sixteen bytes is exactly what one one-time key can sign.

**7:15.5**  So put a second small tree above the first, and let one of its leaves sign the lower root.

**7:21.2**  Repeat that seven times. Each layer certifies the one below it. The top root is the public key.

## IX. The Signature — 7:29.1

**7:29.1**  At the bottom, the message also has to be compressed to sixteen bytes. That is FORS.

**7:35.0**  Split the message digest into fourteen chunks of twelve bits. Each chunk picks one leaf in its own small tree.

**7:42.3**  Open one path per tree. The fourteen roots hash into sixteen bytes. Call it F.

**7:48.4**  Now layer zero signs F. Its signature, plus a nine-node path, produces R zero.

**7:54.8**  Layer one signs R zero. Its signature, plus a path, produces R one. And so on, seven times, up to the public key.

**8:04.7**  To verify, run it upward: recompute F from the FORS paths, then each root from the layer below, and compare the last one with the public key.

**8:14.3**  Count the bytes: sixteen of randomness, fourteen FORS paths of thirteen nodes, and seven layers of a WOTS signature plus a nine-node path.

**8:24.0**  Sixteen times one, plus fourteen times thirteen, plus seven times forty-four. Seven thousand eight hundred fifty-six bytes.

**8:33.3**  This is S-L-H-D-S-A, the small variant. And there is no counter anywhere.

**8:39.0**  Sign the same message twice, from two machines, and nothing leaks.

## X. The Bill — 8:45.3

**8:45.3**  The price is size and time. Seven thousand eight hundred fifty-six bytes, against sixty-four.

**8:52.0**  Signing costs hundreds of thousands of hashes. Verification costs thousands. Both are predictable.

**8:59.1**  In exchange, the assumption shrinks to almost nothing: that this hash resists preimages and collisions.

**9:06.1**  Grover's algorithm halves it, so a two hundred fifty-six bit digest still gives a hundred twenty-eight bits of quantum security.

**9:14.4**  Compare that with lattices: faster, smaller, and resting on a younger assumption.

**9:20.3**  Hash-based signatures are not the fastest, or the smallest. They are the ones you can still believe when everything else is in question.

## XI. Close — 9:29.3

**9:29.3**  Look at what we built. A secret, hashed. Many secrets, chained. Many chains, treed. Many trees, stacked.

**9:39.0**  A signature is not a proof of who you are. It is a set of openings that walk from a message to a public root.

**9:45.7**  No new mathematics. Only the oldest one-way function we have, used with enough care.

**9:51.8**  That is hash-based cryptography. Thank you for watching.
