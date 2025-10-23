import os
import random
from algo.chx128 import chx128

OUT_BITS = 128


def bit_counts(trials=5000, min_len=8, max_len=128, seed=1234):
    random.seed(seed)
    counts = [0]*OUT_BITS
    for _ in range(trials):
        ln = random.randint(min_len, max_len)
        m = bytearray(random.getrandbits(8) for _ in range(ln))
        d1 = chx128(bytes(m))
        i = random.randrange(ln)
        b = random.randrange(8)
        m[i] ^= (1 << b)
        d2 = chx128(bytes(m))
        # count flips per output bit
        for j, (x, y) in enumerate(zip(d1, d2)):
            v = x ^ y
            for k in range(8):
                if v & (1 << k):
                    counts[j*8 + k] += 1
    return counts, trials


def main():
    os.makedirs("data", exist_ok=True)
    counts, trials = bit_counts()
    fracs = [c/trials for c in counts]
    avg = sum(fracs)/OUT_BITS
    lo, hi = min(fracs), max(fracs)
    print(
        f"Per-bit flip fraction: avg={avg*100:.2f}%  min={lo*100:.2f}%  max={hi*100:.2f}%")
    with open("data/bit_bias.csv", "w") as f:
        f.write("bit_index,flip_fraction\n")
        for i, fr in enumerate(fracs):
            f.write(f"{i},{fr:.6f}\n")
    print("Saved: data/bit_bias.csv")


if __name__ == "__main__":
    main()
