"""Generate the Glacier Ocean's ice spikes: twelve templates of the rift pack, three of each of four sizes.

Daxton chose them from three kinds: tall, thin and sharp. Each is a needle with up to three smaller ones that lean
away from it, and a foot under the sea. The shapes are fixed by the seed, so a run writes the same files again. The
land that is made with them is not made again: change nothing here once it is live. Run it from the repository root:

    python utils/generate_ice_spikes.py
"""

import gzip
import math
import random
import struct
from pathlib import Path
from typing import Any

OUT = Path('packs/rift/files/data/paradox/structure')
DATA_VERSION = 5023  # Minecraft 26.3
SEED = 75  # the idea's number
KEEL = 7  # blocks below the top of the sea; the placed feature's offset is the same
HEIGHTS = (12, 18, 26, 34)
RADII = (1.5, 1.9, 2.4, 2.9)
SHAPES = 3
STATE = {'down': 'false', 'east': 'false', 'north': 'false', 'south': 'false', 'up': 'true', 'west': 'true'}

Cell = tuple[int, int, int]


def cone(foot: tuple[float, float], lean: tuple[float, float], height: int, radius: float, keel: int) -> set[Cell]:
    """One tapering needle; y 0 is the first block above the sea, and below it the needle narrows again."""
    layers: dict[int, set[tuple[int, int]]] = {}
    last: set[tuple[int, int]] = set()
    for y in [*range(height), *range(-1, -keel - 1, -1)]:
        wide = radius * (1 - y / height if y >= 0 else (1 + y / (keel + 1)) ** 0.6)
        x, z = foot[0] + lean[0] * y, foot[1] + lean[1] * y
        layer = {
            (bx, bz)
            for bx in range(math.floor(x - wide), math.ceil(x + wide) + 1)
            for bz in range(math.floor(z - wide), math.ceil(z + wide) + 1)
            if math.hypot(bx - x, bz - z) <= wide + 0.05
        } or {(round(x), round(z))}
        last = layers[0] if y == -1 else last
        if last and not layer & last:  # every layer stands on the one below it
            layer = {min(last, key=lambda cell: (math.hypot(cell[0] - x, cell[1] - z), cell))}
        layers[y] = last = layer
    return {(x, y, z) for y, layer in layers.items() for x, z in layer}


def spike(rng: random.Random, size: int) -> set[Cell]:
    """A needle of one of the four sizes with 0, 1, 2 or 3 smaller ones round it."""
    height, radius = HEIGHTS[size] + rng.randint(-2, 2), RADII[size]
    cells = cone((0, 0), (rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04)), height, radius, KEEL)
    turn = rng.uniform(0, 6.3)
    for number in range(size):
        angle = turn + number * 2.1 + rng.uniform(-0.4, 0.4)
        way = (math.cos(angle), math.sin(angle))
        small = round(height * rng.uniform(0.3, 0.5))
        cells |= cone((way[0] * radius, way[1] * radius), (way[0] * 0.22, way[1] * 0.22), small, radius * 0.6, 5)
    return cells


def _text(value: str) -> bytes:
    """A string as NBT has it."""
    return struct.pack('>H', len(value)) + value.encode()


def _payload(value: Any) -> tuple[int, bytes]:
    """A value's NBT type and bytes: whole numbers, strings, lists of one type and compounds."""
    if isinstance(value, int):
        kind, data = 3, struct.pack('>i', value)
    elif isinstance(value, str):
        kind, data = 8, _text(value)
    elif isinstance(value, list):
        items = [_payload(item) for item in value]
        kind = 9
        data = struct.pack('>bi', items[0][0] if items else 0, len(items)) + b''.join(item[1] for item in items)
    else:
        parts = [(name, *_payload(item)) for name, item in value.items()]
        kind = 10
        data = b''.join(bytes([part[1]]) + _text(part[0]) + part[2] for part in parts) + b'\0'
    return kind, data


def template(cells: set[Cell]) -> bytes:
    """The structure file: the ice alone, so that nothing else is touched, with the needle in its middle."""
    half = max(max(abs(x), abs(z)) for x, _, z in cells)
    low, high = min(y for _, y, _ in cells), max(y for _, y, _ in cells)
    kind, data = _payload({
        'DataVersion': DATA_VERSION,
        'size': [2 * half + 1, high - low + 1, 2 * half + 1],
        'palette': [{'id': 'minecraft:mushroom_stem', 'properties': STATE}],
        'blocks': [{'pos': [x + half, y - low, z + half], 'state': 0} for x, y, z in sorted(cells)],
        'entities': [],
    })
    return gzip.compress(bytes([kind]) + _text('') + data, mtime=0)


def main() -> None:
    """Write the twelve templates."""
    rng = random.Random(SEED)
    OUT.mkdir(parents=True, exist_ok=True)
    for size in range(len(HEIGHTS)):
        for shape in range(SHAPES):
            (OUT / f'ice_spike_{size}_{shape}.nbt').write_bytes(template(spike(rng, size)))


if __name__ == '__main__':
    main()
