# Fluo for Rhino

**Fluo** is a collection of scripts and tools developed or curated over the past few years to streamline my daily Rhino and Grasshopper workflow.
  It's essentially just a personal archive.


## Content

```plaintext

Fluo-for-Rhino/
  ├── aliases/
  ├── assets/
  ├── bundle/
  ├── commands/
  ├── scripts/
  ├── toolbar/
  ├── CHANGELOG.md
  ├── TESTING.md
  ├── LICENSE
  └── README.md
```

- ### aliases
  A directory containing aliases and tools used to keep them organized, along with utilities to make the import/export process more efficient.

- ### assets
  Images used in the guides and READMEs.

- ### bundle
  The README and the build scripts for the plugin bundle attached to each release: `python bundle/build.py` builds the zip, `python bundle/build_rui.py` builds the toolbar file, `python bundle/make_icons.py` draws its icons.

- ### commands
  A collection of Python-based Rhino commands designed to enhance functionality and provide useful tools for an improved Rhino experience.

- ### scripts
  A set of Python scripts for Rhino that tackle those odd, time-consuming tasks you don’t run into every day—but hate doing by hand. 

- ### toolbar
  The Fluo toolbar (`Fluo.rui`, built by `bundle/build_rui.py`) and the SVG icons, a light and a dark one per command, drawn by `bundle/make_icons.py`. The SVG files are the source of the toolbar icons.
  The icons are AI-generated: drawn by Claude Sonnet 5.5, a large language model by Anthropic, in the style of Rhino's own command icons. They are not official McNeel artwork.

- ### CHANGELOG.md
  What changed in each release.

- ### TESTING.md
  What has been tested on which Rhino version, and what is still open.

## Adding Fluo-for-Rhino
**Fluo-for-Rhino** is also available as a ready-to-use Rhino plugin that bundles all the custom commands from this repository.
Download the latest `Fluo-for-Rhino-vX.Y.Z.zip` from the [Releases page](https://github.com/simonefagini/Fluo-for-Rhino/releases/latest) and unzip it. The folder inside is already named `Fluo-for-Rhino {df47bd45-3187-4912-8324-4b2288908bb8}`, keep that name as it is.

💡 **NOTE**: Releases are tested. The `main` branch may hold newer changes that are not, so if you copy single files from the repository, expect them to be less tested than the release.

### Rhino for Windows
To add the full bundle to your Windows environment, place the unzipped folder in:

```plaintext
C:\Users\%username%\AppData\Roaming\McNeel\Rhinoceros\8.0\Plug-ins\PythonPlugins\
```
💡 **NOTE**: If you already have an older bundle version, replace the existing folder with the new one.

### Rhino for Mac
To add the full bundle to your Mac OS environment, place the unzipped folder in:

```plaintext
~/Library/Application Support/McNeel/Rhinoceros/8.0/Plug-ins/PythonPlugIns/
```


💡 **NOTE**: If you already have an older bundle version, replace the existing folder with the new one.

### Loading Fluo at start-up
On Windows, [initializeFluo4Rhino.rvb](scripts/initializeFluo4Rhino.rvb) can run `Fluo` every time Rhino starts.
Alternatively, without any script, add `Fluo` in Rhino's options under `General`, in the list `Run these commands every time Rhino starts`.

### Creating a new bundle
If you want to make your own plug-in or bundle of commands, follow the steps in the official [guide](https://developer.rhino3d.com/en/guides/rhinopython/7/creating-rhino-commands-using-python/).


## Aliases
The [aliases](aliases/README.md) can be imported by hand from Rhino's `Tools > Options > Aliases`, following the steps in the aliases README.
With the plugin installed, the `urlAliasUpdate` command downloads the latest [rhinoAliases.txt](aliases/rhinoAliases.txt) from GitHub and loads it in one go. `localAliasUpdate` does the same from a `.txt` file on your computer.


## Settings
[FluoSettings.ini](FluoSettings.ini) is an export of Rhino's options: display modes, aliases, shortcut keys, appearance, grid, mouse and view settings.
To use it, run `_OptionsImport` in Rhino, pick `FluoSettings.ini` and choose the sections you want.

💡 **NOTE**: Importing replaces your current settings in the chosen sections. Run `_OptionsExport` first to keep a copy of your own.


## Useful Links

- [Rhinotools](https://github.com/ejnaren/rhinotools/tree/master)  –  Ejnar Brendsdal great toolbox for Rhino (included Rhino v8 by default)
- [Convert3dm](https://www.rhino3d.com/kb/rhino-convert3dm/)  –  McNeel's command-line tool to re-save a `.3dm` file in an older Rhino version, e.g. `convert3dm in.3dm out.3dm --version=60`
- [Rhino Commands List](https://docs.mcneel.com/rhino/8/help/en-us/commandlist/command_list.htm)  –  List of all the built-in commands in Rhino 8
- [Rhino API References](https://developer.rhino3d.com/api/)  –  Comprehensive documentations for Rhino and Grasshopper (RhinoCommon, RhinoScriptSyntax, etc.)
- [RhinoCommon in Python](https://developer.rhino3d.com/guides/rhinopython/using-rhinocommon-from-python/)  -  HowTo use RhinoCommon inside of a Python Script



## License

This project is licensed under the GNU General Public License v3.0 - see the [LICENSE](LICENSE) file for details.

![License: GPL-3.0](https://img.shields.io/badge/License-GPL%20v3-blue.svg)
