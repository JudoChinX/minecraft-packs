# built-mobs

The mobs that kids build in the Mobs plugin's builder: one `built_<name>.json` (the mob) and, when it has a model,
one `built_<name>.bbmodel` per mob.

Only the `build.yml` and `undo.yml` workflows in `JudoChinX/minecraft` write here; they commit straight to `main` and tag.
Nothing in this directory is edited by hand, except the repo specs, each copied byte for byte from `plugins/mobs/built/` in
`JudoChinX/minecraft` (they have no `.bbmodel`: their models are `make_models` models): `built_manier.json`,
`built_corrupted_skeleton.json`, `built_ender_jellopeeth.json`, `built_enderknight.json`,
`built_monstrosity_of_ender.json`, `built_paradox_skeleton.json`, `built_paradox_zombie.json`,
`built_pastel_corrupted_skeleton.json`, `built_pastel_corrupted_zombie.json`, `built_flowered_turtle.json` and
`built_sugar_fly.json`. **A release that adds one
must copy it here**, or the live server never loads the mob. The exception to "no `.bbmodel`" is `built_squog.json` and
`built_box_elder_bug.json`: copied from `plugins/mobs/built/` too, to spawn in the Alluring Sanctuary, beside the
`.bbmodel` files the workflows wrote.

Uploaded models also live here: `upl_<id>.bbmodel`, the model a `model.yml` mob points at.

Every release zips the `built_*.json`, `built_*.bbmodel` and `upl_*.bbmodel` files, sorted and with fixed timestamps, into
`built-mobs.zip` and publishes it with `built-mobs.sha256` (`<sha256>  built-mobs.zip`). This README is not in the zip.
The server's updater downloads both. An empty directory still produces a valid, empty zip.
