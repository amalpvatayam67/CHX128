"""
Micro-benchmarks for CHX-128 vs SHA-256, SHA3-256, BLAKE2s.
Outputs CSV: bench/throughput.csv
"""
import os
import time
import csv
import hashlib
import secrets
from algo.chx128 import chx128


def bench_algo(func, msg_sizes=(16, 64, 256, 1024, 4096), iters=2000):
    rows = []
    for sz in msg_sizes:
        msg = secrets.token_bytes(sz)
        start = time.perf_counter()
        for _ in range(iters):
            func(msg)
        elapsed = time.perf_counter() - start
        per_op = elapsed / iters
        mbps = (sz / per_op) / (1024*1024)
        rows.append((sz, per_op, mbps))
    return rows


def main():
    os.makedirs("bench", exist_ok=True)
    algos = {
        "chx128": lambda m: chx128(m),
        "sha256": lambda m: hashlib.sha256(m).digest(),
        "sha3_256": lambda m: hashlib.sha3_256(m).digest(),
        "blake2s": lambda m: hashlib.blake2s(m).digest(),
    }
    with open("bench/throughput.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["algo", "size_bytes", "sec_per_op", "approx_MB_per_s"])
        for name, fn in algos.items():
            for sz, per_op, mbps in bench_algo(fn):
                w.writerow([name, sz, f"{per_op:.8f}", f"{mbps:.2f}"])
    print("Saved: bench/throughput.csv")


if __name__ == "__main__":
    main()
