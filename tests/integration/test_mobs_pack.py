"""Tests pinning the shipped mobs pack.

The pack is its files alone, with no vanilla source to download, and every mob's models and items resolve to files that
exist. Its files under ``assets/minecraft/`` are the items atlas, which only names the client's own illager and pig
textures, and the blockstate of each borrowed block (and of the tripwire, whose disarmed state draws the Spike Trap),
which only names the client's own block models and the pack's own; and the orange carpet's model, name and texture, drawn
as the paradox snow mat.
"""

import itertools
import json
import re

import pytest
from PIL import Image

from minecraft_packs.config import load_pack
from tests.helpers import REPO_ROOT

_MOBS = load_pack(REPO_ROOT / 'packs' / 'mobs')
_ASSETS = _MOBS.files_dir / 'assets'
_ITEMS = (
    'jello',
    'harmonizer_tentacle',
    'cooked_harmonizer_tentacle',
    'tropical_slime',
    'orb_of_dominance',
    'ancient_callings',
    'cutlass',
    'peg_leg',
    'crocofang_tooth',
    'throwing_knife',
    'coconut',
    'redstone_golem_head',
    'redstone_golem_head_glow',
    'wicked_geomancers_necklace',
    'banana',
    'illager_crown',
    'anemone_membrane',
    'cooked_anemone_membrane',
    'geode',
    'geode_spear',
    'ancient_staff',
    'crab_claw',
    'illadator_crown',
    'spike_trap',
    'urchin_spikes',
    'primary_catalyst',
    'totem_of_paradox',
    'abyslite_ingot',
    'eatherite_ingot',
    'paralite_ingot',
    'pirelite_ingot',
    'raw_abyslite',
    'raw_eatherite',
    'raw_paralite',
    'raw_pirelite',
    'rift_upgrade_template',
    'abyslite_axe',
    'abyslite_boots',
    'abyslite_chestplate',
    'abyslite_helmet',
    'abyslite_hoe',
    'abyslite_leggings',
    'abyslite_pickaxe',
    'abyslite_shovel',
    'abyslite_sword',
    'eatherite_axe',
    'eatherite_boots',
    'eatherite_chestplate',
    'eatherite_helmet',
    'eatherite_hoe',
    'eatherite_leggings',
    'eatherite_pickaxe',
    'eatherite_shovel',
    'eatherite_sword',
    'paralite_axe',
    'paralite_boots',
    'paralite_chestplate',
    'paralite_helmet',
    'paralite_hoe',
    'paralite_leggings',
    'paralite_pickaxe',
    'paralite_shovel',
    'paralite_sword',
    'pirelite_axe',
    'pirelite_boots',
    'pirelite_chestplate',
    'pirelite_helmet',
    'pirelite_hoe',
    'pirelite_leggings',
    'pirelite_pickaxe',
    'pirelite_shovel',
    'pirelite_sword',
    'junk_axe',
    'sand_dust',
    'paradox_pickaxe',
    'paradox_prism',
    'paradox_prism_shard',
    'blubby_berry',
    'endersent_scrap',
    'endersent_shard',
    'heart_of_ender',
    'paradox_shard',
    'restart_shard',
    'voice_template_level_1',
    'nebula_crown',
    'nebula_crown_fragment',
    'nebula_fist',
    'nebula_shard',
    'paragoo_prism',
    'paragoo_sword',
    'cooked_paradox_polar_bear_hide',
    'paradox_polar_bear_hide',
    'ender_bomb',
    'ender_fragment',
    'ender_pickaxe',
    'heart_of_monstrosity',
    'paradox_skull',
    'totem_of_ender',
    'pastel_beacon',
    'pastel_green_bush',
    'pastel_green_leaf_litter',
    'pastel_membrane',
    'pastel_purple_bush',
    'pastel_red_bush',
    'pastel_red_leaf_litter',
    'scoava_jelly',
    'scoavar_slice',
    'scoaver_chestplate',
    'scoaver_projectile',
    'fairy_wand',
    'fairy_wing',
    'magmatic_dust',
    'arch_pillager_wand',
    'blorb_membrane',
    'cooked_blorb_membrane',
    'purpleheart_bush',
    'sun_pitcher',
    'moon_flower',
    'paranoo_flower',
    'alluring_sugar_cane',
    'alluring_sugar',
    'bucket_of_ooze',
    'bucket_of_purple_ooze',
    'cooked_prieft_fish',
    'glasher_foliage',
    'paradox_leaf',
    'paradox_sea_grass',
    'paradox_sea_weed',
    'raw_prieft_fish',
    'glowing_eel_skin',
    'enchanted_crystal',
    'gravity_pearl',
    'raw_bronze',
    'smilter_claw',
    'cooked_octopus_tentacle',
    'cooked_quacker_hide',
    'octopus_tentacle',
    'quacker_armor',
    'quacker_hide',
    'soul_heart',
    'tnt_stick',
    'bushmet_horn',
    'hobo_feather',
    'potion_of_ramming',
)
_MODELS = (
    'blob',
    'sifter',
    'harmonizer',
    'twisted_harmonizer',
    'soul_zombie',
    'soul_husk',
    'soul_drowned',
    'soul_skeleton',
    'soul_stray',
    'soul_creeper',
    'soul_spider',
    'soul_zombie_villager',
    'sculk_sniffer',
    'jellyfish',
    'tropical_fish_slime',
    'tuff_golem',
    'bear',
    'piston_golem',
    'enchanter',
    'summoner',
    'arch_illager',
    'hopping_pig',
    'pirate_1',
    'pirate_2',
    'pirate_3',
    'pirate_4',
    'pirate_5',
    'pirate_captain',
    'geomancer',
    'infernoillager',
    'simphtomer',
    'crocofang',
    'goblin',
    'charged_redstone_golem',
    'redstone_golem',
    'archevoker',
    'miner',
    'iceologer',
    'magger',
    'wicked_magger',
    'wielder',
    'wicked_geomancer',
    'echo_shard_golem',
    'invader',
    'lapis_golem',
    'monkey',
    'anemone_blue',
    'anemone_pink',
    'anemone_red',
    'anemone_yellow',
    'burned',
    'crystallized',
    'frilled_anemone',
    'crab_blue',
    'crab_green',
    'crab_red',
    'illadator',
    'illadator_sword',
    'mallard_duck',
    'scorched',
    'sea_urchin',
    'built_box_elder_bug',
    'built_halibut',
    'built_squog',
    'paradox_seeker',
    'hunter',
    'sulter',
    'archer',
    'built_cinnabar_cube',
    'built_hopper',
    'built_poisonous_slime',
    'prime_illusioner',
    'built_sarmoo',
    'manier',
    'built_burner',
    'built_ender_crawler',
    'built_endergraw',
    'blub',
    'dark_dip_blub',
    'dip_blub',
    'crystallized_enderman',
    'endersent',
    'built_arcnoze',
    'built_cyclopethic',
    'corrupted',
    'duality_paracock',
    'nebula',
    'paracock',
    'paradox',
    'licker',
    'paradox_polar_bear',
    'adventurer',
    'corrupted_skeleton',
    'ender_jellopeeth',
    'enderknight',
    'monstrosity_of_ender',
    'paradox_golem',
    'paradox_skeleton',
    'paradox_zombie',
    'pastel_skeleton',
    'pastel_zombie',
    'scoava',
    'scoava_sentinel',
    'scoavar',
    'scoavar_sentinel',
    'scoaver',
    'scoaver_sentinel',
    'fairy',
    'golden_allay',
    'wisp',
    'arch_pillager',
    'blorb',
    'dawn_corruptor',
    'varner',
    'flowered_turtle',
    'sugar_fly',
    'croaky',
    'duality_monkey',
    'dust_devil',
    'ice_mite',
    'prieft_fish',
    'sting_eel',
    'endersling',
    'smilter',
    'octopus',
    'quacker',
    'soulmitter',
    'adventurer_antlers',
    'adventurer_mask',
    'exploder',
    'riftshale_golem',
    'bruger',
    'bushmet',
    'hobo',
    'shadow_waling',
    'waling',
)
# Uploaded models are whatever files sit in built-mobs/ (uploads come and go through a web page), never a fixed list.
_UPLOADS = tuple(sorted(path.stem for path in (REPO_ROOT / 'built-mobs').glob('upl_*.bbmodel')))
_BLOCKS = (
    'moldy_oak_planks',
    'fertilized_sand',
    'palm_log',
    'palm_planks',
    'palm_slab',
    'abyslite_ore',
    'eatherite_ore',
    'paralite_ore',
    'pirelite_ore',
    'fire_mud',
    'paradox_moss',
    'warped_moss',
    'rift_basalt',
    'rift_gravel',
    'rift_marble',
    'rift_slate',
    'rift_soil',
    'rift_stone',
    'rift_tuff',
    'blubby_berry_bush',
    'blubby_berry_bush_bare',
    'paradox_shard_block',
    'item_box',
    'parsalock',
    'voice_box',
    'black_willow_leaves',
    'black_willow_log',
    'black_willow_log_x',
    'black_willow_log_z',
    'black_willow_planks',
    'black_willow_wood',
    'paradox_snow_block',
    'stripped_black_willow_log',
    'stripped_black_willow_log_x',
    'stripped_black_willow_log_z',
    'stripped_black_willow_wood',
    'paradox_block',
    'limeclover_log_x',
    'limeclover_log_z',
    'purpleheart_log_x',
    'purpleheart_log_z',
    'stripped_purpleheart_log_x',
    'stripped_purpleheart_log_z',
    'duality_oak_log_x',
    'duality_oak_log_z',
    'rift_sand',
)
_BORROWED = {
    'moldy_oak_planks': 'mushroom_stem',
    'palm_log': 'brown_mushroom_block',
    'fertilized_sand': 'red_mushroom_block',
}
# The borrowed slab (mobs 11): the slab's id, its full block's id and the vanilla slab borrowed whole, every state ours.
_SLABS = {'palm_slab': ('palm_planks', 'petrified_oak_slab')}
_FULL_OF = {full: slab for slab, (full, _) in _SLABS.items()}
# The borrowed tripwire state (mobs 25): vanilla's tripwire, its disarmed variants drawn as the Spike Trap, open or shut.
_TRIPWIRE = ('tripwire', ('spike_trap', 'spike_trap_shut'))
# A borrowed block drawn as a column: its end texture (mobs 11's palm log, ringed ends; mobs 37's Voice Box, its
# speaker top; mobs 47's two upright willow logs).
_COLUMNS = {
    'palm_log': 'palm_log_top',
    'voice_box': 'voice_box_top',
    'black_willow_log': 'black_willow_log_top',
    'stripped_black_willow_log': 'stripped_black_willow_log_top',
}
# A borrowed block drawn with its own top and bottom (mobs 37's Item Box, a crate with a slot on top).
_BOTTOM_TOP = ('item_box',)
_FACES = ('north', 'east', 'south', 'west', 'up', 'down')
# The Paradox Rift's ores (0.29.0): each a mushroom-block state the rift data pack places, one a line of its ORE_STATES,
# in this order; the base's blockstate draws it as the ore alone.
_ORE_NAMES = ('eatherite_ore', 'pirelite_ore', 'paralite_ore', 'abyslite_ore')
_ORE_LINE = re.compile(r'^minecraft:([a-z_]+)\[([a-z=,]+)\]$')


def _ore_states() -> dict[str, tuple[str, dict[str, str]]]:
    """Each Rift ore's base block and its six face values, from the rift pack's ORE_STATES."""
    lines = (REPO_ROOT / 'packs' / 'rift' / 'ORE_STATES').read_text().split()
    ores = {}
    for name, line in zip(_ORE_NAMES, lines, strict=True):
        found = _ORE_LINE.match(line)
        assert found, line
        ores[name] = (found[1], dict(pair.split('=') for pair in found[2].split(',')))
    return ores


_ORES = _ore_states()
# The Rift's surface blocks (0.38.0): three more brown-mushroom-block states, in the blockstate's order after the ores.
# The rift data pack names vanilla blocks; the Mobs plugin's console repaint places these states, so they are pinned here.
_SURFACE = {
    'paradox_moss': {
        'down': 'true',
        'east': 'false',
        'north': 'false',
        'south': 'false',
        'up': 'true',
        'west': 'false',
    },
    'fire_mud': {'down': 'true', 'east': 'true', 'north': 'false', 'south': 'false', 'up': 'true', 'west': 'false'},
    'warped_moss': {'down': 'true', 'east': 'false', 'north': 'false', 'south': 'false', 'up': 'true', 'west': 'true'},
}


def _faces(*on: str) -> dict[str, str]:
    """A six-face map with only ``on`` set to ``'true'``."""
    return {face: 'true' if face in on else 'false' for face in _FACES}


# The Rift's rock (0.39.0): seven more brown states, after the surface's in the blockstate's order. The rift data pack
# names vanilla rock; the offline swap (minecraft rift_swap.py) places these states, so they are pinned here (D7 A).
_ROCK = {
    'rift_stone': _faces('down', 'north', 'up'),
    'rift_slate': _faces('down', 'south', 'up'),
    'rift_tuff': _faces('down', 'east'),
    'rift_basalt': _faces('down', 'north'),
    'rift_marble': _faces('down', 'south'),
    'rift_soil': _faces('down', 'west'),
    'rift_gravel': _faces('east'),
}
# The blubby berry bush (0.40.0, mobs batch 34): two more brown states, after the rock's in the blockstate's order. The
# Mobs plugin's forest populator places them in new chunks only, so they are pinned here.
_BUSH = {
    'blubby_berry_bush': _faces('north'),
    'blubby_berry_bush_bare': _faces('south'),
}
# The Paradox Shard Block (0.42.0, mobs batch 36): one more brown state, after the bush's in the blockstate's order. The
# Mobs plugin places it when a player places the item, so it is pinned here.
_SHARD = {'paradox_shard_block': _faces('west')}
# The Voice Box batch (0.43.0, mobs batch 37): three more brown states, after the shard block's. The plugin places
# each when a player places its item, so they are pinned here.
_VOICE_BOX = {
    'voice_box': _faces('south', 'west'),
    'item_box': _faces('east', 'west'),
    'parsalock': _faces('north', 'south'),
}
# The Snowlands (0.52.0, mobs batch 47): eleven more brown states, after the Voice Box batch's. The Mobs plugin's console
# pass and its players place them, so they are pinned here. A log has one state an axis; the two woods have one.
_SNOWLANDS = {
    'paradox_snow_block': _faces('east', 'north'),
    'black_willow_log_x': _faces('east', 'south'),
    'black_willow_log': _faces('north', 'west'),
    'black_willow_log_z': _faces('down', 'east', 'north'),
    'stripped_black_willow_log_x': _faces('down', 'east', 'south'),
    'stripped_black_willow_log': _faces('down', 'east', 'west'),
    'stripped_black_willow_log_z': _faces('down', 'north', 'south'),
    'black_willow_wood': _faces('down', 'north', 'west'),
    'stripped_black_willow_wood': _faces('down', 'south', 'west'),
    'black_willow_planks': _faces('east', 'up', 'west'),
    'black_willow_leaves': _faces('north', 'south', 'up'),
}
# The Paradox Block (0.53.0, mobs batch 50): one more brown state, after the Snowlands'. Players and the hamlet's golem use
# it, so it is pinned here. The rift sand (mobs batch 55) after it.
_PARADOX = {'paradox_block': _faces('north', 'south', 'west'), 'rift_sand': _faces('east', 'north', 'south')}
# A Snowlands log lying along x or z: its upright log, whose two textures it wears.
_LYING_LOGS = {f'{log}_{axis}': log for log in ('black_willow_log', 'stripped_black_willow_log') for axis in ('x', 'z')}
# The vanilla files the pack replaces outside a borrowed block: the orange carpet is the paradox snow mat, everywhere
# (0.52.0), three ages of the standing mangrove propagule are the Pastel Estate's bushes, seven dry corals are the Alluring
# Sanctuary's plants, and the new moon's picture is its red moon.
_RESKIN = (
    'minecraft/lang/en_us.json',
    'minecraft/models/block/orange_carpet.json',
    'minecraft/textures/block/paradox_snow_mat.png',
    'minecraft/blockstates/mangrove_propagule.json',
    'minecraft/blockstates/tube_coral.json',
    'minecraft/blockstates/fire_coral.json',
    'minecraft/blockstates/fire_coral_fan.json',
    'minecraft/blockstates/brain_coral.json',
    'minecraft/blockstates/brain_coral_fan.json',
    'minecraft/blockstates/bubble_coral.json',
    'minecraft/blockstates/horn_coral.json',
    'minecraft/textures/environment/celestial/moon/new_moon.png',
    'minecraft/textures/mob_effect/luck.png',
    'minecraft/textures/mob_effect/unluck.png',
)
# The Alluring Sanctuary's plants: the dry coral each is drawn as, and its block model. A wet one is still vanilla's.
_CORALS = {
    'tube_coral': 'purpleheart_bush',
    'fire_coral': 'sun_pitcher',
    'fire_coral_fan': 'sun_pitcher_bud',
    'brain_coral': 'moon_flower',
    'brain_coral_fan': 'moon_flower_bud',
    'bubble_coral': 'paranoo_flower',
    'horn_coral': 'alluring_sugar_cane',
}
# The Pastel Estate's bushes: a standing mangrove propagule of each of these ages.
_BUSHES = {'1': 'pastel_green_bush', '2': 'pastel_red_bush', '3': 'pastel_purple_bush'}
# The spawn groups the Mobs jar knows (BuiltRules in JudoChinX/minecraft): a version 1 spec may name only the first eight.
_GROUPS_V1 = ('forest', 'plains', 'desert', 'snowy', 'ocean', 'caves', 'nether', 'end')
_GROUPS = (*_GROUPS_V1, 'rift', 'pastel_estate', 'glacier', 'alluring_sanctuary')
_SPECS = tuple(sorted(path.stem for path in (REPO_ROOT / 'built-mobs').glob('built_*.json')))
# A door's facings, each a quarter turn on from east, as vanilla's door blockstates rotate them.
_FACINGS = ('east', 'south', 'west', 'north')
_HALVES = {'lower': 'bottom', 'upper': 'top'}
# The block sets: whole families of blocks that are data in JudoChinX/minecraft (blocksets/*.json). sync_to_packs.py writes
# this file beside the pack: each borrowed state's base and faces, and the vanilla block each shaped piece borrows whole.
# A sign is two vanilla blocks (`walls` has the one on a wall), its board is a picture of the pack's own under the name the
# client looks for (`textures`), and its editing screen reads its name from the language file (`lang`).
_SETS_FILE = REPO_ROOT / 'packs' / 'mobs' / 'blocksets.json'
_SETS = json.loads(_SETS_FILE.read_text()) if _SETS_FILE.is_file() else {}
_SETS = {'states': {}, 'pieces': {}, 'walls': {}, 'lang': {}, 'textures': []} | _SETS
_LYING_LOGS |= {row: row[:-2] for row in _SETS['states'] if row.endswith(('_log_x', '_log_z'))}
_REFERENCE = re.compile(r'^(bettermodel|mobs):([a-z0-9_/]+)$')
_ATLAS = _ASSETS / 'minecraft' / 'atlases' / 'items.json'
_VANILLA_TEXTURE = re.compile(r'^minecraft:entity/(illager|pig)/[a-z0-9_]+$')


def test_mobs_is_a_resource_pack_for_26_3() -> None:
    """Test the pack is a resource pack declaring format 97, as the enchanter does."""
    assert _MOBS.kind == 'resource'
    assert (_MOBS.min_format, _MOBS.max_format) == (97, 97)


def test_mobs_recolours_nothing() -> None:
    """Test the pack takes nothing from the client jar: no Illusioner recolour, so the build downloads nothing for it.

    The files it may hold under ``assets/minecraft/`` are the items atlas, each borrowed block's blockstate and the
    tripwire's, JSON naming vanilla textures and block models, and the vanilla files listed in ``_RESKIN``: the paradox snow
    mat's model, name and PNG, the propagule's and the seven corals' blockstates, the new moon's picture and two effects' icons. A block set
    adds its pieces' blockstates, their names and, for its signs, its boards. Every PNG among them is original art.
    """
    assert _MOBS.vanilla is None
    assert not _MOBS.textures
    assert _MOBS.preview is None
    shipped = sorted(
        path.relative_to(_ASSETS).as_posix() for path in (_ASSETS / 'minecraft').rglob('*') if path.is_file()
    )
    allowed = ['minecraft/atlases/items.json'] + [f'minecraft/blockstates/{base}.json' for base in _BORROWED.values()]
    allowed += [f'minecraft/blockstates/{base}.json' for _, base in _SLABS.values()]
    allowed.append(f'minecraft/blockstates/{_TRIPWIRE[0]}.json')
    allowed += _RESKIN
    allowed.append('minecraft/blockstates/iron_trapdoor.json')
    allowed += [f'minecraft/blockstates/{vanilla}.json' for vanilla in [*_SETS['pieces'].values(), *_SETS['walls']]]
    allowed += _SETS['textures']
    assert shipped == sorted(allowed)
    lang = json.loads((_ASSETS / 'minecraft' / 'lang' / 'en_us.json').read_text())
    effects = {'effect.minecraft.luck': 'Ramming', 'effect.minecraft.unluck': 'Air Drown'}
    assert lang == {'block.minecraft.orange_carpet': 'Paradox Snow Mat'} | effects | _SETS['lang']


def test_atlas_only_maps_illager_and_pig_textures_onto_the_packs_own_sprites() -> None:
    """Test the items atlas only puts the client's own illager and pig textures under the pack's own sprite names.

    Each source is a ``minecraft:single`` from ``minecraft:entity/illager/*`` or ``minecraft:entity/pig/*`` onto a
    ``bettermodel:`` or ``mobs:`` sprite whose original stand-in PNG the pack ships, so a client that ignores the atlas
    still has a texture to show.
    """
    atlas = json.loads(_ATLAS.read_text())
    assert list(atlas) == ['sources']
    assert atlas['sources']
    sprites = []
    for source in atlas['sources']:
        assert set(source) == {'type', 'resource', 'sprite'}
        assert source['type'] == 'minecraft:single'
        assert _VANILLA_TEXTURE.fullmatch(source['resource'])
        match = _REFERENCE.match(source['sprite'])
        assert match
        namespace, rest = match.groups()
        assert (_ASSETS / namespace / 'textures' / f'{rest}.png').is_file()
        sprites.append(source['sprite'])
    assert len(set(sprites)) == len(sprites)


def test_icon_is_a_square_png() -> None:
    """Test the pack ships its own icon, since without a [preview] none is generated."""
    with Image.open(_MOBS.files_dir / 'pack.png') as icon:
        assert icon.format == 'PNG'
        assert icon.size == (128, 128)


@pytest.mark.parametrize('item', _ITEMS)
def test_item_definition_resolves(item: str) -> None:
    """Test each item definition names a model drawn with the item's own texture, which exists.

    Most items are flat (`layer0`); the Tropical Slime is a cube whose faces use `texture`.
    """
    definition = json.loads((_ASSETS / 'mobs' / 'items' / f'{item}.json').read_text())
    assert definition['model']['model'] == f'mobs:item/{item}'
    model = json.loads((_ASSETS / 'mobs' / 'models' / 'item' / f'{item}.json').read_text())
    assert f'mobs:item/{item}' in model['textures'].values()
    assert (_ASSETS / 'mobs' / 'textures' / 'item' / f'{item}.png').read_bytes().startswith(b'\x89PNG')


@pytest.mark.parametrize('block', _BLOCKS)
def test_block_item_resolves(block: str) -> None:
    """Test each borrowed block's item names its block model, which draws the block's own texture, which exists.

    Most are a ``cube_all``; the palm log is a ``cube_column`` with ringed ends, and the palm slab vanilla's ``slab``
    on the palm planks' texture, the paradox moss a ``cube_bottom_top`` over vanilla's dirt, the Voice Box a column
    and the Item Box a ``cube_bottom_top`` of its own.
    """
    definition = json.loads((_ASSETS / 'mobs' / 'items' / f'{block}.json').read_text())
    assert definition['model']['model'] == f'mobs:block/{block}'
    model = json.loads((_ASSETS / 'mobs' / 'models' / 'block' / f'{block}.json').read_text())
    texture = block
    if block in _COLUMNS:
        assert model['parent'] == 'minecraft:block/cube_column'
        assert model['textures'] == {'end': f'mobs:block/{_COLUMNS[block]}', 'side': f'mobs:block/{block}'}
        assert (_ASSETS / 'mobs' / 'textures' / 'block' / f'{_COLUMNS[block]}.png').read_bytes().startswith(b'\x89PNG')
    elif block in _LYING_LOGS:
        texture = _LYING_LOGS[block]
        assert model['parent'] == 'minecraft:block/cube_column_horizontal'
        assert model['textures'] == {'end': f'mobs:block/{texture}_top', 'side': f'mobs:block/{texture}'}
        assert (_ASSETS / 'mobs' / 'textures' / 'block' / f'{texture}_top.png').read_bytes().startswith(b'\x89PNG')
    elif block in _SLABS:
        texture = _SLABS[block][0]
        assert model['parent'] == 'minecraft:block/slab'
        assert model['textures'] == dict.fromkeys(('bottom', 'side', 'top'), f'mobs:block/{texture}')
    elif block in _BOTTOM_TOP:
        assert model['parent'] == 'minecraft:block/cube_bottom_top'
        assert model['textures'] == {
            'top': f'mobs:block/{block}_top',
            'side': f'mobs:block/{block}',
            'bottom': f'mobs:block/{block}_bottom',
        }
        for face in ('top', 'bottom'):
            assert (_ASSETS / 'mobs' / 'textures' / 'block' / f'{block}_{face}.png').read_bytes().startswith(b'\x89PNG')
    elif block == 'paradox_moss':
        assert model['parent'] == 'minecraft:block/cube_bottom_top'
        assert model['textures'] == {
            'top': 'mobs:block/paradox_moss_top',
            'side': 'mobs:block/paradox_moss_side',
            'bottom': 'minecraft:block/dirt',
        }
        texture = 'paradox_moss_top'
        assert (_ASSETS / 'mobs' / 'textures' / 'block' / 'paradox_moss_side.png').read_bytes().startswith(b'\x89PNG')
    else:
        assert model['parent'] == 'minecraft:block/cube_all'
        assert model['textures'] == {'all': f'mobs:block/{block}'}
    assert (_ASSETS / 'mobs' / 'textures' / 'block' / f'{texture}.png').read_bytes().startswith(b'\x89PNG')


def _matches(when: dict, state: dict) -> bool:
    """Whether a multipart ``when`` holds for a state: every key equal, or any branch of an ``OR``."""
    if 'OR' in when:
        return any(_matches(branch, state) for branch in when['OR'])
    return all(state[key] == value for key, value in when.items())


def _state_key(faces: dict[str, str]) -> tuple[str, ...]:
    """A state's six face values in ``_FACES`` order."""
    return tuple(faces[face] for face in _FACES)


def test_ore_states_are_on_the_borrowed_bases() -> None:
    """Test each Rift ore sits on a borrowed base and differs from the all-faces-off state."""
    assert set(_ORES) == {block for block in _BLOCKS if block.endswith('_ore')}
    for base, faces in _ORES.values():
        assert base in _BORROWED.values()
        assert set(faces) == set(_FACES)
        assert 'true' in faces.values()


@pytest.mark.parametrize('block', sorted(_BORROWED))
def test_borrowed_blockstate_draws_the_block_only_in_its_state(block: str) -> None:
    """Test a huge-mushroom block's blockstate draws the block when all six faces are off, and vanilla's in the others.

    Its parts name only vanilla's own models for that block, the pack's own block and any Rift ore on that base, and
    those come after vanilla's parts. A Rift ore's state draws that ore alone (0.29.0).
    """
    base = _BORROWED[block]
    blockstate = json.loads((_ASSETS / 'minecraft' / 'blockstates' / f'{base}.json').read_text())
    parts = blockstate['multipart']
    ours = f'mobs:block/{block}'
    ores = {_state_key(faces): f'mobs:block/{ore}' for ore, (on, faces) in _ORES.items() if on == base}
    if base == 'brown_mushroom_block':
        ores |= {
            _state_key(faces): f'mobs:block/{name}'
            for name, faces in {**_SURFACE, **_ROCK, **_BUSH, **_SHARD, **_VOICE_BOX, **_SNOWLANDS, **_PARADOX}.items()
        }
    ores |= {
        _state_key(state['faces']): f'mobs:block/{row}'
        for row, state in _SETS['states'].items()
        if state['base'] == base
    }
    vanilla = {f'minecraft:block/{base}', 'minecraft:block/mushroom_block_inside'}
    assert {part['apply']['model'] for part in parts} == vanilla | {ours} | set(ores.values())
    assert [part['apply']['model'] for part in parts[-1 - len(ores) :]] == [ours, *ores.values()]
    for values in itertools.product(('true', 'false'), repeat=len(_FACES)):
        state = dict(zip(_FACES, values))
        drawn = [part['apply']['model'] for part in parts if _matches(part.get('when', {}), state)]
        if all(value == 'false' for value in values):
            assert drawn == [ours]
        elif _state_key(state) in ores:
            assert drawn == [ores[_state_key(state)]]
        else:
            assert drawn
            assert ours not in drawn
            assert set(drawn) <= vanilla


@pytest.mark.parametrize('slab', sorted(_SLABS))
def test_borrowed_slab_draws_every_state_as_ours(slab: str) -> None:
    """Test the borrowed slab's blockstate draws its three states on the pack's own models.

    They are the slab, its top half, and the full block for the double.
    """
    full, base = _SLABS[slab]
    blockstate = json.loads((_ASSETS / 'minecraft' / 'blockstates' / f'{base}.json').read_text())
    assert blockstate == {
        'variants': {
            'type=bottom': {'model': f'mobs:block/{slab}'},
            'type=double': {'model': f'mobs:block/{full}'},
            'type=top': {'model': f'mobs:block/{slab}_top'},
        }
    }
    top = json.loads((_ASSETS / 'mobs' / 'models' / 'block' / f'{slab}_top.json').read_text())
    assert top['parent'] == 'minecraft:block/slab_top'


def test_every_block_set_piece_draws_only_its_own_models() -> None:
    """Test each vanilla block a set borrows whole names only the pack's models of that piece, and that its item exists."""
    pieces = [*_SETS['pieces'].items(), *((block, vanilla) for vanilla, block in _SETS['walls'].items())]
    for block, vanilla in pieces:
        blockstate = (_ASSETS / 'minecraft' / 'blockstates' / f'{vanilla}.json').read_text()
        models = set(re.findall(r'"model": "([^"]+)"', blockstate))
        assert models
        for model in models:
            assert model.startswith(f'mobs:block/{block}')
            assert (_ASSETS / 'mobs' / 'models' / f'{model.removeprefix("mobs:")}.json').is_file()
        assert (_ASSETS / 'mobs' / 'items' / f'{block}.json').is_file()


def test_propagule_draws_three_bushes_and_the_sea_grass() -> None:
    """Test a standing propagule of age 1 to 3 is a pastel bush, a wet one of age 0 sea grass, any other vanilla's."""
    path = _ASSETS / 'minecraft' / 'blockstates' / 'mangrove_propagule.json'
    variants = json.loads(path.read_text())['variants']
    assert len(variants) == 11
    assert variants.pop('age=0,hanging=false,waterlogged=true')['model'] == 'mobs:block/paradox_sea_grass'
    variants['age=0,hanging=false'] = variants.pop('age=0,hanging=false,waterlogged=false')
    for age, hanging in itertools.product('01234', ('true', 'false')):
        model = variants[f'age={age},hanging={hanging}']['model']
        if hanging == 'true':
            assert model == f'minecraft:block/mangrove_propagule_hanging_{age}'
        elif age in _BUSHES:
            assert model == f'mobs:block/{_BUSHES[age]}'
            assert (_ASSETS / 'mobs' / 'models' / 'block' / f'{_BUSHES[age]}.json').is_file()
        else:
            assert model == 'minecraft:block/mangrove_propagule'


@pytest.mark.parametrize('coral', sorted(_CORALS))
def test_a_dry_coral_is_a_sanctuary_plant_and_a_wet_one_is_vanillas(coral: str) -> None:
    """Test a coral out of water draws the Sanctuary's plant, and a waterlogged one still draws vanilla's model."""
    plant = _CORALS[coral]
    blockstate = json.loads((_ASSETS / 'minecraft' / 'blockstates' / f'{coral}.json').read_text())

    assert blockstate == {
        'variants': {
            'waterlogged=false': {'model': f'mobs:block/{plant}'},
            'waterlogged=true': {'model': f'minecraft:block/{coral}'},
        }
    }
    model = json.loads((_ASSETS / 'mobs' / 'models' / 'block' / f'{plant}.json').read_text())
    assert model == {'parent': 'minecraft:block/cross', 'textures': {'cross': f'mobs:block/{plant}'}}
    assert (_ASSETS / 'mobs' / 'textures' / 'block' / f'{plant}.png').read_bytes().startswith(b'\x89PNG')


def test_purpleheart_door_borrows_the_crimson_door() -> None:
    """Test the Purpleheart door is among the block sets' borrowed pieces, on vanilla's crimson door."""
    assert _SETS['pieces']['purpleheart_door'] == 'crimson_door'


@pytest.mark.parametrize('door', sorted(piece for piece in _SETS['pieces'] if piece.endswith('_door')))
def test_a_borrowed_door_turns_as_a_vanilla_door(door: str) -> None:
    """Test every state of a borrowed door draws its own half and hinge, turned as vanilla turns its doors.

    A closed door turns with its facing; an open one a quarter turn more with a left hinge, a quarter less with a right.
    """
    path = _ASSETS / 'minecraft' / 'blockstates' / f'{_SETS["pieces"][door]}.json'
    variants = json.loads(path.read_text())['variants']
    expected = {}
    for (turn, facing), half, hinge, opened in itertools.product(
        enumerate(_FACINGS), ('lower', 'upper'), ('left', 'right'), ('false', 'true')
    ):
        swing = 0 if opened == 'false' else {'left': 1, 'right': 3}[hinge]
        suffix = '_open' if opened == 'true' else ''
        model = f'mobs:block/{door}_{_HALVES[half]}_{hinge}{suffix}'
        rotation = (turn + swing) % 4 * 90
        variant = {'model': model, 'y': rotation} if rotation else {'model': model}
        expected[f'facing={facing},half={half},hinge={hinge},open={opened}'] = variant

    assert variants == expected


def test_the_new_moon_is_a_red_disc_on_black() -> None:
    """Test the new moon's picture: 32 by 32, opaque, black in the corners (the sky adds it) and red in the middle."""
    path = _ASSETS / 'minecraft' / 'textures' / 'environment' / 'celestial' / 'moon' / 'new_moon.png'
    with Image.open(path) as picture:
        moon = picture.convert('RGBA')

    assert moon.size == (32, 32)
    assert moon.getchannel('A').getextrema() == (255, 255)
    assert {moon.getpixel(corner) for corner in itertools.product((0, 31), repeat=2)} == {(0, 0, 0, 255)}
    red, green, blue, _ = moon.getpixel((16, 16))
    assert red > 2 * max(green, blue)


def _spawn_groups(spec: str) -> tuple[int, list[str]]:
    """A built mob's spec version and the spawn groups it names: under ``natural`` in version 2, beside it in 1."""
    mob = json.loads((REPO_ROOT / 'built-mobs' / f'{spec}.json').read_text())
    spawn = mob.get('spawn', {})
    natural = spawn.get('natural')
    return mob.get('version', 1), (natural if isinstance(natural, dict) else spawn).get('biomes', [])


@pytest.mark.parametrize('spec', _SPECS)
def test_every_built_mob_names_only_groups_the_jar_knows(spec: str) -> None:
    """Test each spec's spawn groups are ones the Mobs jar accepts for its version."""
    version, groups = _spawn_groups(spec)

    assert set(groups) <= set(_GROUPS_V1 if version == 1 else _GROUPS)


@pytest.mark.parametrize('spec', ('built_box_elder_bug', 'built_squog'))
def test_the_old_built_mobs_of_the_sanctuary_spawn_there(spec: str) -> None:
    """Test the two older mobs the Sanctuary takes name it: the server reads the released specs, not the jar's."""
    assert 'alluring_sanctuary' in _spawn_groups(spec)[1]


def test_tripwire_draws_the_trap_and_the_foliage_only_when_disarmed() -> None:
    """Test the tripwire's blockstate keeps vanilla's 32 armed variants and draws the disarmed ones as blocks of ours.

    Armed variants name only the client's own tripwire models. A disarmed one is the Spike Trap, open or shut, while unpowered,
    and the glasher foliage of the Paradox Wastes while powered.
    """
    base, ours = _TRIPWIRE
    variants = json.loads((_ASSETS / 'minecraft' / 'blockstates' / f'{base}.json').read_text())['variants']
    assert len(variants) == 96
    for key, variant in variants.items():
        state = dict(pair.split('=') for pair in key.split(','))
        powered = state.pop('powered', None)
        assert set(state) == {'attached', 'disarmed', 'east', 'north', 'south', 'west'}
        if state['disarmed'] == 'false':
            assert powered is None
            assert re.fullmatch(r'minecraft:block/tripwire(_attached)?_n[sew]*', variant['model'])
        elif powered == 'true':
            assert variant['model'] == 'mobs:block/glasher_foliage'
        else:
            assert powered == 'false'
            assert variant['model'] in {f'mobs:block/{model}' for model in ours}
    for model in (*ours, 'glasher_foliage'):
        assert (_ASSETS / 'mobs' / 'models' / 'block' / f'{model}.json').is_file()


def test_iron_trapdoor_draws_the_paradox_leaf_only_when_open_and_power_disagree() -> None:
    """Test every state a real iron trapdoor can have keeps the client's own models."""
    path = _ASSETS / 'minecraft' / 'blockstates' / 'iron_trapdoor.json'
    variants = json.loads(path.read_text())['variants']
    assert len(variants) == 32
    for key, variant in variants.items():
        state = dict(pair.split('=') for pair in key.split(','))
        ours = variant['model'].startswith('mobs:block/paradox_leaf')
        assert ours == (state['open'] != state['powered']), key
        assert ours or variant['model'].startswith('minecraft:block/iron_trapdoor_')


@pytest.mark.parametrize('model', _MODELS)
def test_every_mob_has_display_models(model: str) -> None:
    """Test BetterModel's output carries item definitions for every mob."""
    assert list((_ASSETS / 'bettermodel' / 'items' / 'model').glob(f'{model}_*.json'))


@pytest.mark.parametrize('model', _UPLOADS)
def test_every_upload_has_display_models(model: str) -> None:
    """Test BetterModel's output carries item definitions for every uploaded model in ``built-mobs/``."""
    assert list((_ASSETS / 'bettermodel' / 'items' / 'model').glob(f'{model}_*.json'))


def test_every_upload_display_model_belongs_to_an_upload() -> None:
    """Test every ``upl_`` model BetterModel's item files name is a ``built-mobs/`` upload, so a half-removed upload fails."""
    orphans = [
        path.name
        for path in sorted((_ASSETS / 'bettermodel' / 'items' / 'model').glob('upl_*.json'))
        if not any(path.name.startswith(f'{model}_') for model in _UPLOADS)
    ]
    assert not orphans


def test_every_reference_resolves() -> None:
    """Test every namespaced model, texture and sound reference in the pack's own files points at a file in the pack."""
    missing = []
    for path in sorted(_ASSETS.rglob('*.json')):
        for ref in _strings(json.loads(path.read_text())):
            match = _REFERENCE.match(ref)
            if not match:
                continue
            namespace, rest = match.groups()
            candidates = [
                _ASSETS / namespace / 'models' / f'{rest}.json',
                _ASSETS / namespace / 'textures' / f'{rest}.png',
                # A sounds.json entry names its clip at sounds/<name>.ogg (mobs 37's voices).
                _ASSETS / namespace / 'sounds' / f'{rest}.ogg',
                # An equipment asset's layer texture is read at textures/entity/equipment/<layer>/<name>.png.
                *(
                    [
                        _ASSETS / namespace / 'textures' / 'entity' / 'equipment' / layer / f'{rest}.png'
                        for layer in json.loads(path.read_text()).get('layers', {})
                    ]
                    if path.parent.name == 'equipment'
                    else []
                ),
            ]
            if not any(c.is_file() for c in candidates):
                missing.append(f'{path.relative_to(_ASSETS)}: {ref}')
    assert not missing


def _strings(value: object) -> list[str]:
    """Every string anywhere in a JSON value."""
    if isinstance(value, dict):
        value = list(value.values())
    if isinstance(value, list):
        return [found for item in value for found in _strings(item)]
    return [value] if isinstance(value, str) else []
