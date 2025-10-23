"""
Avalanche test for CHX-128.
Generates random messages, flips one bit, records how many of 128 output bits change.
Saves CSV to data/avalanche_results.csv
"""
import os, random, csv, statistics
from algo.chx128 import chx128

def bitcount_byte(x: int) -> int:
    return x.bit_count()

def hamming_bits(a: bytes, b: bytes) -> int:
    assert len(a) == len(b)
    return sum(bitcount_byte(x ^ y) for x, y in zip(a, b))

def run_avalanche(trials=2000, min_len=8, max_len=128, rounds=10, seed=1337):
    random.seed(seed)
    results = []
    out_bits = 128
    for _ in range(trials):
        ln = random.randint(min_len, max_len)
        m = bytearray(random.getrandbits(8) for _ in range(ln))
        d1 = chx128(bytes(m), rounds=rounds)
        i = random.randrange(ln); b = random.randrange(8)
        m[i] ^= (1 << b)
        d2 = chx128(bytes(m), rounds=rounds)
        results.append(hamming_bits(d1, d2))
    avg = sum(results) / trials
    pct = (avg / out_bits) * 100.0
    stdev = statistics.pstdev(results)
    return results, avg, pct, stdev

def main():
    os.makedirs("data", exist_ok=True)
    results, avg, pct, stdev = run_avalanche()
    print(f"Avg changed bits: {avg:.2f} / 128  ({pct:.2f}%)  stdev={stdev:.2f}")
    with open("data/avalanche_results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["trial", "bits_changed"])
        for i, v in enumerate(results, 1):
            w.writerow([i, v])
    print("Saved: data/avalanche_results.csv")

if __name__ == "__main__":
    main()
