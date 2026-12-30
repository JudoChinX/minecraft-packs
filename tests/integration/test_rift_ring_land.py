"""Tests pinning the new land of the rift data pack: the ground, the trees, the sea grass and the ice spikes."""

import gzip
import random
import re
import runpy
from typing import Any

import pytest

from tests.rift_data import DATA
from tests.rift_data import RIFT
from tests.rift_data import features
from tests.rift_data import read
from tests.rift_data import ring_plants
from tests.rift_data import state_string

_STEM, _BROWN = 'minecraft:mushroom_stem', 'minecraft:brown_mushroom_block'
_NOT_UNDER_WATER = {
    'type': 'minecraft:water',
    'offset': -1,
    'surface_depth_multiplier': 0,
    'add_stone_depth': False,
}


def _ring_states() -> dict[str, str]:
    """The blocks the ring is made of, id to state, from RING_STATES: the one place in the pack that names them."""
    lines = (RIFT.directory / 'RING_STATES').read_text(encoding='utf-8').splitlines()
    rows = [line.split('\t') for line in lines if line and not line.startswith('#')]
    assert len({row[0] for row in rows}) == len({row[1] for row in rows}) == len(rows)
    ores = (RIFT.directory / 'ORE_STATES').read_text(encoding='utf-8').splitlines()
    assert not {row[1] for row in rows} & set(ores)
    return {row[0]: row[1] for row in rows}


def _surface_rules() -> list[Any]:
    """The rules under above_preliminary_surface, in order."""
    found = [
        rule['then_run']['sequence']
        for rule in read('worldgen/material_rule/rift.json')['sequence']
        if isinstance(rule, dict) and rule['if_true'] == {'type': 'minecraft:above_preliminary_surface'}
    ]
    assert len(found) == 1
    rules: list[Any] = found[0]
    return rules


def _laid(rule: Any) -> list[dict[str, Any]]:
    """Every block state a rule lays, in order; a rule named by its id lays none of ours."""
    if isinstance(rule, list):
        return [state for item in rule for state in _laid(item)]
    laid: list[dict[str, Any]] = []
    if isinstance(rule, dict):
        laid = [rule['result_state']] if 'result_state' in rule else _laid(rule.get('then_run') or rule.get('sequence'))
    return laid


def _steps(rule: Any) -> tuple[list[dict[str, Any]], Any]:
    """The conditions a rule asks one inside the other, and the rule under them."""
    conditions = []
    while isinstance(rule, dict) and rule['type'] == 'minecraft:condition':
        conditions.append(rule['if_true'])
        rule = rule['then_run']
    return conditions, rule


def test_ring_states_are_complete() -> None:
    """Test each line names all six faces, and that ground is brown and everything of a tree a stem (the plan's P1)."""
    states = _ring_states()
    faces = r'\[down=\w+,east=\w+,north=\w+,south=\w+,up=\w+,west=\w+\]'

    assert set(states) == {
        'duality_oak_log',
        'black_duality_oak_leaves',
        'white_duality_oak_leaves',
        'paradox_magma',
        'paradox_ice',
        'duality_soil',
        'rift_sand',
    }
    for block, state in states.items():
        base = _BROWN if block in {'duality_soil', 'rift_sand'} else _STEM
        assert re.fullmatch(base + faces, state), block


def test_the_rule_round_the_ring_is_as_it_was() -> None:
    """Test bedrock and the ore veins come first, then the surface, the primary cave and the deepslate, in that order."""
    rules = read('worldgen/material_rule/rift.json')['sequence']

    assert rules[:3] == [
        'minecraft:bedrock_floor',
        'minecraft:overworld/copper_ore_vein',
        'minecraft:overworld/iron_ore_vein',
    ]
    assert [rule['if_true'] for rule in rules[3:5]] == [
        {'type': 'minecraft:above_preliminary_surface'},
        {'type': 'minecraft:biome', 'biome_is': 'paradox:primary_cave'},
    ]
    assert rules[5:] == ['minecraft:overworld/underground']


def test_magma_patches_are_wide_and_flat() -> None:
    """Test the noise is in the 26.3 form and has patches of about 32 blocks, not speckles."""
    noise = read('worldgen/noise/magma.json')

    assert (noise['base_octave'], noise['octave_count']) == (-5, 2)
    assert set(noise) == {'base_amplitude', 'base_octave', 'octave_count'}
    assert 0.9 < noise['base_amplitude'] < 1


def test_ring_ground_comes_before_vanillas() -> None:
    """Test the two areas' ground is asked first, and everything not taken falls through to vanilla's rule."""
    rules = _surface_rules()

    assert rules[-1] == 'minecraft:overworld/surface'
    assert [rule['if_true'] for rule in rules[:-1]] == [
        {'type': 'minecraft:biome', 'biome_is': 'paradox:magma_desert'},
        {'type': 'minecraft:biome', 'biome_is': 'paradox:duality_jungle'},
    ]


def test_ring_ground_names_only_its_states() -> None:
    """Test the desert is magma and rift sand, the jungle duality soil, and nothing else is laid."""
    states = _ring_states()
    desert, jungle = (_laid(rule) for rule in _surface_rules()[:-1])

    assert [state_string(state) for state in desert] == [states['paradox_magma'], states['rift_sand']]
    assert [state_string(state) for state in jungle] == [states['duality_soil']]


def test_ring_ground_never_touches_the_rift() -> None:
    """Test none of the pack's own states is laid outside the two areas' rules: the old land keeps vanilla's ground."""
    whole = _laid(read('worldgen/material_rule/rift.json')['sequence'])

    assert len([state for state in whole if isinstance(state, dict)]) == 3
    assert [state for state in whole if isinstance(state, dict)] == _laid(_surface_rules()[:-1])


def test_desert_ground_is_magma_in_patches_on_deep_sand() -> None:
    """Test magma is 2 deep, by its noise and never under water, and the sand 4 deep or a little more everywhere."""
    _, rule = _steps(_surface_rules()[0])
    magma, sand = (_steps(item)[0] for item in rule['sequence'])
    floor = {'type': 'minecraft:stone_depth', 'surface_type': 'floor', 'add_surface_depth': False}

    assert magma[0] == {
        'type': 'minecraft:noise_threshold',
        'noise': 'paradox:magma',
        'min_threshold': 0.31,
        'max_threshold': 10,
    }
    assert magma[1:] == [_NOT_UNDER_WATER, {**floor, 'offset': 1, 'secondary_depth_range': 0}]
    assert sand == [{**floor, 'offset': 3, 'secondary_depth_range': 2}]


def test_jungle_ground_is_one_soil_out_of_water() -> None:
    """Test duality soil is the top block alone, and a river's bed stays vanilla's."""
    conditions, _ = _steps(_surface_rules()[1])

    assert conditions[1:] == [
        _NOT_UNDER_WATER,
        {
            'type': 'minecraft:stone_depth',
            'surface_type': 'floor',
            'add_surface_depth': False,
            'offset': 0,
            'secondary_depth_range': 0,
        },
    ]


def _vanilla_tree(
    foliage: dict[str, Any], trunk: dict[str, Any], size: dict[str, Any], *, vines: bool
) -> dict[str, Any]:
    """The shape of a tree of the 26.3 jar: every field but its blocks and its decorators."""
    return {
        'type': 'minecraft:tree',
        'foliage_placer': foliage,
        'ignore_vines': vines,
        'minimum_size': {'type': 'minecraft:two_layers_feature_size', **size},
        'trunk_placer': trunk,
    }


def _trunk(kind: str, base: int, rand_a: int, rand_b: int) -> dict[str, Any]:
    """A trunk placer as vanilla writes it."""
    return {
        'type': f'minecraft:{kind}_trunk_placer',
        'base_height': base,
        'height_rand_a': rand_a,
        'height_rand_b': rand_b,
    }


_BLOB = {'type': 'minecraft:blob_foliage_placer', 'height': 3, 'offset': 0, 'radius': 2}
_JUNGLE = {'type': 'minecraft:jungle_foliage_placer', 'height': 2, 'offset': 0, 'radius': 2}
# mega_jungle_tree, jungle_tree and oak of the 26.3 jar.
_VANILLA_TREES = {
    'duality_mega': _vanilla_tree(
        _JUNGLE, _trunk('mega_jungle', 10, 2, 19), {'lower_size': 1, 'upper_size': 2}, vines=False
    ),
    'duality_tall': _vanilla_tree(_BLOB, _trunk('straight', 4, 8, 0), {}, vines=True),
    'duality_small': _vanilla_tree(_BLOB, _trunk('straight', 4, 2, 0), {}, vines=True),
}


@pytest.mark.parametrize('name', sorted(_VANILLA_TREES))
def test_duality_trees_are_vanillas_shapes(name: str) -> None:
    """Test each tree is a vanilla tree field by field, but for its blocks and its decorators."""
    tree = read(f'worldgen/feature/{name}.json')
    ours = {'trunk_provider', 'foliage_provider', 'below_trunk_provider', 'decorators'}

    assert {key: value for key, value in tree.items() if key not in ours} == _VANILLA_TREES[name]
    assert ours < set(tree)
    assert state_string(tree['trunk_provider']) == _ring_states()['duality_oak_log']


@pytest.mark.parametrize('name', sorted(_VANILLA_TREES))
def test_duality_leaves_are_half_and_half(name: str) -> None:
    """Test every leaf is drawn anew, black or white with the same chance."""
    leaves = read(f'worldgen/feature/{name}.json')['foliage_provider']
    states = _ring_states()

    assert leaves['type'] == 'minecraft:weighted'
    assert [(state_string(entry['data']), entry['weight']) for entry in leaves['entries']] == [
        (states['black_duality_oak_leaves'], 1),
        (states['white_duality_oak_leaves'], 1),
    ]


@pytest.mark.parametrize('name', sorted(_VANILLA_TREES))
def test_duality_trees_have_no_decorators(name: str) -> None:
    """Test no tree has vines or cocoa, which ask for jungle wood and are green (P2)."""
    assert read(f'worldgen/feature/{name}.json')['decorators'] == []


@pytest.mark.parametrize('name', sorted(_VANILLA_TREES))
def test_duality_trees_stand_on_soil_only(name: str) -> None:
    """Test each tree asks for the brown block below, which in the jungle is duality soil alone, and leaves soil there."""
    checked = read(f'worldgen/placed_feature/{name}_checked.json')

    assert state_string(read(f'worldgen/feature/{name}.json')['below_trunk_provider']) == _ring_states()['duality_soil']
    assert checked == {
        'feature': f'paradox:{name}',
        'placement': [
            {
                'type': 'minecraft:block_predicate_filter',
                'predicate': {'type': 'minecraft:matching_blocks', 'blocks': _BROWN, 'offset': [0, -1, 0]},
            }
        ],
    }


def test_duality_trees_are_mixed_of_the_three() -> None:
    """Test the jungle picks among the three checked trees, 3 tries a chunk, on dry ground."""
    trees = read('worldgen/feature/duality_trees.json')
    placed = read('worldgen/placed_feature/duality_trees.json')

    assert trees == {
        'type': 'minecraft:random_selector',
        'features': [
            {'feature': 'paradox:duality_mega_checked', 'chance': 0.25},
            {'feature': 'paradox:duality_tall_checked', 'chance': 0.4},
        ],
        'default': 'paradox:duality_small_checked',
    }
    assert placed == {
        'feature': 'paradox:duality_trees',
        'placement': [
            {'type': 'minecraft:count', 'count': 3},
            {'type': 'minecraft:in_square'},
            {'type': 'minecraft:surface_water_depth_filter', 'max_water_depth': 0},
            {'type': 'minecraft:heightmap', 'heightmap': 'OCEAN_FLOOR'},
            {'type': 'minecraft:biome'},
        ],
    }


_CLAY, _WATER = 'minecraft:clay', 'minecraft:water'
# What the two swaps of the finished land read (the Mobs plugin's rock_states.txt and surface_ring_states.txt).
_SWAPPED = {
    'minecraft:stone',
    'minecraft:deepslate',
    'minecraft:tuff',
    'minecraft:smooth_basalt',
    'minecraft:granite',
    'minecraft:diorite',
    'minecraft:andesite',
    'minecraft:dirt',
    'minecraft:gravel',
    'minecraft:grass_block',
    'minecraft:mud',
    'minecraft:warped_wart_block',
}


def _sea_grass() -> tuple[dict[str, Any], dict[str, Any]]:
    """The two members of the sea grass' sequence: the bed and the tufts on it."""
    feature = read('worldgen/feature/paradox_sea_grass.json')
    assert feature['type'] == 'minecraft:sequence'
    bed, tufts = feature['features']
    return bed, tufts


def test_sea_grass_is_the_plugins_state() -> None:
    """Test the grass is a planted mangrove propagule of age 0 in water, the one RING_PLANTS names."""
    _, tufts = _sea_grass()
    state = 'minecraft:mangrove_propagule[age=0,hanging=false,stage=1,waterlogged=true]'

    assert tufts['feature']['type'] == 'minecraft:simple_block'
    assert state_string(tufts['feature']['to_place']) == state
    assert ring_plants()['paradox_sea_grass'] == {state}


def test_sea_grass_only_in_water_on_clay() -> None:
    """Test 16 tufts a bed, each asked for water at its place and clay below: vanilla's own rule keeps it there."""
    _, tufts = _sea_grass()
    sideways, level = ({'type': 'minecraft:trapezoid', 'min': -n, 'max': n, 'plateau': 0} for n in (3, 0))

    assert tufts['placement'] == [
        {'type': 'minecraft:count', 'count': 16},
        {'type': 'minecraft:offset', 'x': sideways, 'y': level, 'z': sideways},
        {'type': 'minecraft:heightmap', 'heightmap': 'OCEAN_FLOOR_WG'},
        {
            'type': 'minecraft:block_predicate_filter',
            'predicate': {
                'type': 'minecraft:all_of',
                'predicates': [
                    {'type': 'minecraft:matching_blocks', 'blocks': _WATER},
                    {'type': 'minecraft:matching_blocks', 'blocks': _CLAY, 'offset': [0, -1, 0]},
                ],
            },
        },
    ]


def test_the_clay_comes_before_the_grass() -> None:
    """Test the bed is the first member, at the origin itself: a sequence ends at the first that did nothing."""
    bed, _ = _sea_grass()

    assert bed['feature']['type'] == 'minecraft:disk'
    assert bed['feature']['state_provider'] == {'id': _CLAY}
    assert bed['placement'] == []


def test_the_clay_is_laid_in_the_floor() -> None:
    """Test the disk reaches one block down from the water over the floor, and changes only a block with water above."""
    disk = _sea_grass()[0]['feature']

    assert disk['half_height'] == 1
    assert disk['radius'] == {'type': 'minecraft:uniform', 'min_inclusive': 2, 'max_inclusive': 3}
    assert disk['target'] == {
        'type': 'minecraft:all_of',
        'predicates': [
            {
                'type': 'minecraft:matching_blocks',
                'blocks': ['minecraft:gravel', 'minecraft:sand', 'minecraft:dirt', _CLAY],
            },
            {'type': 'minecraft:matching_fluids', 'fluids': _WATER, 'offset': [0, 1, 0]},
        ],
    }


def test_sea_grass_ground_is_in_no_swap() -> None:
    """Test neither swap of the finished land takes the clay away from under the grass."""
    bed, tufts = _sea_grass()

    assert bed['feature']['state_provider']['id'] not in _SWAPPED
    assert tufts['feature']['to_place']['id'] not in _SWAPPED


def _nbt(data: bytes) -> Any:
    """The generator writes four kinds of NBT; this reads the same four back."""

    def text(at: int) -> tuple[str, int]:
        end = at + 2 + int.from_bytes(data[at : at + 2])
        return data[at + 2 : end].decode(), end

    def number(at: int) -> tuple[int, int]:
        return int.from_bytes(data[at : at + 4], signed=True), at + 4

    def items(at: int) -> tuple[list[Any], int]:
        found, inner, count, at = [], data[at], int.from_bytes(data[at + 1 : at + 5]), at + 5
        for _ in range(count):
            item, at = value(inner, at)
            found.append(item)
        return found, at

    def compound(at: int) -> tuple[dict[str, Any], int]:
        found: dict[str, Any] = {}
        while data[at]:
            inner = data[at]
            name, at = text(at + 1)
            found[name], at = value(inner, at)
        return found, at + 1

    def value(kind: int, at: int) -> tuple[Any, int]:
        readers: dict[int, Any] = {3: number, 8: text, 9: items, 10: compound}
        result: tuple[Any, int] = readers[kind](at)
        return result

    return value(10, 3)[0]


def test_spikes_are_our_ice_and_spare_the_ground() -> None:
    """Test a spike is one of twelve templates of paradox ice alone, and that the Rift's ground stays as it is."""
    spike = read('worldgen/feature/paradox_ice_spike.json')
    processor = {'processor_type': 'minecraft:protected_blocks', 'value': '#paradox:rift_ground'}
    names = {path.stem for path in (DATA / 'structure').glob('*.nbt')}

    assert spike['type'] == 'minecraft:template'
    assert spike['processors'] == {'processors': [processor]}
    assert {entry['data']['id'] for entry in spike['templates']} == {f'paradox:{name}' for name in names}
    assert len(spike['templates']) == len(names) == 12
    ground = set(read('tags/block/rift_ground.json')['values'])
    assert {'minecraft:stone', 'minecraft:gravel', _STEM, _BROWN} <= ground
    assert not {_WATER, 'minecraft:air'} & ground


def test_spikes_stand_whole_in_the_sea() -> None:
    """Test every spike is one piece of our ice, seven deep, and never wider than a chunk beside its own can take."""
    for path in sorted((DATA / 'structure').glob('*.nbt')):
        found = _nbt(gzip.decompress(path.read_bytes()))
        cells = {tuple(block['pos']) for block in found['blocks']}
        assert [state_string(state) for state in found['palette']] == [_ring_states()['paradox_ice']], path.name
        assert found['size'][0] == found['size'][2] <= 13, path.name
        assert 17 <= found['size'][1] <= 43, path.name
        seen, edge = set(), {min(cells)}
        while edge:
            seen |= edge
            edge = {
                near
                for x, y, z in edge
                for near in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1))
                if near in cells and near not in seen
            }
        assert seen == cells, path.name


def test_spike_files_are_as_generated() -> None:
    """Test the templates are what utils/generate_ice_spikes.py writes."""
    made = runpy.run_path('utils/generate_ice_spikes.py')
    rng = random.Random(made['SEED'])
    for size in range(4):
        for shape in range(made['SHAPES']):
            stored = (DATA / f'structure/ice_spike_{size}_{shape}.nbt').read_bytes()
            assert gzip.decompress(stored) == gzip.decompress(made['template'](made['spike'](rng, size)))


def test_ocean_features_are_as_often_as_planned() -> None:
    """Test 2 beds a chunk on the floor under water, and 2 spikes a chunk from the top of the sea."""
    grass, spike = (
        read(f'worldgen/placed_feature/{name}.json')['placement'] for name in ('paradox_sea_grass', 'paradox_ice_spike')
    )

    assert grass == [
        {'type': 'minecraft:count', 'count': 2},
        {'type': 'minecraft:in_square'},
        {'type': 'minecraft:heightmap', 'heightmap': 'OCEAN_FLOOR_WG'},
        {
            'type': 'minecraft:block_predicate_filter',
            'predicate': {'type': 'minecraft:matching_blocks', 'blocks': _WATER},
        },
        {'type': 'minecraft:biome'},
    ]
    assert spike == [
        {'type': 'minecraft:count', 'count': 2},
        {'type': 'minecraft:in_square'},
        {'type': 'minecraft:heightmap', 'heightmap': 'WORLD_SURFACE_WG'},
        {'type': 'minecraft:biome'},
        {
            'type': 'minecraft:block_predicate_filter',
            'predicate': {'type': 'minecraft:matching_blocks', 'blocks': _WATER, 'offset': [0, -1, 0]},
        },
        {'type': 'minecraft:offset', 'x': 0, 'y': -7, 'z': 0},
    ]


@pytest.mark.parametrize(
    ('feature', 'home'), [('paradox_ice_spike', 'glacier_ocean'), ('paradox_sea_grass', 'aquaria')]
)
def test_ocean_features_grow_in_one_ocean_only(feature: str, home: str) -> None:
    """Test spikes stand in the Glacier Ocean alone, and sea grass in Aquaria alone."""
    biomes = {
        path.stem for path in (DATA / 'worldgen/biome').glob('*.json') if f'paradox:{feature}' in features(path.stem)
    }
    assert biomes == {home}
