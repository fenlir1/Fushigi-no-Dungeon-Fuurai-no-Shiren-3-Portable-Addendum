"""Minimal VCDIFF (RFC 3284) encoder/decoder, xdelta3-compatible output.

Matching is done on 2048-byte ISO sectors (files inside the ISO and the CPK
are sector aligned, so shifted data still lines up on sector boundaries).
Usage: python vcdiff.py encode SOURCE TARGET PATCH
       python vcdiff.py decode SOURCE PATCH OUT
"""
import sys, hashlib, os

SEC = 2048
WIN = 1 << 20          # target bytes per window
MAXSRC = 8 << 20       # max source segment per window

def varint(n):
    out = [n & 0x7f]; n >>= 7
    while n:
        out.append(0x80 | (n & 0x7f)); n >>= 7
    return bytes(reversed(out))

def rdvar(b, i):
    n = 0
    while True:
        c = b[i]; i += 1
        n = (n << 7) | (c & 0x7f)
        if not c & 0x80: return n, i

def h(x): return hashlib.blake2b(x, digest_size=16).digest()

def encode(src_path, tgt_path, out_path):
    src = open(src_path, 'rb').read()
    tgt = open(tgt_path, 'rb').read()
    index = {}
    for off in range(0, len(src) - SEC + 1, SEC):
        index.setdefault(h(src[off:off + SEC]), off)
    # per target sector: source offset or None
    ops = []  # (tpos, length, srcoff or None)
    prev = None
    for t in range(0, len(tgt), SEC):
        blk = tgt[t:t + SEC]
        s = None
        if prev is not None and prev + SEC + len(blk) <= len(src) and src[prev + SEC:prev + SEC + len(blk)] == blk:
            s = prev + SEC
        elif len(blk) == SEC:
            s = index.get(h(blk))
        if s is not None and ops and ops[-1][2] is not None and ops[-1][2] + ops[-1][1] == s and ops[-1][0] + ops[-1][1] == t:
            ops[-1] = (ops[-1][0], ops[-1][1] + len(blk), ops[-1][2])
        elif s is None and ops and ops[-1][2] is None:
            ops[-1] = (ops[-1][0], ops[-1][1] + len(blk), None)
        else:
            ops.append((t, len(blk), s))
        prev = s
    out = bytearray(b'\xd6\xc3\xc4\x00\x00')
    # split ops into windows
    i = 0; n_add = 0
    pending = list(ops)
    while pending:
        win = []; size = 0; lo = hi = None
        while pending and size < WIN:
            t, ln, s = pending[0]
            take = min(ln, WIN - size)
            if s is not None:
                nlo = s if lo is None else min(lo, s)
                nhi = s + take if hi is None else max(hi, s + take)
                if win and nhi - nlo > MAXSRC: break
                lo, hi = nlo, nhi
            win.append((t, take, s))
            if take == ln: pending.pop(0)
            else: pending[0] = (t + take, ln - take, None if s is None else s + take)
            size += take
        data = bytearray(); inst = bytearray(); addr = bytearray()
        for t, ln, s in win:
            if s is None:
                inst += b'\x01' + varint(ln); data += tgt[t:t + ln]; n_add += ln
            else:
                inst += b'\x13' + varint(ln); addr += varint(s - lo)  # COPY mode 0 (SELF)
        body = varint(size) + b'\x00' + varint(len(data)) + varint(len(inst)) + varint(len(addr)) + data + inst + addr
        if lo is None:
            out += b'\x00' + varint(len(body)) + body
        else:
            out += b'\x01' + varint(hi - lo) + varint(lo) + varint(len(body)) + body
    open(out_path, 'wb').write(out)
    return len(out), n_add

def decode(src_path, patch_path, out_path):
    src = open(src_path, 'rb').read(); p = open(patch_path, 'rb').read()
    assert p[:4] == b'\xd6\xc3\xc4\x00' and p[4] == 0
    i = 5; out = bytearray()
    while i < len(p):
        wi = p[i]; i += 1
        if wi & 1:
            ssz, i = rdvar(p, i); spos, i = rdvar(p, i); seg = src[spos:spos + ssz]
        else:
            seg = b''
        dlen, i = rdvar(p, i); end = i + dlen
        tsz, i = rdvar(p, i); assert p[i] == 0; i += 1
        ld, i = rdvar(p, i); li, i = rdvar(p, i); la, i = rdvar(p, i)
        data = p[i:i + ld]; inst = p[i + ld:i + ld + li]; addr = p[i + ld + li:i + ld + li + la]
        assert i + ld + li + la == end
        i = end; t = bytearray(); di = ii = ai = 0
        while ii < len(inst):
            op = inst[ii]; ii += 1
            ln, ii = rdvar(inst, ii)
            if op == 1:
                t += data[di:di + ln]; di += ln
            elif op == 0x13:
                a, ai = rdvar(addr, ai)
                assert a + ln <= len(seg)
                t += seg[a:a + ln]
            else:
                raise ValueError(op)
        assert len(t) == tsz
        out += t
    open(out_path, 'wb').write(out)

if __name__ == '__main__':
    if sys.argv[1] == 'encode': print(encode(*sys.argv[2:5]))
    else: decode(*sys.argv[2:5])
