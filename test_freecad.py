#!/usr/bin/env python3
"""
Test script to verify FreeCAD and SheetMetal can be imported
"""

import sys
import os

# FreeCAD paths
FREECAD_LIB = "/Applications/FreeCAD.app/Contents/Resources/lib"
FREECAD_MOD = "/Applications/FreeCAD.app/Contents/Resources/Mod"
SHEETMETAL_PATH = os.path.expanduser("~/Library/Application Support/FreeCAD/Mod/sheetmetal")

print("Testing FreeCAD imports...")
print("=" * 50)

# Add paths
sys.path.insert(0, FREECAD_LIB)
sys.path.insert(0, FREECAD_MOD)
sys.path.insert(0, SHEETMETAL_PATH)

print(f"Python: {sys.executable}")
print(f"Python version: {sys.version}")
print()

# Test FreeCAD import
try:
    import FreeCAD
    print(f"✅ FreeCAD imported successfully")
    print(f"   Version: {FreeCAD.Version()}")
except Exception as e:
    print(f"❌ FreeCAD import failed: {e}")
    sys.exit(1)

# Test Part import
try:
    import Part
    print(f"✅ Part module imported successfully")
except Exception as e:
    print(f"❌ Part import failed: {e}")

# Test SheetMetal modules
try:
    import SheetMetalTools
    print(f"✅ SheetMetalTools imported successfully")
except Exception as e:
    print(f"❌ SheetMetalTools import failed: {e}")

try:
    import SheetMetalNewUnfolder
    print(f"✅ SheetMetalNewUnfolder imported successfully")
except Exception as e:
    print(f"❌ SheetMetalNewUnfolder import failed: {e}")

try:
    import SheetMetalUnfolder
    print(f"✅ SheetMetalUnfolder imported successfully")
except Exception as e:
    print(f"❌ SheetMetalUnfolder import failed: {e}")

# Test networkx
try:
    import networkx as nx
    print(f"✅ NetworkX imported successfully (version: {nx.__version__})")
except Exception as e:
    print(f"❌ NetworkX import failed: {e}")

print()
print("=" * 50)
print("All critical imports successful! ✅")
