#!/usr/bin/env python3
"""
Test script to verify unfolding works with a sample STEP file
"""

import sys
import os

# FreeCAD paths
FREECAD_LIB = "/Applications/FreeCAD.app/Contents/Resources/lib"
FREECAD_MOD = "/Applications/FreeCAD.app/Contents/Resources/Mod"
SHEETMETAL_PATH = os.path.expanduser("~/Library/Application Support/FreeCAD/Mod/sheetmetal")

# Add paths
sys.path.insert(0, FREECAD_LIB)
sys.path.insert(0, FREECAD_MOD)
sys.path.insert(0, SHEETMETAL_PATH)

import FreeCAD
import Part
import SheetMetalTools
import SheetMetalNewUnfolder
from SheetMetalNewUnfolder import BendAllowanceCalculator, getUnfold

# Test file
TEST_FILE = "../new model  3D/FRA00000042.stp"

print("Testing Sheet Metal Unfolding...")
print("=" * 50)

if not os.path.exists(TEST_FILE):
    print(f"❌ Test file not found: {TEST_FILE}")
    sys.exit(1)

print(f"Loading: {TEST_FILE}")

# Create document
doc = FreeCAD.newDocument("TestUnfold")

# Import STEP
Part.insert(os.path.abspath(TEST_FILE), doc.Name)

# Find the shape object
shape_obj = None
for obj in doc.Objects:
    if hasattr(obj, 'Shape') and obj.Shape.Solids:
        shape_obj = obj
        break

if shape_obj is None:
    print("❌ No solid shape found!")
    FreeCAD.closeDocument(doc.Name)
    sys.exit(1)

print(f"✅ Loaded: {shape_obj.Label}")
print(f"   Volume: {shape_obj.Shape.Volume:.2f} mm³")
print(f"   Area: {shape_obj.Shape.Area:.2f} mm²")
print(f"   Faces: {len(shape_obj.Shape.Faces)}")

# Find largest face
faces = shape_obj.Shape.Faces
largest_face_idx = 0
largest_area = 0
for i, face in enumerate(faces):
    area = face.Area
    if area > largest_area:
        largest_area = area
        largest_face_idx = i

base_face_name = f"Face{largest_face_idx + 1}"
print(f"   Base Face: {base_face_name} (Area: {largest_area:.2f} mm²)")

# Test unfolding with K-factor = 1.0
print()
print("Unfolding with K-factor = 1.0...")

bac = BendAllowanceCalculator.from_single_value(1.0, "ansi")

try:
    sel_face, unfolded_shape, bend_lines, root_normal, bend_infodata = getUnfold(
        bac, shape_obj, base_face_name
    )
    
    if unfolded_shape is None:
        print("❌ Unfolding returned None - part may not be sheet metal")
    else:
        bbox = unfolded_shape.BoundBox
        print(f"✅ Unfolding successful!")
        print(f"   Blank Length: {bbox.XLength:.2f} mm")
        print(f"   Blank Width: {bbox.YLength:.2f} mm")
        print(f"   Blank Area: {bbox.XLength * bbox.YLength:.2f} mm²")
        print(f"   Unfolded Area: {unfolded_shape.Area:.2f} mm²")
        bend_count = len(bend_lines.Edges) if bend_lines and hasattr(bend_lines, 'Edges') else 0
        print(f"   Bend Lines: {bend_count}")
        
except Exception as e:
    print(f"❌ Unfolding failed: {e}")
    import traceback
    traceback.print_exc()

# Cleanup
FreeCAD.closeDocument(doc.Name)
print()
print("=" * 50)
print("Test completed!")
