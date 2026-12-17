# Rhino Scripts

A collection of Python-based Rhino scripts to improve my day-to-day Rhino experience.

## Content

```plaintext
.
..
scripts/
├── ..
├── objsBlockstoSelectedLayer.py
├── randomizeUV.py
├── purgeGroups.py
├── hashBlockNames.py
├── purgeBlockCurves.py
├── mergeIdenticalBlocks.py
├── blocksRenamer.py 
├── objects2sublayers.py 
├── importLayerStructure.py
├── initializeFluo4Rhino.rvb
└── README.md
```

- ### importLayerStructure.py
  A simple script to import the layer structure (name, childs, color, visible, locked) from one Rhino file to the active one. <br>
  Tested on Rhino v7 on MacOS 14.2 and Rhino v8 on Windows 11.

- ### objects2sublayers.py
  A script to divide multiple instances of the same named block into a user-defined number of groups, organizing them into sublayers under a user-specified parent layer. <br>
  This is especially useful for subtly varying materials or colors across groups while maintaining overall block consistency. <br>
  Tested on Rhino v7 on MacOS 14.2 and Rhino v8 on Windows 11.

- ### initializeFluo4Rhino.rvb
  Launched at Rhino start up via idle (_options), launches **Fluo_cmd.py** to initialize the Rhino Python Engine. <br>
  Tested on Rhino v8 on Windows 11.

- ### blocksRenamer.py
  Adds a user-defined prefix to the names of all block definitions in the document. <br>
  Tested on Rhino v7 on MacOS 14.2 and Rhino v8 on Windows 11.
  
- ### purgeBlockCurves.py
  Deletes all curve geometry from selected block definitions (including nested ones) and updates the definitions in place. Skips reference blocks and reports total removed curves.<br>
  Tested on Rhino v7 on MacOS 14.2 and Rhino v8 on Windows 11.

- ### mergeIdenticalBlocks.py
  Finds block definitions with the same content and merges them into one, re-pointing every instance, including nested ones. A tolerance sets how far two blocks may differ, and mirrored copies can be merged too. Skips reference and linked blocks, and prints a report and asks before changing anything. <br>
  Tested on Rhino v7 on MacOS 14.2 and Rhino v8 on Windows 11.

- ### hashBlockNames.py
  Renames all editable block definitions with randomly generated unique hashes. Skips reference blocks and updates all matching definitions in place. <br>
  Tested on Rhino v7 on MacOS 14.2 and Rhino v8 on Windows 11.

- ### purgeGroups.py
  Ungroups all the objects in the file, so no groups are left. <br>
  Tested on Rhino v7 on MacOS 14.2 and Rhino v8 on Windows 11.

- ### randomizeUV.py
  Randomizes texture mapping on selected Breps using rotation, mirroring, and variable UV scale while leaving the geometry unchanged. <br>
  Tested on Rhino v7 on MacOS 14.2 and Rhino v8 on Windows 11.

- ### objsBlockstoSelectedLayer.py
  Moves selected objects and block instances to a chosen layer, including the objects inside the blocks' definitions. <br>
  Tested on Rhino v7 on MacOS 14.2 and Rhino v8 on Windows 11.

## Running Scripts
You can launch the command `EditPythonScript`, open your script.py and then launch it from there.
Alternatively, if you frequently use the script, you can assign it to an alias to make it faster to load.
For example, an alias in the format:
```plaintext
alias ! _-RunPythonScript "path/to/script.py"
```
See also the [Rhino alias documentation](https://docs.mcneel.com/rhino/8/help/en-us/options/aliases.htm).



## Work in Progress

| Command Name                    | Status                       |
| ------------------------------- | ---------------------------- |
| `layerMatchProperties.py`           | :test_tube: Needs Testing  |


## Useful Links
- [How to Use Scripts and Plugins](https://www.rhino3d.com/docs/guides/scripts-plugins/how-to-use/)  -  How to use scripts and plugin in Rhino
- [Rhino Developer Page](https://developer.rhino3d.com/)  - Comprehensive list of Rhino for Developer Resources
