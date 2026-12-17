import os
import sys

# Precomputed geometry for every legal board size.
GEO = {}
for _n in range(4, 9):
    _peers = []
    _units = []
    for r in range(_n):
        _units.append(tuple(r * _n + c for c in range(_n)))
    for c in range(_n):
        _units.append(tuple(r * _n + c for r in range(_n)))
    for r in range(_n):
        for c in range(_n):
            _p = [r * _n + k for k in range(_n) if k != c]
            _p += [k * _n + c for k in range(_n) if k != r]
            _peers.append(tuple(_p))
    _umask = tuple((1 << r) | (1 << (_n + c))
                   for r in range(_n) for c in range(_n))
    GEO[_n] = (tuple(_peers), tuple(_units), _umask)

DIGITS = "12345678"
# Tables over all 8-bit domain masks: cheapest possible min/max/popcount.
MINV = [0] * 256
MAXV = [0] * 256
POP = [0] * 256
for _m in range(1, 256):
    MINV[_m] = (_m & -_m).bit_length()
    MAXV[_m] = _m.bit_length()
    POP[_m] = _m.bit_count()


def solve_one(n, givens, ineq):
    """Return the solved grid as a list of domain masks (all singletons).

    Queue-driven constraint propagation over bitmask domains:
      * a singleton value is removed from its row and column peers,
      * an inequality a < b trims a below b's maximum and b above a's
        minimum, and those bounds cascade through chains of empty cells,
      * hidden singles in every row/column are assigned (and a value with
        no remaining home in a unit fails the branch at once).
    Search branches on the minimum-remaining-values cell.
    """
    peers, units, umask = GEO[n]
    full = (1 << n) - 1
    ncells = n * n
    less_than = [[] for _ in range(ncells)]    # cells this cell must be < 
    greater_than = [[] for _ in range(ncells)]  # cells this cell must be >
    degree = [0] * ncells
    for a, b in ineq:
        less_than[a].append(b)
        greater_than[b].append(a)
        degree[a] += 1
        degree[b] += 1

    # Chain bounds: a cell at the end of a chain of L strict inequalities
    # is at least L+1; symmetrically for the start of a chain.
    lo = [1] * ncells
    hi = [n] * ncells
    for _ in range(n):
        changed = False
        for a, b in ineq:
            if lo[b] <= lo[a]:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] >= hi[b]:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break

    dom0 = []
    for i in range(ncells):
        g = givens[i]
        if g:
            dom0.append(1 << (g - 1))
        else:
            dom0.append(full & ~((1 << (lo[i] - 1)) - 1) & ((1 << hi[i]) - 1))

    def enqueue(queue, i, old, nm):
        # Pack one effectual shrink into an int: cell, a raised minimum
        # (bits 6-9), a lowered maximum (bits 10-13), newly singleton
        # (bit 14).  A shrink with none of these cannot affect any
        # neighbour, so it is never queued at all.
        code = i
        if nm & (nm - 1) == 0 and old & (old - 1):
            code |= 16384
        if less_than[i] and MINV[nm] > MINV[old]:
            code |= MINV[nm] << 6
        if greater_than[i] and MAXV[nm] < MAXV[old]:
            code |= MAXV[nm] << 10
        if code > 63:
            queue.append(code)

    def propagate(dom, queue, dirty):
        # dirty is a bitmask of rows/columns whose cells shrank since
        # their last hidden-single scan; only those units are rescanned.
        while True:
            while queue:
                code = queue.pop()
                i = code & 63
                if code & 16384:
                    bit = dom[i]
                    for p in peers[i]:
                        pm = dom[p]
                        if pm & bit:
                            nm = pm & ~bit
                            if not nm:
                                return False
                            dom[p] = nm
                            dirty |= umask[p]
                            nc = p
                            if nm & (nm - 1) == 0:
                                nc |= 16384
                            if less_than[p] and MINV[nm] > MINV[pm]:
                                nc |= MINV[nm] << 6
                            if greater_than[p] and MAXV[nm] < MAXV[pm]:
                                nc |= MAXV[nm] << 10
                            if nc > 63:
                                queue.append(nc)
                nmin = (code >> 6) & 15
                if nmin:
                    keep = ~((1 << nmin) - 1)
                    for b in less_than[i]:
                        bm = dom[b]
                        nm = bm & keep
                        if nm != bm:
                            if not nm:
                                return False
                            dom[b] = nm
                            dirty |= umask[b]
                            nc = b
                            if nm & (nm - 1) == 0:
                                nc |= 16384
                            if less_than[b] and MINV[nm] > MINV[bm]:
                                nc |= MINV[nm] << 6
                            if nc > 63:
                                queue.append(nc)
                nmax = code >> 10 & 15
                if nmax:
                    keep = (1 << (nmax - 1)) - 1
                    for a in greater_than[i]:
                        am = dom[a]
                        nm = am & keep
                        if nm != am:
                            if not nm:
                                return False
                            dom[a] = nm
                            dirty |= umask[a]
                            nc = a
                            if nm & (nm - 1) == 0:
                                nc |= 16384
                            if greater_than[a] and MAXV[nm] < MAXV[am]:
                                nc |= MAXV[nm] << 10
                            if nc > 63:
                                queue.append(nc)
            if not dirty:
                return True
            scan, dirty = dirty, 0
            # Hidden singles: a value with exactly one home in a unit.
            while scan:
                low = scan & -scan
                scan ^= low
                unit = units[low.bit_length() - 1]
                once = 0
                twice = 0
                for i in unit:
                    m = dom[i]
                    twice |= once & m
                    once |= m
                if once != full:
                    return False
                hidden = once & ~twice
                while hidden:
                    bit = hidden & -hidden
                    hidden ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                old = dom[i]
                                dom[i] = bit
                                dirty |= umask[i]
                                nc = i | 16384
                                if less_than[i] and MINV[bit] > MINV[old]:
                                    nc |= MINV[bit] << 6
                                if greater_than[i] and MAXV[bit] < MAXV[old]:
                                    nc |= MAXV[bit] << 10
                                queue.append(nc)
                            break
                    else:
                        return False

    def search(dom):
        # Minimum remaining values; ties go to the most constrained cell.
        best = -1
        best_size = 99
        best_deg = -1
        for i in range(ncells):
            m = dom[i]
            size = POP[m]
            if 1 < size < best_size or (size == best_size and degree[i] > best_deg):
                best = i
                best_size = size
                best_deg = degree[i]
                if size == 2 and degree[i] >= 4:
                    break
        if best < 0:
            return dom
        # Largest value first: it lowers the maximum of every cell this
        # one must stay below, so inequality bounds cascade furthest.
        m = dom[best]
        while m:
            bit = 1 << (MAXV[m] - 1)
            m ^= bit
            child = dom[:]
            child[best] = bit
            queue = []
            enqueue(queue, best, dom[best], bit)
            if propagate(child, queue, umask[best]):
                solved = search(child)
                if solved is not None:
                    return solved
        return None

    queue = []
    for i in range(ncells):
        enqueue(queue, i, full, dom0[i])
    if not propagate(dom0, queue, (1 << (2 * n)) - 1):
        return dom0
    solved = search(dom0)
    return solved if solved is not None else dom0


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out_lines = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        ncells = n * n
        givens = nums[pos:pos + ncells]
        pos += ncells
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        dom = solve_one(n, givens, ineq)
        for r in range(n):
            base = r * n
            out_lines.append(" ".join(
                DIGITS[MAXV[dom[base + c]] - 1] for c in range(n)))
    return "\n".join(out_lines) + "\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    try:
        for entry in sorted(os.listdir(in_dir)):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is None:
        sys.stdout.write(run(sys.stdin.buffer.read()))
        return
    with open(os.path.join(in_dir, name), "rb") as fh:
        result = run(fh.read())
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write(result)


if __name__ == "__main__":
    main()
