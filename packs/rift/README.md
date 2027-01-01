# `rift`

A data pack that adds one dimension, **`paradox:rift`**: the Paradox Rift, designed by Daxton. It
needs no client install. The server sends biome colours to every client, and the terrain is built
from vanilla blocks.

| Biome | Ground | Plants and features | Sky, fog, water | Where |
|---|---|---|---|---|
| `paradox:the_rift` ("The Paradox Rift") | grass tinted red (`#b8323c`) (the moss-block patches stopped in chunks generated from v0.47.0, minecraft/ideas#46) | sparse oak and dark oak with light-cyan leaves (`#7fe6e6`), red short grass; fire-mud puddles (about 1 chunk in 2) and warped clumps (about 1 in 3); in the new land a paradox leaf in about 1 chunk of 3 | purple sky (`#5b2a86`), plum fog (`#7a3a6e`), ooze for water (`#e2542a`, `#8a2f16` seen from inside it; minecraft/ideas#69), crimson spores | the surface, down to about y -37; in the new land, east of x 0 |
| `paradox:the_rift_west` ("The Paradox Rift") | as the east | as the east | yellow-orange sky (`#e8a030`), pale amber fog (`#f0b868`), ooze as in the east (`#e2542a`), crimson spores | the surface west of x 0: in the old land by the Mobs plugin's one-time repaint, in the new land by the biome source |
| `paradox:magma_desert` ("The Magma Desert") | rift sand, 4 to 5 deep, under water too, with patches of paradox magma, 2 deep, on dry ground (`paradox:magma`, a noise) | none | burnt orange sky (`#c8562a`), light orange fog (`#e08a4a`), ooze for water (`#e2542a`, `#8a2f16` seen from inside it), ash | patches of the new land, see *The new land* |
| `paradox:duality_jungle` ("The Duality Jungle") | duality soil, one deep, on dry ground | duality oaks (3 tries a chunk), black and white leaves mixed: a mega tree with a trunk of 2 x 2, a tall one and a small one | violet sky (`#6a5fa8`), pale gray violet fog (`#b9b4cf`), ooze for water, white ash | patches of the new land, see *The new land* |
| `paradox:paradox_wastes` ("The Paradox Wastes") | the Rift's own (Daxton: "same as the normal paradox rift"), its fire-mud puddles and warped clumps too; no rule in the surface rule | paradox leaves (4 tries a chunk) and patches of glasher foliage (one a chunk, up to 16 tufts); no trees and no short grass | pale gray green sky (`#7d8a86`) and fog (`#aab5a4`), ooze for water, drifting mycelium spores | patches of the new land, see *The new land* |
| `paradox:aquaria` ("Aquaria") | the Rift's sea floor, with small beds of clay | paradox sea grass on the clay, 2 beds a chunk of up to 16 tufts | clear blue-green sky (`#3f8fb0`) and fog (`#8fc4d0`), purple ooze for water (Daxton; `#8a3fd0`, `#3d1766` seen from inside it), no particles | the deep sea of the new land, south-west of the line x = z, see *The new land* |
| `paradox:glacier_ocean` ("The Glacier Ocean") | the Rift's sea floor | tall, thin and sharp spikes of paradox ice (Daxton's choice), 2 tries a chunk, 10 to 36 blocks above the sea and 7 below; where it is deeper they float. Twelve templates, `structure/ice_spike_*.nbt`, written by `utils/generate_ice_spikes.py`; they leave the ground as it is (`#paradox:rift_ground`) | pale violet sky (`#b9a8e8`) and fog (`#dcd2f5`), icy light blue water (`#8fdcf5`, Daxton's choice), no ooze, snowflakes in the air; the sea does not freeze | the deep sea of the new land, north-east of that line, see *The new land* |
| `paradox:snowlands` ("The Snowlands") | paradox snow, by the Mobs plugin's pass | black willows, by the same pass; the biome itself lists no features | pale lavender sky (`#c6b8ec`), lavender fog (`#d9cdf2`), pale purple water (`#a48fd8`), snowflakes; no rain or snow | 58 patches of the surface, by the Mobs plugin's repaint; never in the dimension's biome source |
| `paradox:pastel_estate` ("The Pastel Estate") | grass tinted pastel green (`#b9f2a0`), by the Mobs plugin's pass | limeclover trees, bushes and leaf litter, by the same pass; the biome itself lists no features | pale blue sky (`#cfe6ff`), pink fog (`#f6e4f2`), mint water (`#a8dcd8`); no rain or snow | 7 patches of the surface, by the Mobs plugin's pass; never in the dimension's biome source |
| `paradox:alluring_sanctuary` ("The Alluring Sanctuary") | by the Mobs plugin's pass | purpleheart trees, a garden and pools, by the same pass; the biome itself lists no features | pale lilac sky (`#e3d3ff`), pink-white fog (`#ffe3ee`), turquoise water (`#4fe0d0`), pink grass tint (`#f78cc6`), purple vines (`#8a4a86`); no rain or snow | patches of the surface, by the Mobs plugin's pass; never in the dimension's biome source |
| `paradox:sunshine_plateau` ("The Sunshine Plateau") | sunshine foliage, and 17 flat-topped hills of sunshine slate, by the Mobs plugin's pass | none | pale yellow sky (`#ffe98a`), cream fog (`#fff3c0`), light blue water (`#6fd0d8`); no rain or snow | 7 patches of the surface, by the Mobs plugin's pass; never in the dimension's biome source |
| `paradox:shores_of_oblivion` ("The Shores of Oblivion") | one deep of rift sand on the low ground beside the ooze, by the Mobs plugin's pass | none | the plain Rift's ooze, water fog, spores and plant tints; sky (`#a2655b`) and fog (`#b5796b`) half way between the Rift's two halves; no rain or snow | the ooze of the old land and the strip beside it, by the Mobs plugin's pass; never in the dimension's biome source |
| `paradox:duality_plains` ("The Duality Plains") | by the Mobs plugin's pass | none | soft violet sky (`#9c86d6`) and fog (`#c5b3e8`), purple leaves (`#9a4fd0`); the plain Rift's ooze, water fog, spores and grass tint; no rain or snow | patches of the surface, by the Mobs plugin's pass; never in the dimension's biome source |
| `paradox:riftlands` ("The Riftlands") | bulfur, one deep, with riftshale boulders on it and lumps of riftshale in the rock below, by the Mobs plugin's pass | none | warm evening sky (`#e8a27c`), pale orange fog (`#f0c9a8`), red leaves (`#b8323c`); the plain Rift's ooze, water fog, spores and grass tint; no rain or snow | one patch of the new land, about 1,460 blocks from the arrival, by the Mobs plugin's pass; never in the dimension's biome source |
| `paradox:primary_cave` | deepslate, with blobs of tuff and smooth basalt | none | dark teal fog (`#0f2a2e`), warped spores | `depth` 0.8 and more: everything from about y -37 down to the floor |

- **The dimension type** reaches from **y -416 to 320** (`min_y` -416, `height` 736, `logical_height`
  736). It is the overworld's in everything else but the moon (below): skylight, day and
  night, beds work, respawn anchors do not (`minecraft:gameplay/respawn_anchor_works` false, as the overworld), raids cannot start, and a
  Nether portal spawns no piglins.
- **The moon is always new**, which the `mobs` resource pack paints as a full red moon. The dimension type asks for the
  timeline tag `paradox:in_rift`: vanilla's `in_overworld` with `paradox:red_moon` in place of `minecraft:moon`.
  `timeline/red_moon.json` is vanilla's `moon.json` (26.3) with the phase fixed; its slime track is kept. The `rift`
  pack, the `mobs` pack and the Mobs jar go live together, or the Rift's sky is empty or other worlds get a red moon.
- **The new land, "the ring":** the world border goes from 2,000 to 3,000 blocks across, and the biome source
  chooses by place. The old land is blocks -1008 to 1007 on both axes; a strip of 64 to 200 blocks past it is
  always the plain Rift, and only beyond that can the Magma Desert (`ring_desert`), the Duality Jungle
  (`ring_jungle`), the Paradox Wastes (`ring_wastes`) and the two oceans (`ring_ocean`) be. One noise (`paradox:ring_p1`; its
  pattern comes from its name) decides the three land areas: high for
  the desert, low for the jungle, a band in the middle for the wastes, with plain Rift between them, so no two ever
  touch. The four numbers in those functions set how much land each gets, about 13 % of the new land; at least 0.05 of the noise must stay
  between two areas. A new biome's climate box starts at 0.00015, not 0: the server compares whole ten-thousandths,
  so 0 belongs to the plain Rift alone. **The oceans, Aquaria and the Glacier Ocean, follow the sea that the land has:** they are
  where vanilla's `minecraft:overworld/offset`, the height of the land before its hills, is below -0.605 (`ring_sea`), and the
  land areas end there. The line x = z parts them: Aquaria is south-west of it. `ring_west` gives the Rift's own biome its west sky up to x -1. A square of 160 x 160 blocks,
  and 16 round it, stays plain Rift for a castle (`ring_castle`): [`CASTLE_SQUARE`](CASTLE_SQUARE) is a copy of
  the Mobs plugin's `rift/castle_square.txt`, and the four gradients of `ring_castle` must follow it.
- **The wastes' plants** are states of vanilla blocks that vanilla never makes, one line each in
  [`RING_PLANTS`](RING_PLANTS): the paradox leaf is a closed iron trapdoor with power, in the upper half of its cell,
  turned four ways; glasher foliage is a disarmed tripwire with power. The `mobs` resource pack draws them, and the
  Mobs plugin keeps a leaf from turning back into a trapdoor. They grow on `grass_block` alone, never on a treetop.
- **The new land's blocks** are states of the huge-mushroom blocks that no vanilla feature places, one line each in
  [`RING_STATES`](RING_STATES), a copy of the Mobs plugin's `rift/ring_states.txt`. The `mobs` pack draws them. Like the ores,
  they need the server's mushroom-block updates off (Paper's `block-updates.disable-mushroom-block-updates`), or logs and
  leaves change as they generate. Duality soil is a `brown_mushroom_block` and the wood a `mushroom_stem`: a tree asks what block is below it, and the
  game can ask for a block but not for its state, so on one block trees would grow on trees. The three trees are vanilla's
  mega jungle, jungle and oak trees with our blocks, without vines or cocoa.
- **Sea grass** is a planted mangrove propagule of age 0 in water. It stands on clay by vanilla's own rule, so the pack
  lays the clay first; only the Mobs plugin keeps it from growing into a tree.
- **Terrain shape is vanilla's.** `noise_settings/rift.json` is the vanilla overworld's noise settings
  with `noise.min_y` and `noise.height` widened to match the dimension type, `material_rule` changed to
  `paradox:rift`, and five fields of the `noise_router`, `temperature`, `vegetation`, `continents`, `erosion` and `ridges`,
  changed to the ring's functions: only the biome source reads those five. Vanilla's functions of the same names are untouched, since
  terrain and water read them. A dimension must have its own noise settings to use its own surface rule
  and height. Those noise settings are numbers and references to vanilla density functions, taken from
  the 26.3 generated data published by
  [misode/mcmeta](https://github.com/misode/mcmeta/tree/26.3-data-json). The three duality
  trees have the shape of vanilla's `mega_jungle_tree`, `jungle_tree` and `oak`, field by field. The only other copy is the moon's timeline, above.
  Everything else (the dimension, its type, the biomes, the surface rule, the other features and the loot
  table) is original, and refers to vanilla features, density functions and surface pieces by id.
- **Below y -64 the stone is solid.** Vanilla's density functions keep their y gradients absolute, so
  the extra 352 blocks have no noise caves, and neither biome lists a carver (vanilla's cave carver
  would reach down to the floor and fill it with lava).
- **Fire mud** (`paradox:fire_mud`): a disk of mud, radius 2-4, in the surface, with a magma-block core
  (radius 0-1) set into its middle, flush with the mud's top and one block deeper. It burns feet that
  do not sneak.
- **Vanilla ores keep their overworld heights** (diamonds from y 16 down, and so on): vanilla placed
  features measured from the world's bottom (`above_bottom`) would sink 352 blocks to the Rift's -416
  floor, so the pack lists `paradox:` copies of the nine that are (`ore_diamond`, `ore_redstone`,
  `ore_lapis_buried` and the rest), on vanilla's configured features, each anchor made the absolute y
  it has in the overworld (bottom -64). The overworld cuts a range off at -64 and the Rift does not, so
  the diamond and lower-redstone ranges reach their full depth (to y -144 and -96).
- **Warped clumps** (`paradox:warped_clump`): a patch of warped wart block with warped nylium cells.
  Warped roots and nether sprouts grow on the nylium only, since they cannot survive on wart.
- **The four Rift ores** are `minecraft:ore` features that place mushroom-block states no vanilla
  placement or feature makes once the server's mushroom-block updates are off (Paper's
  `block-updates.disable-mushroom-block-updates`). The Mobs plugin draws them, and mines and drops them.
  The states, in order, are in [`ORE_STATES`](ORE_STATES), one a line.

| Ore | Feature | Height | Vein size, per chunk | Biomes |
|---|---|---|---|---|
| eatherite | `paradox:eatherite_ore` | y -64 to 100 | 6, ×6 | all |
| pirelite | `paradox:pirelite_ore`, and `paradox:pirelite_ore_lava` (6 more tries a chunk, kept only within 2 blocks of lava or magma) | y -100 to 0 | 4, ×3 | all |
| paralite | `paradox:paralite_ore` | y -200 to -40 | 3, ×2 | all |
| abyslite | `paradox:abyslite_ore`, half hidden: a vein block next to air is discarded at even odds; it also replaces tuff, the Primary Cave's rock below about y -250 | y -400 to -120 | 3, one vein in 5 chunks | the Primary Cave only |

- **`paradox:chests/ancient_ruin`** is the loot table of the chests in the Rift's ancient ruins (placed
  by the Mobs plugin). It draws vanilla's ancient-city chest table once; the plugin adds the Rift's own
  items to it as the chest is opened.
- **Mob spawns:** the surface, the new land's too, spawns nothing new (no surface biome lists a spawn). The Primary Cave lists only
  zombies (count 1 to 2, weight 100, one `spawn_costs` entry: charge 0.7, energy budget 0.4) and vanilla's bats. The Mobs
  plugin turns each zombie into a Manier (at most 4 within 64 blocks of a player); without Mobs, plain zombies spawn.
- **The surface blocks:** the surface rule, `paradox:fire_mud` and `paradox:warped_clump` still name `grass_block`, `mud`
  and `warped_wart_block`: the Mobs console repaint (`mobs rift surface apply`) replaced them in every generated chunk,
  and a chunk generated later would show the vanilla blocks.
- **The rock:** the worldgen still names `stone`, `deepslate`, `tuff`, `smooth_basalt`, the three blobs, `dirt` and
  `gravel` (and the Mobs populator its `deepslate` seals and shelves); an offline swap (minecraft `rift_swap.py`, 2026-12
  (the deploy window)) turned them into the Rift rock in every full chunk, so a chunk generated later (the ring past the
  border) shows vanilla rock.

## Installing

Put the zip in the primary world's `datapacks/` folder and restart (a `/reload` does not reload
worldgen). Paper creates the world, and Multiverse-Core 5 imports it as `world_paradox_rift`.

**Once the world has generated, never remove the pack.** Its chunks name `paradox:` biomes and hold
the ore states. Delete the world first, then the pack. A new version of the pack changes only chunks
generated after it.

A biome's colours and spawns are registry data and change every chunk at the next restart, but which
biome a chunk holds is stored at generation. The Mobs plugin's one-time repaint
(`mobs rift biomes apply`) rewrites the stored biome of the surface west of x 0 to
`paradox:the_rift_west`. **Once repainted, every later pack must keep `paradox:the_rift_west`, and a pack
rollback needs `mobs rift biomes revert` first.** In the same way, once the
Snowlands pass has run, every later pack must keep `paradox:snowlands`, and a rollback to a pack without it needs
`mobs rift snowlands revert` run to its end first (before `biomes revert`, when both are undone).
The Pastel Estate's pass binds `paradox:pastel_estate` the same way, and `mobs rift pastel revert` frees it.
So does the Alluring Sanctuary's: `paradox:alluring_sanctuary`, freed by `mobs rift alluring revert`.
So does the Sunshine Plateau's with `paradox:sunshine_plateau` and `mobs rift sunshine revert`.
So do the Shores of Oblivion's with `paradox:shores_of_oblivion` and `mobs rift shores revert`.
So do the Duality Plains' with `paradox:duality_plains` and `mobs rift duality revert`.
So do the Riftlands' with `paradox:riftlands` and `mobs rift riftlands revert`.
