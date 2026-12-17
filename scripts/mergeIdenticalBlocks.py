#! python 2
# -*- coding: utf-8 -*-

"""
mergeIdenticalBlocks.py
Finds block definitions with the same content and merges them into one.
A tolerance sets how far two blocks may differ and still be merged: with the
document tolerance only identical blocks merge, with a larger value blocks that
differ by up to that distance merge too and take the shape of the kept block.
Every instance (top level and nested inside other blocks) is re-pointed to the
surviving definition and keeps its layer, name, colour, groups and user text.
Optionally also merges definitions that are mirrored copies of each other.
Skips reference and linked blocks. Prints a report and asks before changing anything.
Written by simone fagini as part of Fluo-for-Rhino (https://github.com/simonefagini/Fluo-for-Rhino/)
Originally written in January 2026
Reworked and vibe coded with Claude by Anthropic November 2026, GPL3.0
"""

import hashlib
import math

import rhinoscriptsyntax as rs
import scriptcontext as sc
import Rhino
import System

RG = Rhino.Geometry
RD = Rhino.DocObjects


class Unsupported(Exception):
    """Raised for geometry that cannot be compared reliably."""
    pass


def quantize(value, step):
    # integers avoid the -0.0 / 0.0 mismatch that round() produces
    return int(round(value / step))


def digestOf(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def isEditable(idef):
    return (idef is not None
            and not idef.IsDeleted
            and not idef.IsReference
            and idef.UpdateType == RD.InstanceDefinitionUpdateType.Static)


# ---------------------------------------------------------------------------
# Describing a definition
#
# A description is a list with one item per object:
#   (kind, points, lengths, carried)
# kind     what the object is, without coordinates (type, degree, counts,
#          text, layer...). Two objects can only match if this is equal.
# points   every coordinate that defines the shape, in block coordinates.
# lengths  other values measured in model units (curve knots).
# carried  deviation already introduced by a merged nested block.
# ---------------------------------------------------------------------------

class Describer(object):

    def __init__(self, match_attributes, resolve):
        self.match_attributes = match_attributes
        self.resolve = resolve   # idef -> (kept idef, mirror or None, deviation)
        self.cache = {}          # idef index -> description (untransformed)
        self.boxes = {}          # idef index -> bounding box corners
        self.failed = {}         # idef index -> reason

    def pt(self, point, xf):
        if xf is not None:
            point = xf * point
        return (point.X, point.Y, point.Z)

    def attrs(self, a):
        colour = a.ObjectColor.ToArgb() if a.ColorSource == RD.ObjectColorSource.ColorFromObject else 0
        material = a.MaterialIndex if a.MaterialSource == RD.ObjectMaterialSource.MaterialFromObject else -1
        linetype = a.LinetypeIndex if a.LinetypeSource == RD.ObjectLinetypeSource.LinetypeFromObject else -1
        return (a.LayerIndex,
                int(a.ColorSource), colour,
                int(a.MaterialSource), material,
                int(a.LinetypeSource), linetype)

    # --- geometry ---------------------------------------------------------

    def curve(self, crv, xf):
        nc = crv.ToNurbsCurve()
        if nc is None:
            raise Unsupported("curve without NURBS form")
        points = []
        weights = []
        for i in range(nc.Points.Count):
            cp = nc.Points[i]
            points.append(self.pt(cp.Location, xf))
            weights.append(quantize(cp.Weight, 1e-6))

        knots = [nc.Knots[i] for i in range(nc.Knots.Count)]
        # how many times each knot repeats: kinks and ends, independent of size
        pattern = []
        for i, k in enumerate(knots):
            if i > 0 and abs(k - knots[i - 1]) <= 1e-9 * max(1.0, abs(k)):
                pattern[-1] += 1
            else:
                pattern.append(1)

        lengths = []
        if nc.Degree > 1 and len(knots) > 1:
            # knot spacing shapes a curved curve. Scaled to the control
            # polygon so it is compared in model units like the points are.
            polygon = 0.0
            for i in range(1, len(points)):
                polygon += math.sqrt(sum((points[i][j] - points[i - 1][j]) ** 2 for j in range(3)))
            span = (knots[-1] - knots[0]) or 1.0
            lengths = [(k - knots[0]) / span * polygon for k in knots]

        return ("crv", nc.Degree, len(points), weights, pattern), points, lengths

    def brep(self, brep, xf):
        if brep is None:
            raise Unsupported("surface without Brep form")
        points = [self.pt(v.Location, xf) for v in brep.Vertices]
        for e in brep.Edges:
            # start / middle / end in 3D pins down the trimming
            points.append(self.pt(e.PointAtStart, xf))
            points.append(self.pt(e.PointAt(e.Domain.Mid), xf))
            points.append(self.pt(e.PointAtEnd, xf))
        faces = []
        for f in brep.Faces:
            ns = f.ToNurbsSurface()
            if ns is None:
                raise Unsupported("face without NURBS form")
            cvs = ns.Points
            weights = []
            for u in range(cvs.CountU):
                for v in range(cvs.CountV):
                    cp = cvs.GetControlPoint(u, v)
                    points.append(self.pt(cp.Location, xf))
                    weights.append(quantize(cp.Weight, 1e-6))
            faces.append((ns.Degree(0), ns.Degree(1), cvs.CountU, cvs.CountV, weights))
        return ("brep", brep.Vertices.Count, brep.Edges.Count, faces), points, []

    def mesh(self, mesh, xf, name="mesh"):
        points = [self.pt(p, xf) for p in mesh.Vertices.ToPoint3dArray()]
        faces = []
        for i in range(mesh.Faces.Count):
            f = mesh.Faces[i]
            # sorted: a mirror flips the winding, the face is still the same face
            faces.append(tuple(sorted(set((f.A, f.B, f.C, f.D)))))
        return (name, len(points), faces), points, []

    def corners(self, idef):
        """Corners of the box around everything in a definition."""
        key = idef.Index
        if key not in self.boxes:
            pts = [p for item in self.describe(idef) for p in item[1]]
            if pts:
                lo = [min(p[i] for p in pts) for i in range(3)]
                hi = [max(p[i] for p in pts) for i in range(3)]
                self.boxes[key] = [RG.Point3d(x, y, z)
                                   for x in (lo[0], hi[0])
                                   for y in (lo[1], hi[1])
                                   for z in (lo[2], hi[2])]
            else:
                self.boxes[key] = [RG.Point3d(0, 0, 0)]
        return self.boxes[key]

    def nested(self, rh_obj, xf):
        child = rh_obj.InstanceDefinition
        if child is None:
            raise Unsupported("nested block without definition")
        # the child may already be merged into another definition
        kept, child_mirror, child_deviation = self.resolve(child)
        t = rh_obj.InstanceXform
        if child_mirror is not None:
            t = t * child_mirror
        if xf is not None:
            t = xf * t
        # where the kept child's box lands says everything about the placement:
        # if the corners agree within tolerance, so does all of its content
        points = [self.pt(c, t) for c in self.corners(kept)]
        scale = max(math.sqrt(t[0, c] ** 2 + t[1, c] ** 2 + t[2, c] ** 2) for c in range(3))
        return ("inst", kept.Index), points, [], child_deviation * scale

    def item(self, rh_obj, xf):
        geo = rh_obj.Geometry
        carried = 0.0
        lengths = []

        if isinstance(rh_obj, RD.InstanceObject):
            kind, points, lengths, carried = self.nested(rh_obj, xf)
        elif isinstance(geo, RG.Curve):
            kind, points, lengths = self.curve(geo, xf)
        elif isinstance(geo, RG.Brep):
            kind, points, lengths = self.brep(geo, xf)
        elif isinstance(geo, RG.Surface):            # includes Extrusion
            kind, points, lengths = self.brep(geo.ToBrep(), xf)
        elif isinstance(geo, RG.Mesh):
            kind, points, lengths = self.mesh(geo, xf)
        elif isinstance(geo, RG.Point):
            kind, points = "pt", [self.pt(geo.Location, xf)]
        elif isinstance(geo, RG.PointCloud):
            points = [self.pt(p, xf) for p in geo.GetPoints()]
            kind = ("cloud", len(points))
        elif isinstance(geo, RG.TextDot):
            kind, points = ("dot", geo.Text), [self.pt(geo.Point, xf)]
        elif isinstance(geo, RG.Hatch):
            kinds, points = [], []
            for c in list(geo.Get3dCurves(True)) + list(geo.Get3dCurves(False)):
                k, p, l = self.curve(c, xf)
                kinds.append(k)
                points.extend(p)
                lengths.extend(l)
            kind = ("hatch", geo.PatternIndex,
                    quantize(geo.PatternRotation, 1e-6), quantize(geo.PatternScale, 1e-6), kinds)
        elif isinstance(geo, RG.AnnotationBase):     # text, dimensions, leaders
            plane = geo.Plane
            bb = geo.GetBoundingBox(xf) if xf is not None else geo.GetBoundingBox(True)
            kind = ("ann", type(geo).__name__, geo.PlainText, quantize(geo.TextHeight, 1e-6))
            points = [self.pt(plane.Origin, xf),
                      self.pt(plane.Origin + plane.XAxis, xf),
                      self.pt(plane.Origin + plane.YAxis, xf),
                      self.pt(bb.Min, None), self.pt(bb.Max, None)]
        else:
            subd_type = getattr(RG, "SubD", None)    # Rhino 7+
            if subd_type is None or not isinstance(geo, subd_type):
                # anything else (lights, clipping planes, ...) is never guessed at
                raise Unsupported(type(geo).__name__)
            net = RG.Mesh.CreateFromSubDControlNet(geo)
            if net is None:
                raise Unsupported("SubD without control net")
            kind, points, lengths = self.mesh(net, xf, "subd")

        if self.match_attributes:
            kind = (kind, self.attrs(rh_obj.Attributes))
        return (digestOf(repr(kind)), points, lengths, carried)

    def describe(self, idef, xf=None):
        key = idef.Index
        if key in self.failed:
            raise Unsupported(self.failed[key])
        if xf is None and key in self.cache:
            return self.cache[key]
        try:
            description = [self.item(rh_obj, xf) for rh_obj in idef.GetObjects()]
        except Unsupported as e:
            self.failed[key] = str(e)
            raise
        if xf is None:
            self.cache[key] = description
        return description


# ---------------------------------------------------------------------------
# Measuring how far two descriptions are apart
# ---------------------------------------------------------------------------

def itemDeviation(a, b, limit):
    """Largest distance between two matching objects, None if above limit."""
    if len(a[1]) != len(b[1]) or len(a[2]) != len(b[2]):
        return None
    room = limit - a[3]
    if room < 0:
        return None
    room2 = room * room
    worst2 = 0.0
    for p, q in zip(a[1], b[1]):
        d2 = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2
        if d2 > room2:
            return None
        if d2 > worst2:
            worst2 = d2
    worst = math.sqrt(worst2)
    for p, q in zip(a[2], b[2]):
        d = abs(p - q)
        if d > room:
            return None
        if d > worst:
            worst = d
    return worst + a[3]


def deviation(candidate, target, limit):
    """
    How far a definition is from another: the largest distance any of its
    defining points would move if it were replaced. None if above limit.
    """
    if len(candidate) != len(target):
        return None

    # usual case: a copy keeps its objects in the same order
    worst = 0.0
    for a, b in zip(candidate, target):
        d = itemDeviation(a, b, limit) if a[0] == b[0] else None
        if d is None:
            break
        worst = max(worst, d)
    else:
        return worst

    # otherwise pair each object with the closest one of the same kind
    pool = {}
    for b in target:
        pool.setdefault(b[0], []).append(b)
    worst = 0.0
    for a in candidate:
        best = None
        options = pool.get(a[0], [])
        for j, b in enumerate(options):
            d = itemDeviation(a, b, limit)
            if d is not None and (best is None or d < best[0]):
                best = (d, j)
        if best is None:
            return None
        options.pop(best[1])
        worst = max(worst, best[0])
    return worst


# ---------------------------------------------------------------------------
# Grouping
# ---------------------------------------------------------------------------

def mirrorTransforms():
    o = RG.Point3d.Origin
    return [("mirrored in X", RG.Transform.Mirror(o, RG.Vector3d.XAxis)),
            ("mirrored in Y", RG.Transform.Mirror(o, RG.Vector3d.YAxis)),
            ("mirrored in Z", RG.Transform.Mirror(o, RG.Vector3d.ZAxis))]


def nestingDepth(idef, memo):
    key = idef.Index
    if key not in memo:
        memo[key] = 0   # also stops a circular reference, should one exist
        deepest = 0
        for rh_obj in idef.GetObjects():
            if isinstance(rh_obj, RD.InstanceObject) and rh_obj.InstanceDefinition is not None:
                deepest = max(deepest, 1 + nestingDepth(rh_obj.InstanceDefinition, memo))
        memo[key] = deepest
    return memo[key]


def findGroups(idefs, tolerance, match_attributes, mirrored):
    """
    Returns (plans, describer). plans is a list of
    (kept, [(duplicate, mirror transform or None, label, deviation), ...]).

    The kept definition is the one with most instances, then the shortest name.
    Every duplicate is measured against the kept definition itself, never
    against another duplicate, so nothing drifts further than the tolerance.
    """
    merged = {}   # idef index -> (kept idef, mirror, deviation)

    def resolve(idef):
        return merged.get(idef.Index, (idef, None, 0.0))

    def rank(idef):
        return (-len(idef.GetReferences(1)), len(idef.Name), idef.Name)

    describer = Describer(match_attributes, resolve)
    mirrors = mirrorTransforms() if mirrored else []

    # blocks without nested blocks first: a parent can only be compared
    # once it is known which of its children are the same
    memo = {}
    levels = {}
    for idef in idefs:
        levels.setdefault(nestingDepth(idef, memo), []).append(idef)

    plans = {}
    order = []
    for level in sorted(levels):
        # same kinds of objects -> worth comparing point by point
        buckets = {}
        for idef in sorted(levels[level], key=rank):
            try:
                description = describer.describe(idef)
            except Unsupported:
                continue
            signature = digestOf("|".join(sorted(item[0] for item in description)))
            buckets.setdefault(signature, []).append(idef)

        for signature in buckets:
            keepers = []   # (idef, [(label, mirror, description), ...])
            for idef in buckets[signature]:
                description = describer.describe(idef)
                best = None
                for kept, variants in keepers:
                    for label, m, target in variants:
                        d = deviation(description, target, tolerance)
                        if d is not None and (best is None or d < best[0]):
                            best = (d, kept, m, label)
                if best is None:
                    variants = [("", None, description)]
                    for label, m in mirrors:
                        variants.append((label, m, describer.describe(idef, m)))
                    keepers.append((idef, variants))
                else:
                    d, kept, m, label = best
                    merged[idef.Index] = (kept, m, d)
                    if kept.Index not in plans:
                        plans[kept.Index] = (kept, [])
                        order.append(kept.Index)
                    plans[kept.Index][1].append((idef, m, label, d))

    return [plans[i] for i in order], describer


# ---------------------------------------------------------------------------
# Changing the document
# ---------------------------------------------------------------------------

def repointNested(redirect):
    """Rewrites every editable definition that contains a redirected block."""
    doc = sc.doc
    changed = 0
    for idef in doc.InstanceDefinitions.GetList(True):
        rh_objects = idef.GetObjects()
        if not rh_objects or not isEditable(idef):
            continue

        targets = []
        for rh_obj in rh_objects:
            target = None
            if isinstance(rh_obj, RD.InstanceObject) and rh_obj.InstanceDefinition is not None:
                target = redirect.get(rh_obj.InstanceDefinition.Index)
            targets.append(target)
        if not any(targets):
            continue

        geometry = System.Collections.Generic.List[RG.GeometryBase]()
        attributes = System.Collections.Generic.List[RD.ObjectAttributes]()
        for rh_obj, target in zip(rh_objects, targets):
            if target is None:
                geometry.Add(rh_obj.Geometry.Duplicate())
            else:
                kept, m = target
                xf = rh_obj.InstanceXform
                if m is not None:
                    xf = xf * m
                geometry.Add(RG.InstanceReferenceGeometry(kept.Id, xf))
            attributes.Add(rh_obj.Attributes.Duplicate())

        if doc.InstanceDefinitions.ModifyGeometry(idef.Index, geometry, attributes):
            changed += 1
    return changed


def repointInstance(inst, kept, m):
    """Points one top level instance at the kept definition."""
    doc = sc.doc

    # not mirrored: swap the definition in place, the object keeps its id
    if m is None and hasattr(doc.Objects, "ReplaceInstanceObject"):
        if doc.Objects.ReplaceInstanceObject(inst.Id, kept.Index):
            return True

    # mirrored (or older Rhino): new instance with the old attributes
    xf = inst.InstanceXform
    if m is not None:
        xf = xf * m
    new_id = doc.Objects.AddInstanceObject(kept.Index, xf, inst.Attributes.Duplicate())
    if new_id == System.Guid.Empty:
        return False
    if doc.Objects.Delete(inst, True, True):
        return True
    doc.Objects.Delete(new_id, True)   # could not remove the old one: undo the add
    return False


def applyPlans(plans):
    doc = sc.doc
    redirect = {}
    for kept, duplicates in plans:
        for idef, m, _, _ in duplicates:
            redirect[idef.Index] = (kept, m)

    merged = 0
    instances = 0
    still_used = []

    undo = doc.BeginUndoRecord("mergeIdenticalBlocks")
    rs.EnableRedraw(False)
    try:
        repointNested(redirect)

        for kept, duplicates in plans:
            for idef, m, _, _ in duplicates:
                name = idef.Name
                for inst in idef.GetReferences(0):
                    if repointInstance(inst, kept, m):
                        instances += 1

                # only delete a definition that nothing points to any more
                if len(idef.GetReferences(1)) == 0 and len(idef.GetContainers()) == 0 \
                        and doc.InstanceDefinitions.Delete(idef.Index, True, True):
                    merged += 1
                else:
                    still_used.append(name)
    finally:
        rs.EnableRedraw(True)
        if undo:
            doc.EndUndoRecord(undo)
        doc.Views.Redraw()

    return merged, instances, still_used


def mergeIdenticalBlocks():
    idefs = [i for i in sc.doc.InstanceDefinitions.GetList(True)
             if isEditable(i) and i.ObjectCount > 0]
    if len(idefs) < 2:
        print("Not enough editable blocks to compare.")
        return

    exact = sc.doc.ModelAbsoluteTolerance
    tolerance = rs.GetReal("Largest difference to merge, in model units "
                           "(document tolerance = identical only)", exact, 0.0)
    if tolerance is None:
        return
    tolerance = max(tolerance, exact)

    options = rs.GetBoolean("Merge identical blocks",
                            (("Mirrored", "Ignore", "Merge"),
                             ("LayersAndColours", "Ignore", "Match")),
                            (False, True))
    if options is None:
        return
    mirrored, match_attributes = options

    print("Analysing {} blocks...".format(len(idefs)))
    plans, describer = findGroups(idefs, tolerance, match_attributes, mirrored)

    skipped = [i for i in idefs if i.Index in describer.failed]
    if skipped:
        print("Left alone ({} blocks with content that cannot be compared):".format(len(skipped)))
        for idef in skipped:
            print("  " + idef.Name + " (" + describer.failed[idef.Index] + ")")

    if not plans:
        print("No matching blocks found.")
        return

    total = 0
    changing = 0
    print("=== Matching blocks ===")
    for kept, duplicates in plans:
        print("Keep '" + kept.Name + "', merge into it:")
        for idef, _, label, d in duplicates:
            total += 1
            count = len(idef.GetReferences(1))
            line = "  - " + idef.Name + " ({} instance{})".format(count, "" if count == 1 else "s")
            if label:
                line += ", " + label
            if d > exact:
                changing += 1
                line += ", differs by {:.4g}".format(d)
            print(line)
    if changing:
        print("{} of these are not identical: their instances will take the "
              "shape of the kept block.".format(changing))

    answer = rs.GetString("Merge {} blocks into {}?".format(total, len(plans)),
                          "No", ["Yes", "No"])
    if answer != "Yes":
        print("Nothing changed.")
        return

    merged, instances, still_used = applyPlans(plans)

    print("Merged {} blocks, re-pointed {} instances.".format(merged, instances))
    if still_used:
        print("Still in use, not deleted ({}):".format(len(still_used)))
        for name in still_used:
            print("  " + name)


if __name__ == "__main__":
    mergeIdenticalBlocks()
