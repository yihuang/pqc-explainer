"""Narration script for the hash-based signatures episode.

Each act is a list of spoken lines.  Visual acts are authored against the
timing produced by tts.py, so line order here is the spine of the film.
"""

TITLE = {
    "id": "title",
    "num": "",
    "title": "A SIGNATURE FROM NOTHING",
    "subtitle": "hash-based cryptography, from first principles",
    "lines": [],
    "hold": 4.6,
}

ACTS = [
    {
        "id": "intro",
        "num": "I",
        "title": "THE CONSTRUCTION",
        "lines": [
            "This is a film about one construction: a digital signature built from nothing but a hash function.",
            "We start with Lamport's idea from 1979, one bit at a time, and end with S-L-H-D-S-A, "
            "the scheme NIST standardized in 2024.",
            "Each step exists because the previous one failed. Nothing here is arbitrary.",
        ],
    },
    {
        "id": "commit",
        "num": "II",
        "title": "THE COMMITMENT",
        "lines": [
            "A hash function does more than hide. It lets you commit.",
            "Announce the hash of a secret today. Reveal the secret tomorrow. "
            "Anyone can check that you did not change your mind.",
            "You are locked in, but you were never exposed.",
            "A signature is a commitment with a selective reveal. Commit to everything; "
            "then open only what the message asks for.",
            "Two demands. Only you could have made it. And it opens to exactly one message.",
            "Everything else in this film is a way of meeting those demands using nothing but hashes.",
        ],
    },
    {
        "id": "onebit",
        "num": "III",
        "title": "ONE BIT",
        "lines": [
            "So start as small as possible. Can you sign a single bit?",
            "Pick two secrets. Hash each one. Publish both hashes.",
            "The two hashes are the public key. The two secrets are the private key.",
            "To sign a one, reveal the second secret. To sign a zero, reveal the first.",
            "The verifier hashes what you sent, and compares it with the public key.",
            "To forge the other bit, someone would need a secret that hashes to the other public value. "
            "That is a preimage — the one thing a hash will not give you.",
            "One bit, signed. The message carried no secrets. It chose which lock you opened.",
        ],
    },
    {
        "id": "lamport",
        "num": "IV",
        "title": "LAMPORT",
        "lines": [
            "Now do it for every bit. Two secrets per bit. Five hundred twelve secrets. "
            "Sixteen kilobytes of public key.",
            "To sign, reveal one secret per column. Two hundred fifty-six values. Eight kilobytes.",
            "The verifier hashes each one, and checks its column. Two hundred fifty-six hashes.",
            "This is Lamport's one-time signature. Still the cleanest idea in the field.",
            "But the name is a warning. Sign one zero one one. Four secrets are out.",
            "Now sign zero one zero zero. Four more. Every secret is out.",
            "Nothing was inverted. No hash was broken. You simply handed over the other half.",
            "With all eight secrets, anyone can sign anything. The signature did not fail. It was used twice.",
            "So one-time is not a suggestion. It is the hypothesis. "
            "Everything that follows is a way of honoring it.",
        ],
    },
    {
        "id": "chains",
        "num": "V",
        "title": "CHAINS",
        "lines": [
            "The first problem is size. Sixteen kilobytes to sign once is not something you can put on a blockchain.",
            "So replace two secrets per bit with one chain per digit.",
            "Hash a value to step forward. Hash it again, and step again.",
            "The start of the chain is the secret. The end is the public key. "
            "Everything between is a signature waiting to be chosen.",
            "To sign the digit nine, reveal the value at nine. "
            "The verifier walks the remaining six steps, and checks the end.",
            "One value signs a four-bit digit. With thirty-two-byte values, that is sixty-four chains, "
            "instead of five hundred twelve secrets.",
            "A four-bit digit is exactly a hexadecimal digit, and fifteen steps is exactly its range.",
            "But the signature now leaks something new: the ability to move forward.",
            "Anyone who sees the value at nine can compute ten, eleven, twelve. "
            "A signature at nine is also a signature at every larger digit.",
            "A forgery would need a larger digit in every position. So we add a checksum.",
            "Each digit is paired with a correction, so that the message digits plus the checksum digits "
            "always sum to nine hundred sixty.",
            "With sixty-four digits, that total is nine hundred sixty. "
            "The checksum is the number that makes up the difference.",
            "Say a forger wants to change a nine into a ten. The checksum has to drop by one. "
            "In hexadecimal, zero one three zero becomes zero one two F.",
            "The last digit goes up, from zero to F. That is easy: it only needs more hashing. "
            "But the middle digit goes down, from three to two. That means walking a chain backwards.",
            "The chain is ordered. That is why it needs a checksum. Lamport's two secrets are not ordered: "
            "revealing one tells you nothing about the other, so it needs no checksum.",
            "So forgery implies a preimage. Not probably — necessarily. "
            "This is WOTS: Winternitz one-time signatures.",
        ],
    },
    {
        "id": "trees",
        "num": "VI",
        "title": "TREES",
        "lines": [
            "Still one-time. To sign twice, you need two keys. To sign a billion times, you would need a billion keys. "
            "And a signature scheme cannot ask you to publish them all.",
            "Merkle's answer: put the public keys at the leaves of a tree, and hash upward.",
            "Each parent is the hash of its two children. At the top, one value: the root. Thirty-two bytes.",
            "The root is the public key. It commits to every leaf at once, and it never changes size.",
            "The verifier never needs the other leaves. Only the ones on the path.",
            "To sign with leaf three, send its one-time signature, and the three sibling hashes on the path up.",
            "The verifier rebuilds the leaf, hashes upward three times, and compares the result with the root.",
            "The signature grew by ninety-six bytes, not by a new key.",
            "One more level doubles the number of signatures, and adds only thirty-two bytes.",
            "Height ten gives one thousand twenty-four signatures, and a two and a half kilobyte signature.",
        ],
    },
    {
        "id": "state",
        "num": "VII",
        "title": "STATE",
        "lines": [
            "But the tree has a cost that has nothing to do with size.",
            "To sign with leaf three, the signer has to remember that leaf three is the next unused one.",
            "The key is no longer just data. It is data, plus a position.",
            "The key is deterministic. The index is not.",
            "Now restore from a backup. Clone a container. Run two signers behind a load balancer.",
            "Both think the next leaf is three. Both sign. Both use leaf three.",
            "And you already know what happens when a one-time key signs twice.",
            "This is why X-M-S-S is excellent for firmware, and terrible for a public account. "
            "Nothing cryptographic failed. The bookkeeping failed.",
        ],
    },
    {
        "id": "hypertree",
        "num": "VIII",
        "title": "HYPERTREE",
        "lines": [
            "To escape, remove the memory. The signer must derive any key on demand. "
            "The verifier must learn which key was used, without being told.",
            "Derive every secret from one seed and an address. A few bytes in. A secret out.",
            "The seed never leaves the signer. The address is public: a tree index, and a leaf index.",
            "Take the address from the message itself. The verifier can recompute it. "
            "Nothing needs to be remembered.",
            "The tree can now be enormous, because you never build all of it. Only the path you use.",
            "But a single tree still has a limit. Two to the sixty-three leaves would give "
            "two to the sixty-three signatures, and computing its root would cost two to the sixty-three hashes.",
            "No machine will ever compute that root. So the tree has to be small.",
            "Nine levels. Five hundred twelve leaves. The top tree takes milliseconds to build.",
            "Its root is sixteen bytes, and sixteen bytes is exactly what one one-time key can sign.",
            "So put a second small tree above the first, and let one of its leaves sign the lower root.",
            "Repeat that seven times. Each layer certifies the one below it. The top root is the public key.",
        ],
    },
    {
        "id": "fors",
        "num": "IX",
        "title": "FORS",
        "lines": [
            "The variant we build is the small one: sixteen-byte values, one hundred twenty-eight bits. "
            "So its one-time keys sign sixteen bytes: thirty-two message chains, plus three checksum chains.",
            "SPHINCS+ is stateless. The bottom of the tree is chosen by the message, so two different messages "
            "can land on the same bottom leaf.",
            "So the value the bottom key signs must not change with the message. If it signed the message digest, "
            "two messages on the same leaf would make it sign two different values — and WOTS breaks. "
            "The checksum cannot help across two different signatures.",
            "The fixed value is the FORS public key F. It depends only on the seed and the address, not on the message. "
            "The bottom WOTS key signs F; signing the same F twice leaks nothing.",
            "FORS signs the message itself, and it is few-time: each signature opens one secret per tree, "
            "so a few signatures are safe.",
            "Lamport had one pair of secrets per bit. FORS gives each chunk its own tree of four thousand ninety-six leaves.",
            "Hash the message: two hundred fifty-six bits.",
            "Take the first one hundred sixty-eight bits, and cut them into fourteen chunks of twelve.",
            "Twelve bits is twelve left-or-right choices. That walks you to one leaf. "
            "Open that leaf, and the twelve sibling hashes on the way up.",
            "Fourteen chunks, fourteen paths. The fourteen roots hash into sixteen bytes: F. "
            "And F is what layer zero signs.",
            "After q signatures, an attacker knows q secrets per tree. The chance of forging is q over four thousand ninety-six, "
            "to the fourteenth. One signature: two to the minus one sixty-eight. Ten signatures: "
            "about two to the minus one twenty-two. That is what few-time means.",
        ],
    },
    {
        "id": "signature",
        "num": "X",
        "title": "THE SIGNATURE",
        "lines": [
            "Now layer zero signs F. Its signature, plus a nine-node path, produces R zero.",
            "Layer one signs R zero. Its signature, plus a path, produces R one. "
            "And so on, seven times, up to the public key.",
            "So the signature has two kinds of parts: the FORS paths that sign the message, "
            "and seven WOTS signatures that sign the roots.",
            "To verify, run it upward: recompute F from the FORS paths, then each root from the layer below, "
            "and compare the last one with the public key.",
            "Count the bytes: sixteen of randomness, fourteen FORS paths of thirteen nodes, "
            "and seven layers of a WOTS signature plus a nine-node path.",
            "Sixteen times one, plus fourteen times thirteen, plus seven times forty-four. "
            "Seven thousand eight hundred fifty-six bytes.",
            "This is S-L-H-D-S-A, the small variant. And there is no counter anywhere.",
            "Sign the same message twice, from two machines, and nothing leaks.",
        ],
    },
    {
        "id": "bill",
        "num": "XI",
        "title": "THE BILL",
        "lines": [
            "The price is size and time. Seven thousand eight hundred fifty-six bytes, against sixty-four.",
            "Signing costs hundreds of thousands of hashes. Verification costs thousands. Both are predictable.",
            "In exchange, the assumption shrinks to almost nothing: "
            "that this hash resists preimages and collisions.",
            "Grover's algorithm halves it, so a two hundred fifty-six bit digest still gives "
            "a hundred twenty-eight bits of quantum security.",
            "Compare that with lattices: faster, smaller, and resting on a younger assumption.",
            "Hash-based signatures are not the fastest, or the smallest. "
            "They are the ones you can still believe when everything else is in question.",
        ],
    },
    {
        "id": "close",
        "num": "XII",
        "title": "CLOSE",
        "lines": [
            "Look at what we built. A secret, hashed. Many secrets, chained. "
            "Many chains, treed. Many trees, stacked.",
            "A signature is not a proof of who you are. "
            "It is a set of openings that walk from a message to a public root.",
            "No new mathematics. Only the oldest one-way function we have, used with enough care.",
            "That is hash-based cryptography. Thank you for watching.",
        ],
    },
]
