# Changelog

## [1.3.0] - 2026-12-17

### Added
- `FluoSettings.ini`: an export of Rhino's options (display modes, aliases, shortcut keys, appearance) that can be imported to set Rhino up the Fluo way.
- New alias `mm` runs `_Mirror`.
- New alias `bby` runs `blocksByLayer`.
- `mergeIdenticalBlocks.py` script: finds block definitions with the same content, within a tolerance you set, and merges them into one, re-pointing every instance. It can also merge mirrored copies, and asks before changing anything.

### Changed
- The `midOsnap` alias is now `md` instead of `mid`.
- `objects2sublayers.py` asks for the name of a new parent layer and puts the sublayers there, instead of under the layer of a random selected object.

### Fixed
- `objects2sublayers.py`: the sublayers now get a gradient of reds, and pressing Esc or asking for a single group no longer crashes it.

## [1.2.0] - 2026-11-13

### Added
- `midOsnap` command: toggle the Midpoint object snap on and off, leaving the other active osnaps untouched. Companion to `centerOsnap`. The alias `mid` runs it.
- `localAliasUpdate` command: twin of `urlAliasUpdate` that loads the aliases from a `.txt` file you pick on your computer. It checks the file first and replaces all your current aliases with the ones in it.
- `liveDim` command (alias `dm`): shows the measures between points live while you move the cursor, a bit like the temporary dimensions of Revit: distance, dX, dY, height, horizontal length, the angle in the plane and the slope angle, drawn in the active construction plane. Each click keeps the measures on screen, prints them with a running total and starts the next segment from the clicked point. Inspired by Height.py from LandArchTools-for-Rhino by Thomas Chapman.
- New alias `aliasLocal` runs `localAliasUpdate`.
- New alias `pop` shows Rhino's popup menu (`_PopupMenu`) at the cursor.

### Changed
- `urlUpdateAliases` is now called `urlAliasUpdate`, to match its twin `localAliasUpdate`. The `aliasUpdate` alias points to the new name, so an older plugin that downloads the new alias file has no command behind `aliasUpdate` until it is updated.

## [1.1.0] - 2026-10-22

### Added
- `tempScript` command: pick a Python script once with the `Set` option, then press Enter to run its latest saved version. It runs through `RunPythonScript`, so Python 3 scripts work too on Rhino 8. The path is remembered until Rhino is closed. The alias `temp` runs it straight away.
- `rotateReference` command: rotate objects by a reference angle, picking a line for the current direction and a line for the new one.
- `toggleClip` command: enable or disable clipping planes in the active viewport only.
- `heightDot` has a `Unit` option (mm, cm, m or the document unit), remembered during the session. The default is m.
- New aliases: `rf` (rotateReference), `tc` (toggleClip) and `temp` (tempScript).

### Fixed
- `shake` and `rotateRandom` no longer crash when a prompt is canceled.
- `blocksToParentLayer` now reports the objects it could not move, with their id and color source, instead of silently skipping them.
- `namedViewPerspective` (alias `p0`) keeps the viewport's display mode instead of forcing Shaded.
- Removed a leftover debug print from `shake`.
- The `vr` alias now ends with `_Enter`.
- The AI-assistance lines in the script headers now use the same wording.

## [1.0.0] - 2026-10-06

First tagged release of Fluo-for-Rhino: a personal collection of Rhino commands, scripts and aliases, now packaged as a ready-to-use plugin.

### Included
- 28 Python commands in `commands/` (see the [commands README](commands/README.md)).
- 9 scripts in `scripts/` (see the [scripts README](scripts/README.md)).
- The alias list in `aliases/`, with a tool to keep it sorted.
- Plugin bundle `Fluo-for-Rhino-v1.0.0.zip`, attached to the GitHub release. Unzip it and place the folder in your Rhino `PythonPlugins` folder (see the [README](README.md)). Inside the bundle the commands live in a folder called `dev`, which is the name Rhino looks for, and the scripts in `scripts`.

### Coming up
- Commands run on IronPython 2.7. Python 3 will follow once Rhino supports it for these commands.
- A toolbar is planned for v2.0.0.
