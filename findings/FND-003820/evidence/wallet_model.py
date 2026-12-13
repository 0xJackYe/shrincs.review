"""Offline counter protocol. No keys or signatures. Only synthetic, serialized calls."""
from dataclasses import dataclass
from hashlib import sha256

N = 32
RADIX = 257
END = 256
UNIT = tuple(RADIX ** i for i in range(N))
R = RADIX ** N
WIDTH = 33
DEPTH = 27
DOMAIN = b"counter-lab/old-rank-intent/32x257/v1\x00"


class Unavailable(Exception):
    """Do not attempt stateful use."""


class Exhausted(Unavailable):
    """The selected key has no stateful slots left."""


def require(condition):
    if not condition:
        raise Unavailable("invalid or unauthenticated state")


def check_index(index, size):
    require(type(index) is int and 0 <= index < size)


def check_bytes(data, size):
    require(type(data) is bytes and len(data) == size)


def plain(x):
    check_index(x, R)
    return x.to_bytes(WIDTH, "big")


def digit(x, i):
    check_index(x, R)
    check_index(i, N)
    return x // UNIT[i] % RADIX


def advance(x, i):
    slot = digit(x, i)
    if slot == END:
        raise Exhausted()
    return slot, x + UNIT[i]


def intent(x, i):
    advance(x, i)
    return (x + (i + 1) * R).to_bytes(WIDTH, "big")


def candidates(word):
    check_bytes(word, WIDTH)
    tag, x = divmod(int.from_bytes(word, "big"), R)
    if not tag:
        return (x,)
    i = tag - 1
    check_index(i, N)
    require(digit(x, i) < END)
    return x, x + UNIT[i]


def leaf(x, depth):
    return sha256(DOMAIN + bytes([depth, 0]) + plain(x)).digest()


def branch(left, right, depth):
    return sha256(DOMAIN + bytes([depth, 1]) + left + right).digest()


def fold(x, packet, path, depth):
    """Path order is bottom up. Packet number and layout come from the device."""
    check_index(depth, DEPTH + 1)
    check_index(packet, 1 << depth)
    require(type(path) is tuple and len(path) == depth)
    node = leaf(x, depth)
    for sibling in path:
        check_bytes(sibling, 32)
        if packet & 1:
            node = branch(sibling, node, depth)
        else:
            node = branch(node, sibling, depth)
        packet >>= 1
    return node


def resolve(root, packet, word, path, depth):
    """The only output is an authenticated rank. A tag cannot grant a permit."""
    check_bytes(root, 32)
    matches = [x for x in candidates(word) if fold(x, packet, path, depth) == root]
    require(len(matches) == 1)
    return matches[0]


class Tree:
    """Host-side sparse reconstruction. Implicit zeroes must also authenticate."""
    def __init__(self, ranks, depth):
        check_index(depth, DEPTH + 1)
        for packet in ranks:
            check_index(packet, 1 << depth)
        layer = {k: leaf(x, depth) for k, x in ranks.items()}
        empty = leaf(0, depth)
        self.levels = []
        for _ in range(depth):
            self.levels.append((layer, empty))
            layer = {i: branch(layer.get(2*i, empty), layer.get(2*i+1, empty), depth)
                     for i in {k >> 1 for k in layer}}
            empty = branch(empty, empty, depth)
        self.root = layer.get(0, empty)

    def path(self, packet):
        check_index(packet, 1 << len(self.levels))
        return tuple(layer.get((packet >> level) ^ 1, empty)
                     for level, (layer, empty) in enumerate(self.levels))


@dataclass
class Store:
    """Two independent atomic replacement operations. Hooks are test observers."""
    host: dict[int, bytes]
    device: bytes
    depth: int = DEPTH

    def packet_write(self, packet, data, operation):
        self.host[packet] = data

    def root_write(self, data):
        self.device = data

    def event(self, name, pair=None):
        pass


def recover(store):
    """Reconstruct a matching view or stop. No writes or calls during recovery."""
    check_index(store.depth, DEPTH + 1)
    check_bytes(store.device, 32)
    require(type(store.host) is dict)
    ranks = {}
    pending = None
    for packet, word in store.host.items():
        check_index(packet, 1 << store.depth)
        options = candidates(word)
        ranks[packet] = options[0]
        if len(options) > 1:
            require(pending is None)
            pending = packet
    tree = Tree(ranks, store.depth)
    if pending is not None:
        # Only one leaf has two alternatives. Its sibling hashes are unchanged.
        ranks[pending] = resolve(store.device, pending, store.host[pending],
                                 tree.path(pending), store.depth)
        tree = Tree(ranks, store.depth)
    require(tree.root == store.device)
    return tree, pending


def current(store, tree, packet):
    path = tree.path(packet)
    word = store.host.get(packet, plain(0))
    return resolve(store.device, packet, word, path, store.depth), path


def reserve_and_observe(store, key):
    """One serialized operation. Abort on any error. No signing API or retry permit."""
    check_index(store.depth, DEPTH + 1)
    check_index(key, N << store.depth)
    packet, i = divmod(key, N)
    tree, pending = recover(store)
    x, path = current(store, tree, packet)
    slot, y = advance(x, i)
    updated = fold(y, packet, path, store.depth)
    require(updated != store.device)

    # A different pending packet must be canonical before preparing this one.
    if pending is not None and pending != packet:
        prior, _ = current(store, tree, pending)
        store.packet_write(pending, plain(prior), "normalize")
        store.event("normalized")

    store.event("before_prepare")
    store.packet_write(packet, intent(x, i), "prepare")
    store.event("prepared")
    store.root_write(updated)  # Sole commit point. A lost reply ends this call.
    store.event("acknowledged")
    # Only this uninterrupted continuation reaches the synthetic invocation.
    # Even if delivery fails, the committed slot is already gone.
    store.event("invoked", (key, slot))
    store.event("delivered")
