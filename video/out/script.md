# A Signature From Nothing

Hash-based signatures, from first principles — narration script.

Runtime: 11:13.3 · 1920×1080 · 30 fps · voice: stella

## I. The Construction — 0:00.0

**0:00.0**  This is a film about one construction: a digital signature built from nothing but a hash function.

**0:06.3**  We start with Lamport's idea from 1979, one bit at a time, and end with S-L-H-D-S-A, the scheme NIST standardized in 2024.

**0:17.2**  Each step exists because the previous one failed. Nothing here is arbitrary.

## A Signature From Nothing (0:24.0)

*(title card, no narration)*

## II. The Commitment — 0:28.6

**0:28.6**  A hash function does more than hide. It lets you commit.

**0:32.7**  Announce the hash of a secret today. Reveal the secret tomorrow. Anyone can check that you did not change your mind.

**0:39.3**  You are locked in, but you were never exposed.

**0:42.7**  A signature is a commitment with two extra demands: only you could have made it, and it opens to exactly one message.

**0:51.3**  Everything else in this film is a way of meeting those two demands using nothing but hashes.

## III. One Bit — 0:58.2

**0:58.2**  So start as small as possible. Can you sign a single bit?

**1:02.5**  Pick two secrets. Hash each one. Publish both hashes.

**1:07.1**  The two hashes are the public key. The two secrets are the private key.

**1:11.2**  To sign a one, reveal the second secret. To sign a zero, reveal the first.

**1:16.7**  The verifier hashes what you sent, and compares it with the public key.

**1:21.3**  To forge the other bit, someone would need a secret that hashes to the other public value. That is a preimage — the one thing a hash will not give you.

**1:31.5**  One bit, signed. The message carried no secrets. It chose which lock you opened.

## IV. Lamport — 1:39.5

**1:39.5**  Now do it for every bit. Two secrets per bit. Five hundred twelve secrets. Sixteen kilobytes of public key.

**1:48.4**  To sign, reveal one secret per column. Two hundred fifty-six values. Eight kilobytes.

**1:57.1**  The verifier hashes each one, and checks its column. Two hundred fifty-six hashes.

**2:03.1**  This is Lamport's one-time signature. Still the cleanest idea in the field.

**2:08.1**  But the name is a warning. Sign one zero one one. Four secrets are out.

**2:13.2**  Now sign zero one zero zero. Four more. Every secret is out.

**2:18.5**  Nothing was inverted. No hash was broken. You simply handed over the other half.

**2:24.3**  With all eight secrets, anyone can sign anything. The signature did not fail. It was used twice.

**2:31.6**  So one-time is not a suggestion. It is the hypothesis. Everything that follows is a way of honoring it.

## V. Chains — 2:40.9

**2:40.9**  The first problem is size. Sixteen kilobytes to sign once is not something you can put on a blockchain.

**2:47.2**  So replace two secrets per bit with one chain per digit.

**2:51.2**  Hash a value to step forward. Hash it again, and step again.

**2:57.4**  The start of the chain is the secret. The end is the public key. Everything between is a signature waiting to be chosen.

**3:05.0**  To sign the digit nine, reveal the value at nine. The verifier walks the remaining six steps, and checks the end.

**3:13.8**  One value signs a four-bit digit. With thirty-two-byte values, that is sixty-four chains, instead of five hundred twelve secrets.

**3:22.2**  A four-bit digit is exactly a hexadecimal digit, and fifteen steps is exactly its range.

**3:28.6**  But the signature now leaks something new: the ability to move forward.

**3:33.5**  Anyone who sees the value at nine can compute ten, eleven, twelve. A signature at nine is also a signature at every larger digit.

**3:43.7**  A forgery would need a larger digit in every position. So we add a checksum.

**3:49.4**  Each digit is paired with a correction, so that the message digits plus the checksum digits always sum to nine hundred sixty.

**3:57.1**  With sixty-four digits, that total is nine hundred sixty. The checksum is the number that makes up the difference.

**4:04.2**  Say a forger wants to change a nine into a ten. The checksum has to drop by one. In hexadecimal, zero one three zero becomes zero one two F.

**4:15.9**  The last digit goes up, from zero to F. That is easy: it only needs more hashing. But the middle digit goes down, from three to two. That means walking a chain backwards.

**4:29.8**  So forgery implies a preimage. Not probably — necessarily. This is WOTS: Winternitz one-time signatures.

## VI. Trees — 4:41.3

**4:41.3**  Still one-time. To sign twice, you need two keys. To sign a billion times, you would need a billion keys. And a signature scheme cannot ask you to publish them all.

**4:52.6**  Merkle's answer: put the public keys at the leaves of a tree, and hash upward.

**4:58.0**  Each parent is the hash of its two children. At the top, one value: the root. Thirty-two bytes.

**5:06.0**  The root is the public key. It commits to every leaf at once, and it never changes size.

**5:11.1**  The verifier never needs the other leaves. Only the ones on the path.

**5:15.5**  To sign with leaf three, send its one-time signature, and the three sibling hashes on the path up.

**5:22.5**  The verifier rebuilds the leaf, hashes upward three times, and compares the result with the root.

**5:28.6**  The signature grew by ninety-six bytes, not by a new key.

**5:33.2**  One more level doubles the number of signatures, and adds only thirty-two bytes.

**5:39.1**  Height ten gives one thousand twenty-four signatures, and a two and a half kilobyte signature.

## VII. State — 5:45.9

**5:45.9**  But the tree has a cost that has nothing to do with size.

**5:49.9**  To sign with leaf three, the signer has to remember that leaf three is the next unused one.

**5:56.3**  The key is no longer just data. It is data, plus a position.

**6:01.4**  The key is deterministic. The index is not.

**6:05.3**  Now restore from a backup. Clone a container. Run two signers behind a load balancer.

**6:12.2**  Both think the next leaf is three. Both sign. Both use leaf three.

**6:16.9**  And you already know what happens when a one-time key signs twice.

**6:21.2**  This is why X-M-S-S is excellent for firmware, and terrible for a public account. Nothing cryptographic failed. The bookkeeping failed.

## VIII. Hypertree — 6:30.7

**6:30.7**  To escape, remove the memory. The signer must derive any key on demand. The verifier must learn which key was used, without being told.

**6:41.1**  Derive every secret from one seed and an address. A few bytes in. A secret out.

**6:47.3**  The seed never leaves the signer. The address is public: a tree index, and a leaf index.

**6:54.5**  Take the address from the message itself. The verifier can recompute it. Nothing needs to be remembered.

**7:01.7**  The tree can now be enormous, because you never build all of it. Only the path you use.

**7:08.2**  But a single tree still has a limit. Two to the sixty-three leaves would give two to the sixty-three signatures, and computing its root would cost two to the sixty-three hashes.

**7:18.7**  No machine will ever compute that root. So the tree has to be small.

**7:23.5**  Nine levels. Five hundred twelve leaves. The top tree takes milliseconds to build.

**7:29.5**  Its root is sixteen bytes, and sixteen bytes is exactly what one one-time key can sign.

**7:36.4**  So put a second small tree above the first, and let one of its leaves sign the lower root.

**7:42.7**  Repeat that seven times. Each layer certifies the one below it. The top root is the public key.

## IX. Fors — 7:50.8

**7:50.8**  The variant we build is the small one: sixteen-byte values, one hundred twenty-eight bits. So its one-time keys sign sixteen bytes: thirty-two message chains, plus three checksum chains.

**8:03.3**  But the message can be any length. So it has to be compressed to sixteen bytes first.

**8:09.3**  Hash the message. Two hundred fifty-six bits. Sixty-four hexadecimal digits.

**8:15.3**  Take the first one hundred sixty-eight bits, and cut them into fourteen chunks of twelve.

**8:20.1**  Twelve bits is an index from zero to four thousand ninety-five. Each chunk gets its own tree, with that many leaves.

**8:28.2**  Read the twelve bits as twelve left-or-right choices. That walks you to one leaf. Open that leaf, and the twelve sibling hashes on the way up.

**8:37.4**  Fourteen chunks, fourteen paths. The fourteen roots hash into sixteen bytes. This is F. And F is what layer zero signs.

**8:46.9**  This is FORS. It is few-time, not one-time. Sign again, and you open more leaves. The parameters allow a few signatures, not many.

## X. The Signature — 8:58.3

**8:58.3**  Now layer zero signs F. Its signature, plus a nine-node path, produces R zero.

**9:05.2**  Layer one signs R zero. Its signature, plus a path, produces R one. And so on, seven times, up to the public key.

**9:14.9**  To verify, run it upward: recompute F from the FORS paths, then each root from the layer below, and compare the last one with the public key.

**9:24.9**  Count the bytes: sixteen of randomness, fourteen FORS paths of thirteen nodes, and seven layers of a WOTS signature plus a nine-node path.

**9:34.3**  Sixteen times one, plus fourteen times thirteen, plus seven times forty-four. Seven thousand eight hundred fifty-six bytes.

**9:43.9**  This is S-L-H-D-S-A, the small variant. And there is no counter anywhere.

**9:50.5**  Sign the same message twice, from two machines, and nothing leaks.

## XI. The Bill — 9:56.5

**9:56.5**  The price is size and time. Seven thousand eight hundred fifty-six bytes, against sixty-four.

**10:03.7**  Signing costs hundreds of thousands of hashes. Verification costs thousands. Both are predictable.

**10:11.0**  In exchange, the assumption shrinks to almost nothing: that this hash resists preimages and collisions.

**10:18.2**  Grover's algorithm halves it, so a two hundred fifty-six bit digest still gives a hundred twenty-eight bits of quantum security.

**10:25.9**  Compare that with lattices: faster, smaller, and resting on a younger assumption.

**10:32.9**  Hash-based signatures are not the fastest, or the smallest. They are the ones you can still believe when everything else is in question.

## XII. Close — 10:41.9

**10:41.9**  Look at what we built. A secret, hashed. Many secrets, chained. Many chains, treed. Many trees, stacked.

**10:53.1**  A signature is not a proof of who you are. It is a set of openings that walk from a message to a public root.

**10:59.7**  No new mathematics. Only the oldest one-way function we have, used with enough care.

**11:05.5**  That is hash-based cryptography. Thank you for watching.
