#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
sortAliases.py
helping tool to sort aliases alphabetically. 
rhino stores aliases in the order they are added but displays them alphabetically.
keeps the rhinoAliases.txt file neatly sorted for version control
Written by simone fagini as part of Fluo-for-Rhino (https://github.com/simonefagini/Fluo-for-Rhino/)
nov 2024 in basel, GPL3.0
"""

import os

myPath = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rhinoAliases.txt') # The file next to this script
bacPath = myPath.replace(".txt", "_bac.txt")

file = open(myPath,'r')
content=file.readlines()
file.close()

# Makes a _bac file of the original aliases in the same folder
sorted_file = open(bacPath,'w')
sorted_file.writelines(content)
sorted_file.close()


content = [line for line in content if line.strip()]	  #skips empty lines
aliases = [line.split( )[0] for line in content]
fragments = [line.split( )[1:] for line in content]
commands = [" ".join(fragments[i]) for i in range(0,len(fragments))]
#sorts ignoring capital letters, but keeps them as written (e.g. aliasLocal)
sorted_aliases = [f"{alias} {command}" for alias, command in sorted(zip(aliases,commands), key=lambda pair: (pair[0].lower(), pair[0]))]

sorted_file = open(myPath,'w')
sorted_file.writelines('\n'.join(sorted_aliases) + '\n')
sorted_file.close()
