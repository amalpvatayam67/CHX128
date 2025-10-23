from algo.chx128 import chx128

msg = b"amal13"
digest = chx128(msg)          # 16-byte digest
print(digest.hex())