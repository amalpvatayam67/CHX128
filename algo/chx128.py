"""
CHX-128 — "ChanakyaHash-128"
Lightweight ARX-based sponge hash for IoT research & education (NOT for production).

Design highlights:
- 192-bit state (6 x 32-bit words)
- Rate = 128 bits (16 bytes), Capacity = 64 bits (8 bytes)
- ARX permutation with 10 rounds
- 128-bit digest
"""

WORD_MASK = 0xFFFFFFFF


def rotl32(x: int, r: int) -> int:
    x &= WORD_MASK
    r &= 31
    return ((x << r) | (x >> (32 - r))) & WORD_MASK


# Round constants (π-derived / Blowfish P-array slice)
RC = [
    0x243F6A88, 0x85A308D3, 0x13198A2E, 0x03707344,
    0xA4093822, 0x299F31D0, 0x082EFA98, 0xEC4E6C89,
    0x452821E6, 0x38D01377, 0xBE5466CF, 0x34E90C6C,
    0xC0AC29B7, 0xC97C50DD, 0x3F84D5B5, 0xB5470917,
]

# Initial Vector (IV): xor pairs of constants to avoid directly reusing RC
IV = [
    0x243F6A88 ^ 0x85A308D3,
    0x13198A2E ^ 0x03707344,
    0xA4093822 ^ 0x299F31D0,
    0x082EFA98 ^ 0xEC4E6C89,
    0x452821E6 ^ 0x38D01377,
    0xBE5466CF ^ 0x34E90C6C,
]


def _permute(s: list[int], rounds: int = 10) -> None:
    """In-place 192-bit permutation (6x32)."""
    a, b, c, d, e, f = s
    for r in range(rounds):
        # ARX mixing
        a = (a + b + RC[(r*3 + 0) % len(RC)]) & WORD_MASK
        b = rotl32(b ^ c, 5)
        c = (c + d + RC[(r*3 + 1) % len(RC)]) & WORD_MASK
        d = rotl32(d ^ e, 11)
        e = (e + f + RC[(r*3 + 2) % len(RC)]) & WORD_MASK
        f = rotl32(f ^ a, 17)

        # cross-lane diffusion
        a ^= rotl32(d, 7)
        c ^= rotl32(f, 13)
        e ^= rotl32(b, 19)

        # word permutation (butterfly)
        a, b, c, d, e, f = b, d, f, c, a, e
    s[0], s[1], s[2], s[3], s[4], s[5] = a, b, c, d, e, f


def _pad_rate(msg: bytes, rate: int) -> bytes:
    """Pad to multiple of 'rate' with 0x80 ... 64-bit LE length (MD-style)."""
    ml = len(msg)
    m = msg + b"\x80"
    while (len(m) + 8) % rate != 0:
        m += b"\x00"
    m += (ml * 8).to_bytes(8, "little")
    return m


def chx128(data: bytes, rounds: int = 10) -> bytes:
    """Compute 128-bit digest (16 bytes)."""
    rate = 16  # 128-bit rate
    s = IV.copy()

    padded = _pad_rate(data, rate)
    for i in range(0, len(padded), rate):
        block = padded[i:i+rate]
        w0 = int.from_bytes(block[0:4], "little")
        w1 = int.from_bytes(block[4:8], "little")
        w2 = int.from_bytes(block[8:12], "little")
        w3 = int.from_bytes(block[12:16], "little")
        s[0] ^= w0
        s[1] ^= w1
        s[2] ^= w2
        s[3] ^= w3
        _permute(s, rounds)

    out = (s[0].to_bytes(4, "little") +
           s[1].to_bytes(4, "little") +
           s[2].to_bytes(4, "little") +
           s[3].to_bytes(4, "little"))
    return out


def chx128_hex(data: bytes, rounds: int = 10) -> str:
    return chx128(data, rounds).hex()


if __name__ == "__main__":
    import argparse
    import sys
    parser = argparse.ArgumentParser(
        description="CHX-128 hash (research prototype). Prints hex digest."
    )
    parser.add_argument(
        "message", nargs="?", help="Message to hash (UTF-8). If omitted, reads stdin.")
    parser.add_argument(
        "-f", "--file", help="Read input bytes from file path.")
    parser.add_argument("--hex", action="store_true",
                        help="Interpret MESSAGE as a hex string instead of UTF-8.")
    parser.add_argument("-r", "--rounds", type=int, default=10,
                        help="Number of permutation rounds (default: 10).")
    args = parser.parse_args()

    # Decide input source: file > message > stdin
    if args.file:
        with open(args.file, "rb") as fh:
            data = fh.read()
    elif args.message is not None:
        data = bytes.fromhex(
            args.message) if args.hex else args.message.encode("utf-8")
    else:
        # read raw bytes from stdin (use `echo -n` to avoid newline)
        data = sys.stdin.buffer.read()

    digest = chx128(data, rounds=args.rounds)
    print(digest.hex())
