import os
import zlib
import base64

# Exact 15-puzzle solver: A* guided by the maximum of three additive
# disjoint pattern-database heuristics. Each division partitions the
# fifteen tiles into three groups of five; a group's table gives, for
# every placement of its tiles, the fewest moves of that group's own
# tiles needed to bring them home (blank travel through other tiles
# is charged to those tiles' groups), stored as a residual over the
# group's Manhattan sum. Three divisions (a block partition, its
# transpose and its half-turn) share eight distinct group tables.
# The heuristic is admissible, so the first time the solved board is
# taken from the priority buckets its depth is the optimum.
GROUPS = ((1, 2, 3, 5, 6), (4, 7, 8, 11, 12), (9, 10, 13, 14, 15),
          (1, 2, 5, 6, 9), (10, 11, 13, 14, 15), (3, 4, 7, 8, 12),
          (4, 5, 8, 9, 12), (1, 2, 3, 6, 7))
# division -> indices of its three groups in GROUPS
DIVISIONS = ((0, 1, 2), (3, 4, 5), (4, 6, 7))
TAB_SIZE = 1 << 20

NEIGH = []
for _p in range(16):
    _r, _c = divmod(_p, 4)
    _ns = []
    if _r > 0:
        _ns.append(_p - 4)
    if _r < 3:
        _ns.append(_p + 4)
    if _c > 0:
        _ns.append(_p - 1)
    if _c < 3:
        _ns.append(_p + 1)
    NEIGH.append(tuple(_ns))
SH = [4 * p for p in range(16)]
NB = [[(nb, SH[nb]) for nb in NEIGH[b]] for b in range(16)]
MD = [None] * 16
for _t in range(1, 16):
    MD[_t] = [abs(p // 4 - (_t - 1) // 4) + abs(p % 4 - (_t - 1) % 4)
              for p in range(16)]
# per tile and division: (group table index, slot in division, slot shift)
TILE_DIV = [[None] * 3 for _ in range(16)]
for _di, _div in enumerate(DIVISIONS):
    for _slot, _gi in enumerate(_div):
        for _i, _t in enumerate(GROUPS[_gi]):
            TILE_DIV[_t][_di] = (_gi, _slot, 4 * _i)


def load_tables():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, 'table.txt'), 'rb') as fh:
        raw = zlib.decompress(base64.b64decode(fh.read()))
    return [raw[i * TAB_SIZE:(i + 1) * TAB_SIZE] for i in range(8)]


def solve(board, tabs):
    state = 0
    pos = [0] * 16
    md = 0
    for p, t in enumerate(board):
        state |= t << (4 * p)
        pos[t] = p
        if t:
            md += MD[t][p]
    blank = pos[0]
    # per division: three table indices and residual sum
    divs = []
    h = 0
    for div in DIVISIONS:
        idx = []
        s = 0
        for gi in div:
            v = 0
            for i, t in enumerate(GROUPS[gi]):
                v |= pos[t] << (4 * i)
            idx.append(v)
            s += tabs[gi][v]
        divs.append((idx[0], idx[1], idx[2], s))
        if md + s > h:
            h = md + s
    if h == 0:
        return 0
    # node: state, blank, md, div0(4), div1(4), div2(4), h, g
    start = (state, blank, md,
             divs[0][0], divs[0][1], divs[0][2], divs[0][3],
             divs[1][0], divs[1][1], divs[1][2], divs[1][3],
             divs[2][0], divs[2][1], divs[2][2], divs[2][3],
             h, 0)
    # priority buckets by f, inside each by depth g descending
    buckets = {h: ([[] for _ in range(128)], 0)}
    buckets[h][0][0].append(start)
    seen = {state: 0}
    f = h
    nb_tab = NB
    sh = SH
    mdt = MD
    tile_div = TILE_DIV
    while True:
        while f < 200:
            b = buckets.get(f)
            if b is not None and b[1] >= 0 and \
                    any(b[0][g] for g in range(b[1], -1, -1)):
                break
            f += 1
        if f >= 200:
            return -1
        stacks, maxg = buckets[f]
        low = f
        while True:
            while maxg >= 0 and not stacks[maxg]:
                maxg -= 1
            if maxg < 0:
                break
            node = stacks[maxg].pop()
            state = node[0]
            g = node[16]
            if seen.get(state, -1) != g:
                continue
            h = node[15]
            if h == 0:
                return g
            blank = node[1]
            md = node[2]
            ng = g + 1
            shb = sh[blank]
            for nb, shn in nb_tab[blank]:
                tile = (state >> shn) & 15
                ns = state ^ (tile << shb) ^ (tile << shn)
                if seen.get(ns, 999) <= ng:
                    continue
                seen[ns] = ng
                nmd = md + mdt[tile][blank] - mdt[tile][nb]
                td = tile_div[tile]
                fields = [ns, nb, nmd]
                nh = 0
                for di in range(3):
                    base = 3 + 4 * di
                    gi, slot, sshift = td[di]
                    old_idx = node[base + slot]
                    ni = old_idx + ((blank - nb) << sshift)
                    s = node[base + 3] + tabs[gi][ni] - tabs[gi][old_idx]
                    if slot == 0:
                        fields += [ni, node[base + 1], node[base + 2], s]
                    elif slot == 1:
                        fields += [node[base], ni, node[base + 2], s]
                    else:
                        fields += [node[base], node[base + 1], ni, s]
                    if nmd + s > nh:
                        nh = nmd + s
                fields += [nh, ng]
                nf = ng + nh
                b = buckets.get(nf)
                if b is None:
                    b = ([[] for _ in range(128)], ng)
                    buckets[nf] = b
                b[0][ng].append(tuple(fields))
                if ng > b[1]:
                    buckets[nf] = (b[0], ng)
                if nf == f and ng > maxg:
                    maxg = ng
                if nf < low:
                    low = nf
        buckets[f] = (stacks, -1)
        f = low if low < f else f + 1


def main():
    in_dir = '/input'
    name = sorted(os.listdir(in_dir))[0]
    with open(os.path.join(in_dir, name), 'rb') as fh:
        nums = list(map(int, fh.read().split()))
    tabs = load_tables()
    answers = []
    for i in range(0, len(nums), 16):
        answers.append(str(solve(nums[i:i + 16], tabs)))
    out_dir = '/output'
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + '.out' if name.endswith('.in') else name + '.out'
    with open(os.path.join(out_dir, out_name), 'w') as fh:
        fh.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
