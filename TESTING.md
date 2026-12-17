# Testing status

What has been checked, and what is still open. Updated by hand after each test session.

## Checked
- **Rhino 7, MacOS 14.2:** all commands and scripts, including everything new in v1.1.0, `liveDim`, `mergeIdenticalBlocks.py` and the reworked `objects2sublayers.py`.
- **Rhino 8, Windows 11:** everything in v1.1.0 (tested 11 November 2026): `tempScript` (incl. a Python 3 script), the `temp` alias on a first run, `heightDot` units, `rotateReference`, `toggleClip`, `namedViewPerspective`, `shake` and `rotateRandom` cancels, `blocksToParentLayer`, `urlUpdateAliases`, `resettemp`,  and the zip install.
  Also `liveDim`, `localAliasUpdate`, `midOsnap`, `mergeIdenticalBlocks.py` and the reworked `objects2sublayers.py`.

## Open
- [ ] Import `FluoSettings.ini` with `_OptionsImport`.

## Optional: Rhino 8, MacOS
- [ ] Install from the zip into `.../Rhinoceros/8.0/Plug-ins/PythonPlugIns/` and run a few commands.

## Later (v2.0.0)
- [ ] Import `toolbar/Fluo.rui` on Mac and Windows.
