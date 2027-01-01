"""Tests pinning the shipped rift data pack: its kind, format, references, and the Rift's worldgen numbers."""

import itertools
import json
import re
import struct
from collections.abc import Callable
from functools import cache
from pathlib import Path
from typing import Any

import pytest

from minecraft_packs.build import pack_entries
from tests.rift_data import DATA as _DATA
from tests.rift_data import RIFT as _RIFT
from tests.rift_data import features as _features
from tests.rift_data import read as _read
from tests.rift_data import ring_plants as _ring_plants
from tests.rift_data import state_string as _state_string

_REFERENCE = re.compile(r'^paradox:([a-z0-9_/]+)$')
_ORES = ('eatherite', 'pirelite', 'paralite', 'abyslite')
_RING = ('magma_desert', 'duality_jungle', 'paradox_wastes')
_OCEANS = ('aquaria', 'glacier_ocean')
_ORE_TARGETS = ['minecraft:stone_ore_replaceables', 'minecraft:deepslate_ore_replaceables']


def _strings(value: object) -> list[str]:
    """Every string anywhere in a JSON value."""
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return [found for item in value for found in _strings(item)]
    return [value] if isinstance(value, str) else []


def _json_files() -> list[Path]:
    return sorted(_DATA.rglob('*.json'))


def _modifier(placed: dict[str, Any], kind: str) -> dict[str, Any]:
    """The one placement modifier of a type in a placed feature."""
    found = [m for m in placed['placement'] if m['type'] == f'minecraft:{kind}']
    assert len(found) == 1, f'{kind}: {found}'
    return found[0]


def test_rift_is_a_data_pack_for_26_3() -> None:
    """Test the pack is a data pack declaring format 121, the 26.3 data pack format."""
    assert _RIFT.kind == 'data'
    assert (_RIFT.min_format, _RIFT.max_format) == (121, 121)


def test_rift_entries_build() -> None:
    """Test the pack assembles: only data/paradox/ files, pack.png and pack.mcmeta, with the dimension."""
    entries, _ = pack_entries(_RIFT, {})

    assert all(name.startswith('data/paradox/') or name in {'pack.mcmeta', 'pack.png'} for name in entries)
    assert 'data/paradox/dimension/rift.json' in entries
    assert 'data/paradox/loot_table/chests/ancient_ruin.json' in entries


@pytest.mark.parametrize('path', _json_files(), ids=lambda p: p.relative_to(_DATA).as_posix())
def test_rift_references_resolve(path: Path) -> None:
    """Test every paradox:<id> a file names is a file in the pack."""
    files = [*_json_files(), *(_DATA / 'structure').glob('*.nbt')]
    defined = {p.relative_to(_DATA).with_suffix('').as_posix() for p in files}
    for value in _strings(json.loads(path.read_text(encoding='utf-8'))):
        match = _REFERENCE.match(value)
        if match:
            assert any(d.endswith('/' + match.group(1)) for d in defined), f'{value} does not resolve'


def test_rift_dimension_type_height() -> None:
    """Test the dimension type reaches y -416 to 320, both multiples of 16, with respawn anchors and raids off."""
    dimension_type = _read('dimension_type/rift.json')

    assert (dimension_type['min_y'], dimension_type['height'], dimension_type['logical_height']) == (-416, 736, 736)
    assert dimension_type['min_y'] % 16 == 0
    assert dimension_type['height'] % 16 == 0
    assert dimension_type['attributes']['minecraft:gameplay/respawn_anchor_works'] is False
    assert dimension_type['attributes']['minecraft:gameplay/can_start_raid'] is False


def test_rift_biomes_have_no_carvers() -> None:
    """Test no biome lists a carver: a vanilla cave carver would fill the deep stone with lava."""
    for biome in (
        'the_rift',
        'the_rift_west',
        'snowlands',
        'pastel_estate',
        'sunshine_plateau',
        'alluring_sanctuary',
        'shores_of_oblivion',
        'duality_plains',
        'riftlands',
        'primary_cave',
        *_RING,
        *_OCEANS,
    ):
        assert not _read(f'worldgen/biome/{biome}.json')['carvers'], biome


def test_rift_noise_settings_widened() -> None:
    """Test the noise settings match the dimension type's height and route to the pack's own material rule."""
    settings = _read('worldgen/noise_settings/rift.json')
    dimension = _read('dimension/rift.json')

    assert (settings['noise']['min_y'], settings['noise']['height']) == (-416, 736)
    assert settings['material_rule'] == 'paradox:rift'
    assert dimension['generator']['settings'] == 'paradox:rift'
    assert dimension['type'] == 'paradox:rift'
    biomes = {entry['biome'] for entry in dimension['generator']['biome_source']['biomes']}
    assert biomes == {
        'paradox:the_rift',
        'paradox:the_rift_west',
        'paradox:magma_desert',
        'paradox:duality_jungle',
        'paradox:paradox_wastes',
        'paradox:aquaria',
        'paradox:glacier_ocean',
        'paradox:primary_cave',
    }


def test_rift_ore_features_place_the_four_states() -> None:
    """Test each ore feature places its ORE_STATES line, in stone and deepslate, in that order of ores."""
    lines = (_RIFT.directory / 'ORE_STATES').read_text(encoding='utf-8').splitlines()

    assert len(lines) == len(_ORES)
    for ore, line in zip(_ORES, lines, strict=True):
        feature = _read(f'worldgen/feature/{ore}_ore.json')
        tags = [target['target']['tag'] for target in feature['targets'] if 'tag' in target['target']]
        assert feature['type'] == 'minecraft:ore'
        assert tags == _ORE_TARGETS, ore
        assert {_state_string(target['state']) for target in feature['targets']} == {line}, ore


@pytest.mark.parametrize(
    ('ore', 'bottom', 'top', 'size', 'count', 'discard'),
    [
        ('eatherite', -64, 100, 6, 6, 0.0),
        ('pirelite', -100, 0, 4, 3, 0.0),
        ('paralite', -200, -40, 3, 2, 0.0),
        # One vein in 5 chunks (a rarity filter, not a count): the 2026-10-26 settlement, size 3 and discard 0.5,
        # since a size-2 vein with discard 1.0 places nothing on 26.3.
        ('abyslite', -400, -120, 3, None, 0.5),
    ],
)
def test_rift_ore_ranges(ore: str, bottom: int, top: int, size: int, count: int | None, discard: float) -> None:
    """Test each ore's height range, vein size, veins per chunk and air-exposure discard."""
    feature = _read(f'worldgen/feature/{ore}_ore.json')
    placed = _read(f'worldgen/placed_feature/{ore}_ore.json')
    height = _modifier(placed, 'height_range')['height']

    assert placed['feature'] == f'paradox:{ore}_ore'
    assert (feature['size'], feature['discard_chance_on_air_exposure']) == (size, discard)
    if count is None:
        assert _modifier(placed, 'rarity_filter')['chance'] == 5
        assert not [m for m in placed['placement'] if m['type'] == 'minecraft:count']
    else:
        assert _modifier(placed, 'count')['count'] == count
    assert height['type'] == 'minecraft:uniform'
    assert (height['min_inclusive'], height['max_inclusive']) == ({'absolute': bottom}, {'absolute': top})
    assert placed['placement'][-1] == {'type': 'minecraft:biome'}


def test_rift_pirelite_ore_lava_is_kept_beside_lava_or_magma() -> None:
    """Test the second pirelite placement: the same feature, 6 a chunk, kept only near lava or magma."""
    placed = _read('worldgen/placed_feature/pirelite_ore_lava.json')
    near = json.dumps(_modifier(placed, 'block_predicate_filter')['predicate'])

    assert placed['feature'] == 'paradox:pirelite_ore'
    assert _modifier(placed, 'count')['count'] == 6
    assert 'minecraft:lava' in near
    assert 'minecraft:magma_block' in near
    assert 'paradox:pirelite_ore_lava' in _features('the_rift')
    assert 'paradox:pirelite_ore_lava' in _features('primary_cave')


def test_rift_abyslite_also_replaces_tuff() -> None:
    """Test abyslite alone also replaces tuff, the Primary Cave's rock below about y -250 (no ore tag holds it)."""
    for ore in _ORES:
        blocks = [target['target'].get('block') for target in _read(f'worldgen/feature/{ore}_ore.json')['targets']]
        assert ('minecraft:tuff' in blocks) == (ore == 'abyslite'), ore


def test_rift_abyslite_only_in_primary_cave() -> None:
    """Test abyslite is listed only in the Primary Cave, and the other three ores in both biomes."""
    assert 'paradox:abyslite_ore' in _features('primary_cave')
    assert 'paradox:abyslite_ore' not in _features('the_rift')
    for ore in ('eatherite', 'pirelite', 'paralite'):
        assert f'paradox:{ore}_ore' in _features('the_rift'), ore
        assert f'paradox:{ore}_ore' in _features('primary_cave'), ore


# Vanilla 26.3 placed features the Rift's biomes would list whose heights are anchored to the world's bottom
# (above_bottom, in misode/mcmeta 26.3-data-json): at the Rift's -416 floor they would sink 352 blocks.
_BOTTOM_ANCHORED = {
    # placed feature: the vanilla configured feature it places
    'ore_gravel': 'ore_gravel',
    'ore_tuff': 'ore_tuff',
    'ore_iron_small': 'ore_iron_small',
    'ore_redstone': 'ore_redstone',
    'ore_redstone_lower': 'ore_redstone',
    'ore_diamond': 'ore_diamond_small',
    'ore_diamond_large': 'ore_diamond_large',
    'ore_diamond_buried': 'ore_diamond_buried',
    'ore_lapis_buried': 'ore_lapis_buried',
}


def test_rift_features_keep_overworld_y_bands() -> None:
    """Test no listed placed feature is bottom-anchored: the pack's own use absolute y, and no vanilla one that is."""
    listed = set(_features('the_rift')) | set(_features('primary_cave'))

    assert not any('above_bottom' in path.read_text(encoding='utf-8') for path in _json_files())
    assert not {f'minecraft:{name}' for name in _BOTTOM_ANCHORED} & listed
    assert {f'paradox:{name}' for name in _BOTTOM_ANCHORED} <= listed
    for name, configured in _BOTTOM_ANCHORED.items():
        assert _read(f'worldgen/placed_feature/{name}.json')['feature'] == f'minecraft:{configured}', name


def test_rift_shared_features_keep_one_order() -> None:
    """Test the features any two biomes list come in the same order in each step (no feature-order cycle)."""
    biomes = ('the_rift', 'the_rift_west', 'primary_cave', *_RING, *_OCEANS)
    features = [_read(f'worldgen/biome/{biome}.json')['features'] for biome in biomes]
    for one, other in itertools.combinations(features, 2):
        for step_one, step_other in zip(one, other, strict=True):
            shared = set(step_one) & set(step_other)
            assert [f for f in step_one if f in shared] == [f for f in step_other if f in shared]


def test_rift_surface_feature_rarity() -> None:
    """Test fire mud is about one chunk in 2, and a warped clump one in 3, both on the Rift's surface."""
    fire_mud = _read('worldgen/placed_feature/fire_mud.json')
    warped_clump = _read('worldgen/placed_feature/warped_clump.json')

    assert _modifier(fire_mud, 'rarity_filter')['chance'] == 2
    assert _modifier(warped_clump, 'rarity_filter')['chance'] == 3
    assert {'paradox:fire_mud', 'paradox:warped_clump'} <= set(_features('the_rift'))


def test_rift_fire_mud_is_mud_round_a_magma_core() -> None:
    """Test the fire-mud feature lays a disk of mud, radius 2-4, then sets a magma core into it."""
    feature = _read('worldgen/feature/fire_mud.json')
    mud, core = (step['feature'] for step in feature['features'])

    assert feature['type'] == 'minecraft:sequence'
    assert mud['type'] == 'minecraft:disk'
    assert mud['state_provider'] == {'id': 'minecraft:mud'}
    assert (mud['radius']['min_inclusive'], mud['radius']['max_inclusive']) == (2, 4)
    assert core['state_provider'] == {'id': 'minecraft:magma_block'}


def test_rift_warped_clump_plants_only_on_nylium() -> None:
    """Test the clump's ground mixes nylium into wart, and its roots and sprouts are kept to the nylium."""
    feature = _read('worldgen/feature/warped_clump.json')
    ground = json.dumps(feature['ground_state'])
    vegetation = json.dumps(feature['vegetation_feature'])

    assert feature['type'] == 'minecraft:vegetation_patch'
    assert 'minecraft:warped_nylium' in ground
    assert 'minecraft:warped_wart_block' in ground
    assert 'minecraft:warped_roots' in vegetation
    assert 'minecraft:nether_sprouts' in vegetation
    assert '"blocks": "minecraft:warped_nylium"' in vegetation


def test_rift_ancient_ruin_loot_is_the_ancient_city_s() -> None:
    """Test the ruin's chest table is one pool drawing the vanilla ancient-city table."""
    table = _read('loot_table/chests/ancient_ruin.json')

    assert table['type'] == 'minecraft:chest'
    assert len(table['pools']) == 1
    assert table['pools'][0]['entries'] == [{'type': 'minecraft:loot_table', 'value': 'minecraft:chests/ancient_city'}]


_SURFACE = ('the_rift', 'the_rift_west')


def test_rift_biome_colours() -> None:
    """Test the Rift's red grass, cyan leaves, purple east sky, reddish orange ooze, and the Primary Cave's teal fog."""
    east = _read('worldgen/biome/the_rift.json')
    primary_cave = _read('worldgen/biome/primary_cave.json')

    assert east['effects'] == {'foliage_color': '#7fe6e6', 'grass_color': '#b8323c', 'water_color': '#e2542a'}
    assert east['attributes']['minecraft:visual/sky_color'] == '#5b2a86'
    assert east['attributes']['minecraft:visual/fog_color'] == '#7a3a6e'
    assert east['attributes']['minecraft:visual/water_fog_color'] == '#8a2f16'
    assert primary_cave['attributes']['minecraft:visual/fog_color'] == '#0f2a2e'
    assert 'crimson_spore' in json.dumps(east['attributes']['minecraft:visual/ambient_particles'])
    assert 'warped_spore' in json.dumps(primary_cave['attributes']['minecraft:visual/ambient_particles'])


def test_rift_west_biome_is_the_east_in_yellow_orange() -> None:
    """Test the west biome is the east's twin with a yellow-orange sky and fog, and the same ooze."""
    east, west = (_read(f'worldgen/biome/{b}.json') for b in _SURFACE)

    assert west['effects'] == {'foliage_color': '#7fe6e6', 'grass_color': '#b8323c', 'water_color': '#e2542a'}
    assert west['attributes']['minecraft:visual/sky_color'] == '#e8a030'
    assert west['attributes']['minecraft:visual/fog_color'] == '#f0b868'
    for key in ('features', 'carvers', 'temperature', 'downfall', 'has_precipitation'):
        assert west[key] == east[key], key
    for key in (
        'minecraft:visual/ambient_particles',
        'minecraft:visual/water_fog_color',
        'minecraft:gameplay/natural_mob_spawns',
    ):
        assert west['attributes'][key] == east['attributes'][key], key


def test_rift_surface_biomes_spawn_nothing() -> None:
    """Test no surface biome lists a spawn; the Primary Cave keeps its own."""
    for biome in (*_SURFACE, *_RING, *_OCEANS):
        spawns = _read(f'worldgen/biome/{biome}.json')['attributes']['minecraft:gameplay/natural_mob_spawns']
        assert spawns['argument']['spawns_by_category'] == {}, biome


def test_snowlands_is_stored_only() -> None:
    """Test the dimension never generates the Snowlands: only the Mobs plugin's repaint stores it in a chunk."""
    assert (_DATA / 'worldgen/biome/snowlands.json').is_file()
    assert 'paradox:snowlands' not in _strings(_read('dimension/rift.json'))


def test_snowlands_is_dry_and_warm() -> None:
    """Test it never rains or freezes there: no vanilla snow layer or ice may cover the paradox snow (D8 A)."""
    snowlands = _read('worldgen/biome/snowlands.json')

    assert snowlands['has_precipitation'] is False
    assert snowlands['temperature'] == 0.8


def test_snowlands_spawns_nothing_and_has_no_features() -> None:
    """Test the biome adds no spawn and no feature: the Mobs plugin places its trees and spawns its mobs."""
    snowlands = _read('worldgen/biome/snowlands.json')
    spawns = snowlands['attributes']['minecraft:gameplay/natural_mob_spawns']

    assert spawns == {'argument': {'spawn_costs': {}, 'spawns_by_category': {}}, 'modifier': 'overlay'}
    assert snowlands['features'] == [[]] * 11


def test_snowlands_colours() -> None:
    """Test the pale lavender sky, lavender fog, pale purple water and drifting snowflakes."""
    snowlands = _read('worldgen/biome/snowlands.json')

    assert snowlands['effects'] == {'foliage_color': '#7fe6e6', 'grass_color': '#b8323c', 'water_color': '#a48fd8'}
    assert snowlands['attributes']['minecraft:visual/sky_color'] == '#c6b8ec'
    assert snowlands['attributes']['minecraft:visual/fog_color'] == '#d9cdf2'
    particles = snowlands['attributes']['minecraft:visual/ambient_particles']['argument']
    assert particles == [{'particle': {'type': 'minecraft:snowflake'}, 'probability': 0.01}]


def test_pastel_estate_is_stored_only() -> None:
    """Test the dimension never generates the Pastel Estate: only the Mobs plugin's pass stores it in a chunk."""
    assert (_DATA / 'worldgen/biome/pastel_estate.json').is_file()
    assert 'paradox:pastel_estate' not in _strings(_read('dimension/rift.json'))


def test_pastel_estate_is_dry_and_warm() -> None:
    """Test it never rains or freezes there: no snow layer or ice may cover the grass and the bushes."""
    estate = _read('worldgen/biome/pastel_estate.json')

    assert estate['has_precipitation'] is False
    assert estate['temperature'] == 0.8


def test_pastel_estate_spawns_nothing_and_has_no_features() -> None:
    """Test the biome adds no spawn and no feature: the Mobs plugin places its trees and spawns its mobs."""
    estate = _read('worldgen/biome/pastel_estate.json')
    spawns = estate['attributes']['minecraft:gameplay/natural_mob_spawns']

    assert spawns == {'argument': {'spawn_costs': {}, 'spawns_by_category': {}}, 'modifier': 'overlay'}
    assert estate['features'] == [[]] * 11


def test_pastel_estate_colours() -> None:
    """Test the pastel green grass, lime leaves, pale blue sky, pink fog and mint water, and that nothing drifts."""
    estate = _read('worldgen/biome/pastel_estate.json')

    assert estate['effects'] == {'foliage_color': '#a4ec5e', 'grass_color': '#b9f2a0', 'water_color': '#a8dcd8'}
    assert estate['attributes']['minecraft:visual/sky_color'] == '#cfe6ff'
    assert estate['attributes']['minecraft:visual/fog_color'] == '#f6e4f2'
    assert 'minecraft:visual/ambient_particles' not in estate['attributes']


def test_sunshine_plateau_is_stored_only() -> None:
    """Test the dimension never generates the Sunshine Plateau: only the Mobs plugin's pass stores it in a chunk."""
    assert (_DATA / 'worldgen/biome/sunshine_plateau.json').is_file()
    assert 'paradox:sunshine_plateau' not in _strings(_read('dimension/rift.json'))


def test_sunshine_plateau_is_dry_and_warm() -> None:
    """Test it never rains or freezes there: no snow layer may cover the tables of the hills."""
    plateau = _read('worldgen/biome/sunshine_plateau.json')

    assert plateau['has_precipitation'] is False
    assert plateau['temperature'] == 0.8


def test_sunshine_plateau_spawns_nothing_and_has_no_features() -> None:
    """Test the biome adds no spawn, carver or feature: the Mobs plugin raises its hills and spawns its mobs."""
    plateau = _read('worldgen/biome/sunshine_plateau.json')
    spawns = plateau['attributes']['minecraft:gameplay/natural_mob_spawns']

    assert spawns == {'argument': {'spawn_costs': {}, 'spawns_by_category': {}}, 'modifier': 'overlay'}
    assert plateau['features'] == [[]] * 11
    assert plateau['carvers'] == []


def test_sunshine_plateau_colours() -> None:
    """Test the yellow grass and leaves, pale yellow sky and fog and light blue water, and that nothing drifts."""
    plateau = _read('worldgen/biome/sunshine_plateau.json')

    assert plateau['effects'] == {'foliage_color': '#ffd93b', 'grass_color': '#ffd93b', 'water_color': '#6fd0d8'}
    assert plateau['attributes']['minecraft:visual/sky_color'] == '#ffe98a'
    assert plateau['attributes']['minecraft:visual/fog_color'] == '#fff3c0'
    assert 'minecraft:visual/ambient_particles' not in plateau['attributes']


def test_the_sanctuary_is_stored_only() -> None:
    """Test the Alluring Sanctuary is never generated, only stored by the Mobs pass, and adds no rain, spawn or feature."""
    sanctuary = _read('worldgen/biome/alluring_sanctuary.json')
    spawns = sanctuary['attributes']['minecraft:gameplay/natural_mob_spawns']

    assert 'paradox:alluring_sanctuary' not in _strings(_read('dimension/rift.json'))
    assert sanctuary['has_precipitation'] is False
    assert spawns == {'argument': {'spawn_costs': {}, 'spawns_by_category': {}}, 'modifier': 'overlay'}
    assert sanctuary['features'] == [[]] * 11
    assert sanctuary['effects'] == {'foliage_color': '#8a4a86', 'grass_color': '#f78cc6', 'water_color': '#4fe0d0'}
    assert sanctuary['attributes']['minecraft:visual/sky_color'] == '#e3d3ff'
    assert sanctuary['attributes']['minecraft:visual/fog_color'] == '#ffe3ee'


def test_the_shores_of_oblivion_are_stored_only() -> None:
    """Test the Shores of Oblivion are never generated, only stored by the Mobs pass, and add no rain, spawn or feature."""
    shores = _read('worldgen/biome/shores_of_oblivion.json')
    spawns = shores['attributes']['minecraft:gameplay/natural_mob_spawns']

    assert 'paradox:shores_of_oblivion' not in _strings(_read('dimension/rift.json'))
    assert shores['has_precipitation'] is False
    assert spawns == {'argument': {'spawn_costs': {}, 'spawns_by_category': {}}, 'modifier': 'overlay'}
    assert shores['features'] == [[]] * 11


def test_the_shores_keep_the_ooze_of_the_rift() -> None:
    """Test the ooze, its fog, the spores and the plants' tints are the plain Rift's; the sky and fog are between its two halves."""
    shores = _read('worldgen/biome/shores_of_oblivion.json')
    halves = [_read(f'worldgen/biome/{biome}.json') for biome in ('the_rift', 'the_rift_west')]

    assert shores['effects'] == halves[0]['effects']
    for key in ('minecraft:visual/water_fog_color', 'minecraft:visual/ambient_particles'):
        assert shores['attributes'][key] == halves[0]['attributes'][key], key
    for key in ('minecraft:visual/sky_color', 'minecraft:visual/fog_color'):
        ours, east, west = (
            [int(biome['attributes'][key][i : i + 2], 16) for i in (1, 3, 5)] for biome in (shores, *halves)
        )
        assert all(abs(2 * o - e - w) <= 1 for o, e, w in zip(ours, east, west, strict=True)), key


def test_the_duality_plains_are_stored_only() -> None:
    """Test the Duality Plains are never generated, only stored by the Mobs pass, and add no rain, spawn or feature."""
    plains = _read('worldgen/biome/duality_plains.json')
    spawns = plains['attributes']['minecraft:gameplay/natural_mob_spawns']

    assert 'paradox:duality_plains' not in _strings(_read('dimension/rift.json'))
    assert plains['has_precipitation'] is False
    assert spawns == {'argument': {'spawn_costs': {}, 'spawns_by_category': {}}, 'modifier': 'overlay'}
    assert plains['features'] == [[]] * 11


def test_the_duality_plains_colours() -> None:
    """Test a soft violet sky and fog and purple leaves, over the plain Rift's ooze, red grass and spores."""
    plains = _read('worldgen/biome/duality_plains.json')
    east = _read('worldgen/biome/the_rift.json')

    assert plains['effects'] == {**east['effects'], 'foliage_color': '#9a4fd0'}
    assert plains['effects']['water_color'] == east['effects']['water_color']
    for key in ('minecraft:visual/water_fog_color', 'minecraft:visual/ambient_particles'):
        assert plains['attributes'][key] == east['attributes'][key], key
    assert plains['attributes']['minecraft:visual/sky_color'] == '#9c86d6'
    assert plains['attributes']['minecraft:visual/fog_color'] == '#c5b3e8'


def test_the_riftlands_are_stored_only() -> None:
    """Test the Riftlands are never generated, only stored by the Mobs pass, and add no rain, spawn or feature."""
    lands = _read('worldgen/biome/riftlands.json')
    spawns = lands['attributes']['minecraft:gameplay/natural_mob_spawns']

    assert 'paradox:riftlands' not in _strings(_read('dimension/rift.json'))
    assert lands['has_precipitation'] is False
    assert spawns == {'argument': {'spawn_costs': {}, 'spawns_by_category': {}}, 'modifier': 'overlay'}
    assert lands['features'] == [[]] * 11


def test_the_riftlands_colours() -> None:
    """Test a warm evening sky and fog and red leaves, over the plain Rift's ooze, red grass and spores."""
    lands = _read('worldgen/biome/riftlands.json')
    east = _read('worldgen/biome/the_rift.json')

    assert lands['effects'] == {**east['effects'], 'foliage_color': '#b8323c'}
    assert lands['effects']['water_color'] == east['effects']['water_color']
    for key in ('minecraft:visual/water_fog_color', 'minecraft:visual/ambient_particles'):
        assert lands['attributes'][key] == east['attributes'][key], key
    assert lands['attributes']['minecraft:visual/sky_color'] == '#e8a27c'
    assert lands['attributes']['minecraft:visual/fog_color'] == '#f0c9a8'


def test_the_rift_moon_never_changes() -> None:
    """Test the Rift's moon timeline holds one phase, the new moon, whose picture the mobs pack paints red."""
    timeline = _read('timeline/red_moon.json')

    assert (timeline['clock'], timeline['period_ticks']) == ('minecraft:overworld', 192000)
    assert 'minecraft:gameplay/surface_slime_spawn_chance' in timeline['tracks']
    assert timeline['tracks']['minecraft:visual/moon_phase'] == {'keyframes': [{'ticks': 0, 'value': 'new_moon'}]}


def test_in_rift_is_vanillas_list_but_the_moon() -> None:
    """Test the dimension type's timeline tag is vanilla's in_overworld with the red moon for minecraft:moon."""
    namespace, name = _read('dimension_type/rift.json')['timelines'].removeprefix('#').split(':')

    assert namespace == 'paradox'
    assert _read(f'tags/timeline/{name}.json') == {
        'values': ['#minecraft:universal', 'minecraft:day', 'paradox:red_moon', 'minecraft:early_game']
    }


def test_rift_primary_cave_spawns_only_the_maniers_carrier() -> None:
    """Test the Primary Cave's monsters are zombies only: the Mobs plugin turns each into a Manier (D7 A)."""
    spawns = _read('worldgen/biome/primary_cave.json')['attributes']['minecraft:gameplay/natural_mob_spawns']
    by_cat = spawns['argument']['spawns_by_category']
    assert by_cat['monster'] == [
        {
            'count': {'max_inclusive': 2, 'min_inclusive': 1, 'type': 'minecraft:uniform'},
            'type': 'minecraft:zombie',
            'weight': 100,
        }
    ]
    assert by_cat['ambient'] == [{'count': 8, 'type': 'minecraft:bat', 'weight': 10}]
    assert spawns['argument']['spawn_costs'] == {'minecraft:zombie': {'charge': 0.7, 'energy_budget': 0.4}}
    assert spawns['modifier'] == 'overlay'


# The bigger Rift (minecraft docs/superpowers/plans/2026-12-26-paradox-rift-ring.md): the old land is blocks -1008 to
# 1007 on both axes, and everything the pack adds lies past it.
_OLD_LOW, _OLD_HIGH = -1008, 1007
_CLIMATE = ('temperature', 'humidity', 'continentalness', 'depth', 'erosion', 'weirdness')
_ROUTER_FIELDS = ('temperature', 'vegetation', 'continents', 'erosion', 'ridges')
# Vanilla's height of the land before hills: below -0.605 the ring's sea is an ocean of ours. One value for each side.
_OFFSET = 'minecraft:overworld/offset'
_LAND, _SEA = 0.0, -1.0
_NOISE = 'paradox:ring_p1'
_OPERATORS: dict[str, Callable[[float, float], float]] = {
    'minecraft:add': lambda a, b: a + b,
    'minecraft:sub': lambda a, b: a - b,
    'minecraft:mul': lambda a, b: a * b,
    'minecraft:div': lambda a, b: a / b,
    'minecraft:min': min,
    'minecraft:max': max,
}


def _gradient(function: dict[str, Any], at: int) -> float:
    """A clamped minecraft:gradient at a coordinate on its axis."""
    start, end = function['from_coordinate'], function['to_coordinate']
    share = min(1.0, max(0.0, (at - start) / (end - start)))
    return function['from_value'] + share * (function['to_value'] - function['from_value'])


@cache
def _ring_function(name: str) -> Any:
    """A density function of the pack, or a channel of its router; read once, as the tests ask for thousands of columns."""
    if name in _ROUTER_FIELDS:
        return _read('worldgen/noise_settings/rift.json')['noise_router'][name]
    return _read(f'worldgen/density_function/{name.removeprefix("paradox:")}.json')


def _density(function: Any, x: int, z: int, noises: dict[str, float]) -> float:
    """One of the ring's density functions at block x, 64, z, each noise a constant; an unknown type is a KeyError."""
    while isinstance(function, str):
        function = noises[function] if function == _OFFSET else _ring_function(function)
    if isinstance(function, int | float):
        value = float(function)
    elif function['type'] == 'minecraft:gradient':
        value = _gradient(function, {'x': x, 'z': z}[function['axis']])
    elif function['type'] == 'minecraft:distance_to_point':
        assert (function['metric'], function['point']) == ('chebyshev', [0, 0, 0])
        value = max(abs(x), abs(z), 64)
    elif function['type'] == 'minecraft:noise':
        assert function['y_scale'] == 0
        value = noises[function['noise']]
    elif function['type'] == 'minecraft:clamp':
        value = min(function['max'], max(function['min'], _density(function['input'], x, z, noises)))
    else:
        left, right = (_density(function[side], x, z, noises) for side in ('left', 'right'))
        value = _OPERATORS[function['type']](left, right)
    return value


def _ring(x: int, z: int, ring: float, edge: float, offset: float = _LAND) -> tuple[float, float, float]:
    """The router's temperature, vegetation and erosion at a column: above 0 is the desert, the jungle, the wastes."""
    noises = {_NOISE: ring, 'paradox:ring_edge': edge, _OFFSET: offset}
    desert, jungle, wastes = (_density(field, x, z, noises) for field in ('temperature', 'vegetation', 'erosion'))
    return desert, jungle, wastes


def _ocean(x: int, z: int, offset: float, edge: float = 0.0) -> float:
    """The router's ridges at a column: below 0 is Aquaria, above 0 the Glacier Ocean, 0 is neither."""
    return _density('ridges', x, z, {'paradox:ring_edge': edge, _OFFSET: offset})


def _castle() -> tuple[int, int, int, int]:
    """The square kept free for the castle, a copy of the Mobs plugin's: x0, z0, x1, z1, both ends inside."""
    lines = (_RIFT.directory / 'CASTLE_SQUARE').read_text(encoding='utf-8').splitlines()
    (line,) = [line for line in lines if line and not line.startswith('#')]
    x0, z0, x1, z1 = map(int, line.split('\t'))
    return x0, z0, x1, z1


def _whole(value: float) -> int:
    """A climate value as the server compares it: a 32-bit float in whole ten-thousandths, cut toward 0."""
    (single,) = struct.unpack('f', struct.pack('f', value))
    (product,) = struct.unpack('f', struct.pack('f', single * 10000.0))
    return int(product)


def _box(span: float | list[float]) -> tuple[int, int]:
    """A climate range in whole ten-thousandths; one number is a point."""
    low, high = span if isinstance(span, list) else (span, span)
    return _whole(low), _whole(high)


@cache
def _boxes() -> list[tuple[str, dict[str, tuple[int, int]]]]:
    """Every biome of the dimension with its climate box, in whole ten-thousandths."""
    biomes = _read('dimension/rift.json')['generator']['biome_source']['biomes']
    return [(entry['biome'], {axis: _box(entry['parameters'][axis]) for axis in _CLIMATE}) for entry in biomes]


def _biomes_at(point: dict[str, int]) -> list[str]:
    """Every biome of the dimension whose climate box holds a point, given in whole ten-thousandths."""
    return [
        biome for biome, box in _boxes() if all(box[axis][0] <= value <= box[axis][1] for axis, value in point.items())
    ]


def test_ring_biomes_tile_the_climate() -> None:
    """Test one biome alone holds every point, at an edge too: on a point of two boxes the server keeps its last answer."""
    edges = {axis: (-20000, -1, 0, 1, 2, 20000) for axis in ('temperature', 'humidity', 'erosion')}
    values = {
        'continentalness': (-20000, -1, 1, 20000),
        'depth': (-20000, 0, 7000, 9000, 20000),
        'weirdness': (-20000, -2, -1, 0, 1, 2, 20000),
    }
    values |= edges
    for point in itertools.product(*values.values()):
        climate = dict(zip(values, point, strict=True))
        # Two areas at once, or an area in an ocean, never come out of the ring's functions, and no box holds them.
        areas = sum(climate[axis] > 0 for axis in edges) + (climate['weirdness'] != 0)
        two = climate['depth'] < 8000 and areas > 1
        assert len(_biomes_at(climate)) == (0 if two else 1), climate
    biomes = _read('dimension/rift.json')['generator']['biome_source']['biomes']
    assert {entry['parameters']['offset'] for entry in biomes} == {0.0}


@pytest.mark.parametrize(
    ('biome', 'climate'),
    [
        ('the_rift', (-1.0, -1.0, -1.0, 0.0, -1.0, 0.0)),
        ('the_rift_west', (-1.0, -1.0, 1.0, 0.0, -1.0, 0.0)),
        ('magma_desert', (1.0, -1.0, 1.0, 0.0, -1.0, 0.0)),
        ('magma_desert', (1.0, -1.0, -1.0, 0.0, -1.0, 0.0)),
        ('duality_jungle', (-1.0, 1.0, 1.0, 0.0, -1.0, 0.0)),
        ('duality_jungle', (-1.0, 1.0, -1.0, 0.0, -1.0, 0.0)),
        ('paradox_wastes', (-1.0, -1.0, 1.0, 0.0, 1.0, 0.0)),
        ('paradox_wastes', (-1.0, -1.0, -1.0, 0.0, 1.0, 0.0)),
        ('primary_cave', (1.0, -1.0, 1.0, 1.0, -1.0, 0.0)),
        ('primary_cave', (-1.0, 1.0, -1.0, 1.0, -1.0, 0.0)),
        ('primary_cave', (-1.0, -1.0, -1.0, 1.0, 1.0, 0.0)),
        ('aquaria', (-1.0, -1.0, 1.0, 0.0, -1.0, -1.0)),
        ('aquaria', (-1.0, -1.0, -1.0, 0.0, -1.0, -1.0)),
        ('glacier_ocean', (-1.0, -1.0, 1.0, 0.0, -1.0, 1.0)),
        ('glacier_ocean', (-1.0, -1.0, -1.0, 0.0, -1.0, 1.0)),
        ('primary_cave', (-1.0, -1.0, 1.0, 1.0, -1.0, -1.0)),
        ('primary_cave', (-1.0, -1.0, 1.0, 1.0, -1.0, 1.0)),
    ],
)
def test_ring_channels_name_their_biome(biome: str, climate: tuple[float, ...]) -> None:
    """Test which biome temperature, humidity, continentalness, depth, erosion and weirdness choose."""
    assert _biomes_at(dict(zip(_CLIMATE, map(_whole, climate), strict=True))) == [f'paradox:{biome}']


def test_ring_replaces_only_five_channels() -> None:
    """Test terrain, caves, water and veins stay vanilla's: the router's five unused channels alone are the pack's."""
    settings = _read('worldgen/noise_settings/rift.json')
    router = settings.pop('noise_router')

    assert {field: router.pop(field) for field in _ROUTER_FIELDS} == {
        'temperature': 'paradox:ring_desert',
        'vegetation': 'paradox:ring_jungle',
        'continents': 'paradox:ring_west',
        'erosion': 'paradox:ring_wastes',
        'ridges': 'paradox:ring_ocean',
    }
    kept = ('chunk_surface_level', 'depth', 'final_density')
    assert router == {field: f'minecraft:overworld/{field}' for field in kept}
    assert settings['noise'] == {'min_y': -416, 'height': 736}
    assert (settings['default_block'], settings['default_fluid']) == ('minecraft:stone', 'minecraft:water')
    assert settings.pop('material_rule') == 'paradox:rift'
    assert not [value for value in _strings(settings) if value.startswith('paradox:')]
    channels = {key for target in settings['spawn_target'] for key in target}
    assert all(key.startswith('minecraft:overworld/') for key in channels)


def test_aquifers_still_ask_vanillas_erosion() -> None:
    """Test the rule that keeps water out of the deep dark names vanilla's erosion, not the router's field."""
    settings = _read('worldgen/noise_settings/rift.json')

    assert 'minecraft:overworld/erosion' in _strings(settings['aquifers']['exclusion'])
    assert not [value for value in _strings(settings['aquifers']) if value.startswith('paradox:')]


def test_ring_leaves_the_old_land_and_the_belt_alone() -> None:
    """Test no block of the old land's edge, nor of the 64 past it, can be a new biome, whatever the noises say."""
    for along in range(_OLD_LOW - 64, _OLD_HIGH + 65):
        for across in (_OLD_LOW - 64, _OLD_LOW, _OLD_HIGH, _OLD_HIGH + 64):
            for ring in (-1.0, 0.0, 1.0):
                assert max(_ring(along, across, ring, -1.0)) < 0, (along, across)
                assert max(_ring(across, along, ring, -1.0)) < 0, (across, along)
            assert _ocean(along, across, _SEA, -1.0) == 0 == _ocean(across, along, _SEA, -1.0), (along, across)
    for x, z, ring, edge in itertools.product((-1008, -500, 0, 1007), (-1008, 3, 1007), (-1, 0, 1), (-5, -1, 0, 1, 5)):
        assert max(_ring(x, z, ring, edge)) < 0, (x, z, ring, edge)
        assert _ocean(x, z, _SEA, edge) == 0, (x, z, edge)


def test_ring_starts_within_200_blocks() -> None:
    """Test the plain belt is 64 blocks wide at its narrowest and 200 at its widest, on all four sides."""
    x0, z0, x1, z1 = _castle()
    at = next(v for v in (0, 500, -500) if not (x0 - 40 < v < x1 + 40 or z0 - 40 < v < z1 + 40))
    for edge, last in ((-1.0, 65), (-9.0, 65), (1.0, 200), (9.0, 200)):
        high, low = _OLD_HIGH + last, _OLD_LOW - last + 1
        for x, z in ((high, at), (at, high), (low, at), (at, low)):
            assert max(max(_ring(x, z, ring, edge)) for ring in (-1.0, 0.1, 1.0)) < 0, (x, z, edge)
            assert _ocean(x, z, _SEA, edge) == 0, (x, z, edge)
        for x, z in ((high + 1, at), (at, high + 1), (low - 1, at), (at, low - 1)):
            assert _ring(x, z, 1.0, edge)[0] > 0, (x, z, edge)
            assert _ring(x, z, -1.0, edge)[1] > 0, (x, z, edge)
            assert _ring(x, z, 0.1, edge)[2] > 0, (x, z, edge)
            assert _ocean(x, z, _SEA, edge) != 0, (x, z, edge)


def _bands(x: int, z: int) -> dict[int, list[int]]:
    """Which thousandths of the ring's noise, -1.5 to 1.5, make each area at a column: 0 desert, 1 jungle, 2 wastes."""
    bands: dict[int, list[int]] = {0: [], 1: [], 2: []}
    for step in range(-1500, 1501):
        areas = [index for index, value in enumerate(_ring(x, z, step / 1000, 0.0)) if value > 0]
        assert len(areas) <= 1, (x, z, step)
        if areas:
            bands[areas[0]].append(step)
    return bands


def test_ring_is_never_two_at_once() -> None:
    """Test one noise decides all three areas, at least 0.05 of it plain Rift between two, everywhere past the belt."""
    for x, z in ((1300, 0), (-1499, 1499), (0, -1220), (1009, 1300)):
        desert, jungle, wastes = _bands(x, z).values()
        assert min(desert) - max(wastes) >= 50, (x, z)
        assert min(wastes) - max(jungle) >= 50, (x, z)
        for edge in (-1.0, 0.0, 1.0):
            assert max(map(abs, _ring(x, z, 1.5, edge))) <= 1


def test_ring_wastes_is_the_middle_band() -> None:
    """Test the wastes are one unbroken band of the noise, between the jungle's low values and the desert's high ones."""
    desert, jungle, wastes = _bands(1300, 0).values()

    assert max(jungle) < min(wastes) < max(wastes) < min(desert)
    assert wastes == list(range(min(wastes), max(wastes) + 1))
    assert (min(jungle), max(desert)) == (-1500, 1500)


def test_ring_thresholds_keep_their_order() -> None:
    """Test the four numbers that set the areas' shares keep 0.05 of the noise between two areas, whatever their signs."""
    desert, jungle, wastes = (
        _read(f'worldgen/density_function/ring_{name}.json')['input']['right']
        for name in ('desert', 'jungle', 'wastes')
    )
    a, b = desert['right']['right'], jungle['right']['right']
    low, high = wastes['right']['left']['right'], wastes['right']['right']['left']

    assert (desert['left'], jungle['left'], wastes['left']) == (8.0, -8.0, 8.0)
    assert high + 0.05 <= a
    assert low + 0.05 <= b
    assert -low < high


def test_ring_shares_are_the_computed_ones() -> None:
    """Test the four numbers are those the ring's map was computed with, about 13 % for each area with this pattern."""
    desert, jungle, wastes = (
        _read(f'worldgen/density_function/ring_{name}.json')['input']['right']['right']
        for name in ('desert', 'jungle', 'wastes')
    )

    assert (desert['right'], jungle['right']) == (0.386, 0.036)
    assert (wastes['left']['right'], wastes['right']['left']) == (-0.059, 0.286)
    noises = {
        value for path in _json_files() for value in _strings(_read(str(path.relative_to(_DATA)))) if '_p1' in value
    }
    assert noises == {_NOISE}


def test_ring_oceans_ask_vanillas_offset() -> None:
    """Test an ocean begins where vanilla's own height function falls below -0.605, and that the pack replaces no vanilla file."""
    sea = _read('worldgen/density_function/ring_sea.json')

    assert _OFFSET in _strings(sea)
    for offset, ocean in ((0.5, False), (-0.6, False), (-0.605, False), (-0.61, True), (-2.0, True)):
        assert (_density(sea, 0, 0, {_OFFSET: offset}) > 0) is ocean, offset
        assert (_ocean(1300, 0, offset) != 0) is ocean, offset
    assert not (_RIFT.files_dir / 'data' / 'minecraft').exists()


def test_ring_ocean_side() -> None:
    """Test the line x = z parts the oceans: Aquaria south-west of it, the Glacier Ocean north-east, neither on it."""
    for x, z in ((-1300, 0), (0, 1300), (1236, 1300), (-1300, -1236)):
        assert _ocean(x, z, _SEA) == -1, (x, z)
    for x, z in ((1300, 0), (0, -1300), (1300, 1236), (-1236, -1300)):
        assert _ocean(x, z, _SEA) == 1, (x, z)
    for at in (-1400, 1400):
        assert _ocean(at, at, _SEA) == 0, at


def test_ring_land_ends_where_the_ocean_begins() -> None:
    """Test no column is ever in an ocean and an area at once, on any side of the shore and whatever the noise says."""
    for x, z in ((1300, 0), (0, 1300), (-1499, 1200), (1300, 1300)):
        for offset, ring in itertools.product(
            (-2.0, -0.61, -0.6051, -0.605, -0.6049, -0.5, 0.3), (-1.0, -0.5, 0.1, 0.5, 1.0)
        ):
            areas = [_whole(value) for value in _ring(x, z, ring, 0.0, offset)]
            assert not (max(areas) > 0 and _whole(_ocean(x, z, offset)) != 0), (x, z, offset, ring)
            if offset < -0.605:
                assert max(areas) <= 0, (x, z, offset, ring)
        assert max(_ring(x, z, 1.0, 0.0, -0.5)) > 0, (x, z)


def test_ring_west_splits_at_zero() -> None:
    """Test the Rift's own biome takes the west's sky up to x -4 and the east's from x 0 (a biome cell is 4 blocks)."""
    for x in range(-1500, 1500, 4):
        west = _density('paradox:ring_west', x, 0, {})
        assert (west > 0) == (x < 0), x
        assert west != 0, x


def test_castle_square_is_the_plugins() -> None:
    """Test the castle's square is 160 a side and whole chunks, and the function keeps it and 16 blocks round it free."""
    x0, z0, x1, z1 = _castle()

    assert (x1 - x0 + 1, z1 - z0 + 1) == (160, 160)
    assert (x0 % 16, z0 % 16) == (0, 0)
    free = [
        (x, z)
        for x in range(x0 - 40, x1 + 41)
        for z in range(z0 - 40, z1 + 41)
        if _density('paradox:ring_castle', x, z, {}) < 0
    ]
    assert (free[0], free[-1], len(free)) == ((x0 - 16, z0 - 16), (x1 + 16, z1 + 16), 192 * 192)
    for x, z, ring in itertools.product(range(x0 - 16, x1 + 17, 8), range(z0 - 16, z1 + 17, 8), (-1.0, 0.0, 1.0)):
        assert max(_ring(x, z, ring, -1.0)) < 0, (x, z)
        assert _ocean(x, z, _SEA, -1.0) == 0, (x, z)


def test_ring_noises_are_in_the_26_3_form() -> None:
    """Test the ring's noises name a base octave, not the first_octave of older guides, which 26.3 does not load."""
    ring, edge = (_read(f'worldgen/noise/{name}.json') for name in ('ring_p1', 'ring_edge'))

    assert (ring['base_octave'], ring['octave_count']) == (-10, 2)
    assert (edge['base_octave'], edge.get('octave_count', 1)) == (-7, 1)
    for noise in (ring, edge):
        assert set(noise) <= {'base_amplitude', 'base_octave', 'octave_count'}
        assert 0.9 < noise['base_amplitude'] < 1
    assert {path.stem for path in (_DATA / 'worldgen/noise').glob('ring*.json')} == {'ring_p1', 'ring_edge'}


def test_ring_biomes_keep_the_rifts_ores() -> None:
    """Test every new biome lists the Rift's own ore step, item by item, and nothing in any step but that and the plants'."""
    ores = _read('worldgen/biome/the_rift.json')['features'][6]
    for biome in (*_RING, *_OCEANS):
        features = _read(f'worldgen/biome/{biome}.json')['features']
        plants = 4 if biome == 'glacier_ocean' else 9
        assert features[6] == ores, biome
        assert len(features) == 11
        assert not [step for index, step in enumerate(features) if step and index not in {6, plants}], biome


def test_ring_biomes_grow_their_own_plants_alone() -> None:
    """Test the desert has no plant, tree or fire mud, and the jungle its own trees."""
    assert _read('worldgen/biome/magma_desert.json')['features'][9] == []
    assert _read('worldgen/biome/duality_jungle.json')['features'][9] == ['paradox:duality_trees']


def test_oceans_hold_their_own_feature_alone() -> None:
    """Test Aquaria grows sea grass and the Glacier Ocean ice spikes, each as its one feature beside the ores."""
    assert _read('worldgen/biome/aquaria.json')['features'][9] == ['paradox:paradox_sea_grass']
    assert _read('worldgen/biome/glacier_ocean.json')['features'][4] == ['paradox:paradox_ice_spike']


def test_oceans_do_not_freeze() -> None:
    """Test no sea of ours is cold enough to turn to ice, which a biome does below 0.15."""
    for biome in _OCEANS:
        assert _read(f'worldgen/biome/{biome}.json')['temperature'] >= 0.15, biome


_GROUND = ['paradox:fire_mud', 'paradox:warped_clump']


def test_wastes_ground_is_the_rifts() -> None:
    """Test the wastes' ground is the plain Rift's: no surface rule of their own, its fire mud and warped clumps, no tree."""
    plants = _read('worldgen/biome/paradox_wastes.json')['features'][9]

    assert 'paradox:paradox_wastes' not in _strings(_read('worldgen/material_rule/rift.json'))
    assert plants == [*_GROUND, 'paradox:paradox_leaf', 'paradox:glasher_foliage']
    assert _read('worldgen/biome/the_rift.json')['features'][9][:2] == _GROUND


def test_wastes_plants_are_the_plugins_states() -> None:
    """Test the leaf is a mixed iron trapdoor turned four ways and the foliage a disarmed, powered wire, and no others."""
    leaf, foliage = (_read(f'worldgen/feature/{name}.json') for name in ('paradox_leaf', 'glasher_foliage'))
    entries = leaf['to_place']['entries']
    placed = [_state_string(entry['data']) for entry in entries]

    assert (leaf['type'], foliage['type']) == ('minecraft:simple_block', 'minecraft:simple_block')
    assert leaf['to_place']['type'] == 'minecraft:weighted'
    assert {entry['weight'] for entry in entries} == {1}
    assert len(placed) == 4
    plants = _ring_plants()
    assert plants['paradox_leaf'] == set(placed)
    assert plants['glasher_foliage'] == {_state_string(foliage['to_place'])}
    assert set(plants) == {'paradox_leaf', 'glasher_foliage', 'paradox_sea_grass'}
    half = 'half=top,open=false,powered=true,waterlogged=false'
    assert set(placed) == {f'minecraft:iron_trapdoor[facing={f},{half}]' for f in ('east', 'north', 'south', 'west')}
    wire = 'attached=false,disarmed=true,east=false,north=false,powered=true,south=false,west=false'
    assert _state_string(foliage['to_place']) == f'minecraft:tripwire[{wire}]'


@pytest.mark.parametrize('name', ['paradox_leaf', 'paradox_leaf_rare', 'glasher_foliage'])
def test_plants_stand_on_grass_in_air(name: str) -> None:
    """Test each plant asks for air, with grass below: never on a treetop, water, sand, fire mud or a warped clump."""
    placed = _read(f'worldgen/placed_feature/{name}.json')

    assert placed['feature'] == f'paradox:{name.removesuffix("_rare")}'
    assert [m['type'] for m in placed['placement'][-3:]] == [
        'minecraft:heightmap',
        'minecraft:biome',
        'minecraft:block_predicate_filter',
    ]
    assert _modifier(placed, 'heightmap')['heightmap'] == 'WORLD_SURFACE_WG'
    assert _modifier(placed, 'block_predicate_filter')['predicate'] == {
        'type': 'minecraft:all_of',
        'predicates': [
            {'type': 'minecraft:matching_block_tag', 'tag': 'minecraft:air'},
            {'type': 'minecraft:matching_blocks', 'blocks': 'minecraft:grass_block', 'offset': [0, -1, 0]},
        ],
    }


def test_plants_grow_as_often_as_planned() -> None:
    """Test 4 leaves a chunk in the wastes and one in 3 chunks beside them, and one patch of foliage in every chunk."""
    leaf, rare, foliage = (
        _read(f'worldgen/placed_feature/{name}.json')['placement'][:-3]
        for name in ('paradox_leaf', 'paradox_leaf_rare', 'glasher_foliage')
    )
    sideways, level = ({'type': 'minecraft:trapezoid', 'min': -n, 'max': n, 'plateau': 0} for n in (5, 0))

    assert leaf == [{'type': 'minecraft:count', 'count': 4}, {'type': 'minecraft:in_square'}]
    assert rare == [{'type': 'minecraft:rarity_filter', 'chance': 3}, {'type': 'minecraft:in_square'}]
    assert foliage == [
        {'type': 'minecraft:in_square'},
        {'type': 'minecraft:count', 'count': 16},
        {'type': 'minecraft:offset', 'x': sideways, 'y': level, 'z': sideways},
    ]


def test_the_rift_gains_only_the_rare_leaf_at_its_end() -> None:
    """Test the plain Rift keeps its plants in their order, with the rare leaf after them, east and west."""
    kept = [*_GROUND, 'minecraft:trees_plains', 'paradox:sparse_dark_oak', 'minecraft:patch_grass_plain']
    for biome in _SURFACE:
        assert _read(f'worldgen/biome/{biome}.json')['features'][9] == [*kept, 'paradox:paradox_leaf_rare'], biome


def test_desert_and_jungle_have_no_leaf() -> None:
    """Test neither of the wastes' plants grows in the desert, the jungle, the Snowlands or the Primary Cave."""
    for biome in ('magma_desert', 'duality_jungle', 'snowlands', 'primary_cave'):
        assert not [f for f in _features(biome) if 'paradox_leaf' in f or 'glasher' in f], biome


# Water, and the fog seen from inside it. Daxton named Aquaria's purple ooze; the shades are ours.
_OOZE = ('#e2542a', '#8a2f16')
_PURPLE_OOZE = ('#8a3fd0', '#3d1766')
# Icy light blue, Daxton's answer (q3287d5c2, minecraft/ideas#59); the shades are ours.
_GLACIER_WATER = ('#8fdcf5', '#3f8fb8')


@pytest.mark.parametrize(
    ('biome', 'sky', 'fog', 'water', 'particles'),
    [
        ('magma_desert', '#c8562a', '#e08a4a', _OOZE, ('minecraft:ash', 0.01)),
        ('duality_jungle', '#6a5fa8', '#b9b4cf', _OOZE, ('minecraft:white_ash', 0.005)),
        ('paradox_wastes', '#7d8a86', '#aab5a4', _OOZE, ('minecraft:mycelium', 0.004)),
        ('aquaria', '#3f8fb0', '#8fc4d0', _PURPLE_OOZE, None),
        ('glacier_ocean', '#b9a8e8', '#dcd2f5', _GLACIER_WATER, ('minecraft:snowflake', 0.005)),
    ],
)
def test_ring_colours(
    biome: str, sky: str, fog: str, water: tuple[str, str], particles: tuple[str, float] | None
) -> None:
    """Test each biome's sky, fog, water and particles, and the Rift's own grass, leaves and weather."""
    the_rift = _read('worldgen/biome/the_rift.json')
    ring = _read(f'worldgen/biome/{biome}.json')
    attributes = ring['attributes']

    assert attributes['minecraft:visual/sky_color'] == sky
    assert attributes['minecraft:visual/fog_color'] == fog
    assert attributes['minecraft:visual/water_fog_color'] == water[1]
    if particles is None:
        assert 'minecraft:visual/ambient_particles' not in attributes
    else:
        assert attributes['minecraft:visual/ambient_particles'] == {
            'argument': [{'particle': {'type': particles[0]}, 'probability': particles[1]}],
            'modifier': 'append',
        }
    assert ring['effects'] == {**the_rift['effects'], 'water_color': water[0]}
    for key in ('temperature', 'downfall', 'has_precipitation'):
        assert ring[key] == the_rift[key], key


def test_ring_water_is_the_rifts() -> None:
    """Test a river keeps its color across a biome's edge: the water of the new land is the Rift's (the oceans have their own)."""
    the_rift = _read('worldgen/biome/the_rift.json')
    for biome in _RING:
        ring = _read(f'worldgen/biome/{biome}.json')
        assert ring['effects']['water_color'] == the_rift['effects']['water_color'], biome
        water_fog = 'minecraft:visual/water_fog_color'
        assert ring['attributes'][water_fog] == the_rift['attributes'][water_fog], biome
