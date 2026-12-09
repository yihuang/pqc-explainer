# A Signature From Nothing

Hash-based signatures, from first principles — narration script.

Runtime: 12:34.5 · 1920×1080 · 30 fps · voice: stella

## I. The Construction — 0:00.0

**0:00.0**  This is a film about one construction: a digital signature built from nothing but a hash function.

**0:06.5**  We start with Lamport's idea from 1979, one bit at a time, and end with S-L-H-D-S-A, the scheme NIST standardized in 2024.

**0:16.5**  Each step adds a requirement — one bit, one message, many messages, and finally no state at all — and changes the shape of the commitment to meet it. Nothing here is arbitrary.

## A Signature From Nothing (0:29.0)

*(title card, no narration)*

## II. The Commitment — 0:33.6

**0:33.6**  A hash function does more than hide. It lets you commit to a value without revealing it.

**0:38.9**  Publish the hash of a secret today; reveal the secret tomorrow. Anyone can check that it matches — so you could not have changed it in between.

**0:47.7**  You are bound to the secret, but it stays hidden. That is what commitment means here: binding without exposure.

**0:55.6**  A public key does the same thing at a larger scale: it commits to every secret in the set at once.

**1:01.7**  A signature is the selective reveal: it opens only the few secrets the message asks for, and the verifier recomputes the commitment from them.

**1:10.5**  Two demands. Only you could have made it. And it opens to exactly one message.

**1:15.7**  Everything else in this film is about meeting those two demands with nothing but hashes.

## III. One Bit — 1:22.5

**1:22.5**  So start as small as possible. Can you sign a single bit?

**1:26.7**  Pick two secrets. Hash each one. Publish both hashes.

**1:31.9**  The two hashes are the public key. The two secrets are the private key.

**1:37.4**  To sign a one, reveal the second secret. To sign a zero, reveal the first.

**1:42.9**  The verifier hashes what you sent, and compares it with the public key.

**1:47.7**  To forge the other bit, someone would need a secret that hashes to the other public value. That is a preimage — the one thing a hash will not give you.

**1:56.8**  One bit, signed. The message carried no secrets. It chose which lock you opened.

## IV. Lamport — 2:05.3

**2:05.3**  Now do it for every bit. Two secrets per bit. Five hundred twelve secrets. Sixteen kilobytes of public key.

**2:13.2**  To sign, reveal one secret per column. Two hundred fifty-six values. Eight kilobytes.

**2:21.1**  The verifier hashes each one, and checks its column. Two hundred fifty-six hashes.

**2:27.3**  This is Lamport's one-time signature. Still the cleanest idea in the field.

**2:32.4**  But the name is a warning. Sign one zero one one. Four secrets are out.

**2:37.8**  Now sign zero one zero zero. Four more. Every secret is out.

**2:43.8**  Nothing was inverted. No hash was broken. You simply handed over the other half.

**2:49.4**  With all eight secrets, anyone can sign anything. The signature did not fail. It was used twice.

**2:55.9**  So one-time is not a suggestion. It is the hypothesis. Everything that follows is a way of honoring it.

## V. Chains — 3:04.7

**3:04.7**  The first problem is size. Sixteen kilobytes to sign once is not something you can put on a blockchain.

**3:11.5**  So replace two secrets per bit with one chain per digit.

**3:16.7**  Hash a value to step forward. Hash it again, and step again.

**3:21.0**  The start of the chain is the secret. The end is the public key. Everything between is a signature waiting to be chosen.

**3:29.4**  To sign the digit nine, reveal the value at nine. The verifier walks the remaining six steps, and checks the end.

**3:37.3**  One value signs a four-bit digit. With thirty-two-byte values, that is sixty-four chains, instead of five hundred twelve secrets.

**3:46.6**  A four-bit digit is exactly a hexadecimal digit, and fifteen steps is exactly its range.

**3:53.1**  But the signature now leaks something new: the ability to move forward.

**3:57.9**  Anyone who sees the value at nine can compute ten, eleven, twelve. A signature at nine is also a signature at every larger digit.

**4:08.1**  A forgery would need a larger digit in every position. So we add a checksum.

**4:12.8**  Each digit is paired with a correction, so that the message digits plus the checksum digits always sum to nine hundred sixty.

**4:20.8**  With sixty-four digits, that total is nine hundred sixty. The checksum is the number that makes up the difference.

**4:27.9**  Say a forger wants to change a nine into a ten. The checksum has to drop by one. In hexadecimal, zero one three zero becomes zero one two F.

**4:39.5**  The last digit goes up, from zero to F. That is easy: it only needs more hashing. But the middle digit goes down, from three to two. That means walking a chain backwards.

**4:51.5**  The chain is ordered. That is why it needs a checksum. Lamport's two secrets are not ordered: revealing one tells you nothing about the other, so it needs no checksum.

**5:03.5**  So forgery implies a preimage. Not probably — necessarily. This is WOTS: Winternitz one-time signatures.

## VI. Trees — 5:14.4

**5:14.4**  Still one-time. To sign twice, you need two keys. To sign a billion times, you would need a billion keys. And a signature scheme cannot ask you to publish them all.

**5:25.6**  Merkle's answer: put the public keys at the leaves of a tree, and hash upward.

**5:31.1**  Each parent is the hash of its two children. At the top, one value: the root. Thirty-two bytes.

**5:38.5**  The root is the public key. It commits to every leaf at once, and it never changes size.

**5:44.0**  The verifier never needs the other leaves. Only the ones on the path.

**5:48.3**  To sign with leaf three, send its one-time signature, and the three sibling hashes on the path up.

**5:54.2**  The verifier rebuilds the leaf, hashes upward three times, and compares the result with the root.

**6:01.4**  The signature grew by ninety-six bytes, not by a new key.

**6:05.5**  One more level doubles the number of signatures, and adds only thirty-two bytes.

**6:10.8**  Height ten gives one thousand twenty-four signatures, and a two and a half kilobyte signature.

## VII. State — 6:17.3

**6:17.3**  But the tree adds a cost that no byte count shows: someone has to remember which leaves are used.

**6:23.3**  To sign with leaf three, the signer has to remember that leaf three is the next unused one.

**6:30.0**  A key used to be a value. Now it is a value and a position.

**6:35.1**  The key is deterministic. The index is not.

**6:39.0**  Now restore from a backup. Clone a container. Run two signers behind a load balancer.

**6:45.5**  Both think the next leaf is three. Both sign. Both use leaf three.

**6:50.8**  And you already know what happens when a one-time key signs twice.

**6:55.7**  This is why X-M-S-S is excellent for firmware, and terrible for a public account. Nothing cryptographic failed. The bookkeeping failed.

## VIII. Hypertree — 7:04.6

**7:04.6**  To escape, remove the memory. The signer must derive any key on demand. The verifier must learn which key was used, without being told.

**7:14.5**  Derive every secret from one seed and an address. A few bytes in. A secret out.

**7:20.6**  The seed never leaves the signer. The address is public: a tree index, and a leaf index.

**7:27.4**  Take the address from the message itself. The verifier can recompute it. Nothing needs to be remembered.

**7:33.9**  The tree can now be enormous, because you never store all of it. You compute each leaf when you need it.

**7:41.3**  But a single tree still has a limit: computing its root costs one hash per leaf. Two to the sixty-three signatures would cost as many hashes — before the first one.

**7:52.4**  No machine will ever compute that root. So the tree has to be small.

**7:57.7**  Nine levels. Five hundred twelve leaves. The top tree takes milliseconds to build.

**8:03.7**  Its root is sixteen bytes, and sixteen bytes is exactly what one one-time key can sign.

**8:10.2**  So put a second small tree above the first, and let one of its leaves sign the lower root.

**8:16.0**  Repeat that seven times. Each layer certifies the one below it. The top root is the public key.

## IX. Fors — 8:23.9

**8:23.9**  Every layer signs the root of the one below it. At the bottom there is no layer below — only the message. But a WOTS key signs sixteen bytes, once.

**8:36.0**  The message is longer than that. And the scheme is stateless, so the same bottom leaf can be chosen by more than one message.

**8:43.2**  So the bottom key cannot sign the message digest. If two messages landed on the same leaf, it would sign two different values — and WOTS breaks.

**8:54.1**  It signs another public key: F, from a few-time signature scheme. F is fixed by the seed and the address, not by the message.

**9:03.5**  FORS signs the message. This is Lamport at a larger scale: a pair of secrets per bit becomes a tree of four thousand ninety-six secrets per chunk.

**9:14.4**  Hash the message. The first one hundred sixty-eight bits go to FORS; the rest choose the bottom leaf.

**9:21.5**  One hundred sixty-eight bits: fourteen chunks of twelve. Each chunk gets its own tree; its root commits to all four thousand ninety-six leaves.

**9:31.2**  Twelve bits: twelve left-or-right choices. That walks you to one leaf; open it, with the twelve siblings on the way up.

**9:41.8**  Fourteen paths, fourteen roots, F. And F is the sixteen bytes that layer zero signs.

**9:48.8**  Each signature opens one secret per tree. After q signatures, forging costs q over four thousand ninety-six, to the fourteenth: two to the minus one sixty-eight for one, two to the minus one twenty-two for ten. That is few-time.

## X. The Signature — 10:05.1

**10:05.1**  Now layer zero signs F. Its signature, plus a nine-node path, produces R zero.

**10:12.2**  Layer one signs R zero. Its signature, plus a path, produces R one. And so on, seven times, up to the public key.

**10:22.8**  So the signature has two kinds of parts: the FORS paths that sign the message, and seven WOTS signatures that sign the roots.

**10:31.6**  To verify, run it upward: recompute F from the FORS paths, then each root from the layer below, and compare the last one with the public key.

**10:42.6**  Count the bytes. The demo used thirty-two-byte values; the standard uses sixteen. A WOTS signature is thirty-five values — five hundred sixty bytes.

**10:54.0**  One, plus fourteen times thirteen, plus seven times forty-four: four hundred ninety-one values. Times sixteen: seven thousand eight hundred fifty-six bytes.

**11:06.8**  This is S-L-H-D-S-A, the small variant. And there is no counter anywhere.

**11:12.2**  Sign the same message twice, from two machines, and nothing leaks.

## XI. The Bill — 11:18.2

**11:18.2**  The price is size and time. Seven thousand eight hundred fifty-six bytes, against sixty-four.

**11:24.6**  Signing costs hundreds of thousands of hashes. Verification costs thousands. Both are predictable.

**11:31.7**  In exchange, the assumption shrinks to almost nothing: that this hash resists preimages and collisions.

**11:39.2**  Grover's algorithm halves it, so a two hundred fifty-six bit digest still gives a hundred twenty-eight bits of quantum security.

**11:47.5**  Compare that with lattices: faster, smaller, and resting on a younger assumption.

**11:53.3**  Hash-based signatures are not the fastest, or the smallest. They are the ones you can still believe when everything else is in question.

## XII. Close — 12:03.1

**12:03.1**  Look at what we built. A secret, hashed. Many secrets, chained. Many chains, treed. Many trees, stacked.

**12:12.4**  A signature is not a proof of who you are. It is a set of openings that walk from a message to a public root.

**12:19.8**  No new mathematics. Only the oldest one-way function we have, used with enough care.

**12:26.9**  That is hash-based cryptography. Thank you for watching.
