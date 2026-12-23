"""Offline operand transport. This format is never sent to an FPGA."""
import struct
import zlib

DIMS = (16, 144)
LANES = 16
PLANES = 8
BEAT = 36
MASK = 0xffffffff


def dimension(n):
    if type(n) is not int or n not in DIMS:
        raise ValueError("supported dimensions are 16 and 144")
    return n


def mode_check(mode, shift):
    if type(mode) is not int or mode not in (0, 1, 2):
        raise ValueError("activation must be 0, 1 or 2")
    if type(shift) is not int or not 0 <= shift <= 15:
        raise ValueError("shift must be 0..15")


def matrix_check(a, n, bits=8):
    dimension(n)
    if not isinstance(a, (tuple, list)) or len(a) != n:
        raise ValueError("matrix height mismatch")
    bound = 1 << (bits - 1)
    for row in a:
        if not isinstance(row, (tuple, list)) or len(row) != n:
            raise ValueError("matrix width mismatch")
        if any(type(v) is not int or not -bound <= v < bound for v in row):
            raise ValueError(f"expected signed INT{bits} values")


def encode(n, w, x):
    """Eight bit planes per group. Each beat protects its sequence and payload."""
    matrix_check(w, n)
    matrix_check(x, n)
    out = bytearray()
    for wr, xr in zip(w, x):
        for j in range(0, n, LANES):
            pair = list(wr[j:j+LANES]) + list(xr[j:j+LANES])
            for bit in range(PLANES):
                body = bytes((v >> bit) & 1 for v in pair)
                tag = zlib.crc32(body, len(out) // BEAT)
                out.extend(body + struct.pack("<I", tag))
    return bytes(out)


def decode(n, data):
    dimension(n)
    if not isinstance(data, bytes) or len(data) != n * n * 18:
        raise ValueError("incorrect mock frame size")
    w, x = [], []
    for seq, (body, tag) in enumerate(struct.iter_unpack("<32sI", data)):
        if max(body) > 1 or zlib.crc32(body, seq) != tag:
            raise ValueError("corrupted mock beat")
        plane = seq % 8
        if not plane:
            block = [0] * 32
        for k, bit in enumerate(body):
            block[k] += bit * (-128 if plane == 7 else 2**plane)
        if plane == 7:
            if seq // 8 % (n // 16) == 0:
                w.append([])
                x.append([])
            w[-1].extend(block[:16])
            x[-1].extend(block[16:])
    return w, x


def quantize(value, mode, shift):
    mode_check(mode, shift)
    v = value >> shift
    if mode == 1:
        v = max(0, v)
    if mode == 2 and v < 0:
        v = 0 if v <= -64 else v >> 2
    return min(127, max(-128, v))


def simulate(n, data, mode, shift):
    """Outer product accumulation on deserialized operands, with no host oracle."""
    w, x = decode(n, data)
    y = [[0] * n for _ in range(n)]
    for k, xr in enumerate(x):
        for i, wr in enumerate(w):
            factor, row = wr[k], y[i]
            for j, value in enumerate(xr):
                row[j] += factor * value
    raw = bytearray()
    digest = rows = events = 0
    for row in y:
        raw.extend(struct.pack(f"<{n}i", *row))
        for lo in range(0, n, 16):
            rows += 1
            events += 8
            for k, val in enumerate(row[lo:lo+16]):
                digest ^= (quantize(val, mode, shift) & 255) << (8 * (k % 4))
    # Synthetic counter workload, unrelated to physical throughput.
    return bytes(raw), rows, events * (144**2), digest


class MockBackend:
    """A test double. This class has no register or device access."""
    def __init__(self, dim):
        self.dim = dimension(dim)
        self.counters = dict.fromkeys(("beats", "tx_crc", "rx_crc", "rows", "macs", "digest"), 0)

    def configure_bridge_and_hub(self, loopback, act_mode=2, scale_shift=2):
        mode_check(act_mode, scale_shift)
        self.loopback, self.mode, self.shift = loopback, act_mode, scale_shift

    def read_counters(self):
        return self.counters.copy()

    def dma_transfer(self, tx_bytes, rx_len, timeout_ms):
        if self.loopback:
            if len(tx_bytes) != 2304 or rx_len != 2304:
                raise ValueError("invalid loopback size")
            rx = bytes(v ^ (0xa5 if i % BEAT < 18 else 0x5a) for i, v in enumerate(tx_bytes))
        else:
            rx, rows, macs, digest = simulate(self.dim, tx_bytes, self.mode, self.shift)
            for key, value in (("rows", rows), ("macs", macs)):
                self.counters[key] = (self.counters[key] + value) & MASK
            self.counters["digest"] ^= digest
        self.counters["beats"] = (self.counters["beats"] + len(tx_bytes) // BEAT) & MASK
        self.counters.update(tx_crc=zlib.crc32(tx_bytes), rx_crc=zlib.crc32(rx))
        return dict(dma_ok=True, rx_bytes=rx, transferred=len(rx), sent=len(tx_bytes))

