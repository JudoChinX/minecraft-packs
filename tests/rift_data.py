"""What the tests of the shipped rift data pack share: its files, and block states as the Mobs plugin writes them."""

import json
from typing import Any

from minecraft_packs.config import load_pack
from tests.helpers import REPO_ROOT

RIFT = load_pack(REPO_ROOT / 'packs' / 'rift')
DATA = RIFT.files_dir / 'data' / 'paradox'


def read(relative: str) -> Any:
    """The JSON file at a path under data/paradox/."""
    return json.loads((DATA / relative).read_text(encoding='utf-8'))


def features(biome: str) -> list[str]:
    """Every placed feature a biome lists, over all its steps."""
    return [feature for step in read(f'worldgen/biome/{biome}.json')['features'] for feature in step]


def state_string(state: dict[str, Any]) -> str:
    """A block state as BorrowedBlock.blockData() writes it: id[key=value,...], keys sorted."""
    properties = ','.join(f'{key}={value}' for key, value in sorted(state['properties'].items()))
    return f'{state["id"]}[{properties}]'


def ring_plants() -> dict[str, set[str]]:
    """The states of the wastes' two plants, id to states, from RING_PLANTS: the one place in the pack that names them."""
    plants: dict[str, set[str]] = {}
    lines = (RIFT.directory / 'RING_PLANTS').read_text(encoding='utf-8').splitlines()
    for line in (line for line in lines if line and not line.startswith('#')):
        plant, state = line.split('\t')
        assert state not in plants.setdefault(plant, set()), line
        plants[plant].add(state)
    return plants
