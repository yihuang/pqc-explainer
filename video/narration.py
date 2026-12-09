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
            "Each step adds a requirement — one bit, one message, many messages, and finally no state at all — "
            "and changes the shape of the commitment to meet it. Nothing here is arbitrary.",
        ],
    },
    {
        "id": "commit",
        "num": "II",
        "title": "THE COMMITMENT",
        "lines": [
            "A hash function does more than hide. It lets you commit to a value without revealing it.",
            "Publish the hash of a secret today; reveal the secret tomorrow. Anyone can check that it matches — "
            "so you could not have changed it in between.",
            "You are bound to the secret, but it stays hidden. That is what commitment means here: binding without exposure.",
            "A public key does the same thing at a larger scale: it commits to every secret in the set at once.",
            "A signature is the selective reveal: it opens only the few secrets the message asks for, "
            "and the verifier recomputes the commitment from them.",
            "Two demands. Only you could have made it. And it opens to exactly one message.",
            "Everything else in this film is about meeting those two demands with nothing but hashes.",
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
            "But the tree adds a cost that no byte count shows: someone has to remember which leaves are used.",
            "To sign with leaf three, the signer has to remember that leaf three is the next unused one.",
            "A key used to be a value. Now it is a value and a position.",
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
            "The tree can now be enormous, because you never store all of it. You compute each leaf when you need it.",
            "But a single tree still has a limit: computing its root costs one hash per leaf. "
            "Two to the sixty-three signatures would cost as many hashes — before the first one.",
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
            "Every layer signs the root of the one below it. At the bottom there is no layer below — only the message. "
            "But a WOTS key signs sixteen bytes, once.",
            "The message is longer than that. And the scheme is stateless, so the same bottom leaf can be chosen by more than one message.",
            "So the bottom key cannot sign the message digest. If two messages landed on the same leaf, it would sign "
            "two different values — and WOTS breaks.",
            "It signs another public key: F, from a few-time signature scheme. F is fixed by the seed and the address, not by the message.",
            "FORS signs the message. This is Lamport at a larger scale: a pair of secrets per bit becomes a tree of "
            "four thousand ninety-six secrets per chunk.",
            "Hash the message. The first one hundred sixty-eight bits go to FORS; the rest choose the bottom leaf.",
            "One hundred sixty-eight bits: fourteen chunks of twelve. Each chunk gets its own tree; its root commits to all four thousand ninety-six leaves.",
            "Twelve bits: twelve left-or-right choices. That walks you to one leaf; open it, with the twelve siblings on the way up.",
            "Fourteen paths, fourteen roots, F. And F is the sixteen bytes that layer zero signs.",
            "Each signature opens one secret per tree. After q signatures, forging costs q over four thousand ninety-six, to the fourteenth: "
            "two to the minus one sixty-eight for one, two to the minus one twenty-two for ten. That is few-time.",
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
            "Count the bytes. The demo used thirty-two-byte values; the standard uses sixteen. "
            "A WOTS signature is thirty-five values — five hundred sixty bytes.",
            "One, plus fourteen times thirteen, plus seven times forty-four: four hundred ninety-one values. "
            "Times sixteen: seven thousand eight hundred fifty-six bytes.",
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
