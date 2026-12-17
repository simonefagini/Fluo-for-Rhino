#! python 2
# -*- coding: utf-8 -*-

"""
objects2sublayers.py
Randomly spreads the selected objects into groups, one sublayer per group, each with its own shade of red.
The sublayers go under a new top level layer, added at the bottom of the layer list.
There can't be more groups than selected objects. Pressing Esc at any prompt changes nothing.
Written by simone fagini as part of Fluo-for-Rhino (https://github.com/simonefagini/Fluo-for-Rhino/)
April 2025 in Basel, GPL3.0
Reworked with Claude Sonnet 5.5 by Anthropic, December 2026
"""

import random

import rhinoscriptsyntax as rs
from System.Drawing import Color


def askParentName():
    """Name for the new parent layer, None if cancelled."""
    while True:
        name = rs.GetString("Name of the new parent layer", "Variations")
        if name is None:
            return None
        name = name.strip()
        if not name or "::" in name:
            print("Please enter a layer name without '::'.")
        elif rs.IsLayer(name):
            print("The layer '" + name + "' already exists, choose another name.")
        else:
            return name


def objects2sublayers():
    ids = rs.GetObjects("Select objects to distribute randomly on sublayers", preselect=True, select=True)
    if not ids:
        return
    if len(ids) < 2:
        print("Please select more than one object.")
        return

    groups = rs.GetInteger("Number of groups", min(3, len(ids)), 1, len(ids))
    if groups is None:
        return

    parentName = askParentName()
    if parentName is None:
        return

    subName = rs.GetString("Name of the sublayers", "Sublayer")
    if subName is None:
        return
    subName = subName.strip() or "Sublayer"

    parent = rs.AddLayer(parentName)
    layers = []
    for x in range(groups):
        # from light to dark red; 100.0 avoids the integer division of Python 2
        red = int(200 - 100.0 * x / max(groups - 1, 1))
        layers.append(rs.AddLayer(subName + str(x + 1), Color.FromArgb(255, red, 0, 0), parent=parent))

    ids = list(ids)
    random.shuffle(ids)
    for i, item in enumerate(ids):
        rs.ObjectLayer(item, layers[i % groups])

    rs.UnselectAllObjects()
    print("{} objects spread over {} sublayers of '{}'.".format(len(ids), groups, parentName))


if __name__ == "__main__":
    objects2sublayers()
