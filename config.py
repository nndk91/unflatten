#!/usr/bin/env python3
"""
Configuration file for Sheet Metal Unfolding App
Modify these paths to match your system setup
"""

import os
import platform

# Detect operating system
SYSTEM = platform.system()

# Default paths for different operating systems
if SYSTEM == "Darwin":  # macOS
    FREECAD_APP = "/Applications/FreeCAD.app"
    FREECAD_LIB = f"{FREECAD_APP}/Contents/Resources/lib"
    FREECAD_MOD = f"{FREECAD_APP}/Contents/Resources/Mod"
    FREECAD_BIN = f"{FREECAD_APP}/Contents/Resources/bin"
    FREECAD_PYTHON = f"{FREECAD_BIN}/python"
    SHEETMETAL_PATH = os.path.expanduser("~/Library/Application Support/FreeCAD/Mod/sheetmetal")

elif SYSTEM == "Linux":
    # Common Linux paths - adjust as needed
    FREECAD_PATHS = [
        "/usr/lib/freecad",
        "/usr/lib64/freecad",
        "/opt/freecad",
        os.path.expanduser("~/freecad")
    ]
    
    # Find existing FreeCAD installation
    FREECAD_APP = None
    for path in FREECAD_PATHS:
        if os.path.exists(path):
            FREECAD_APP = path
            break
    
    if FREECAD_APP is None:
        FREECAD_APP = "/usr/lib/freecad"  # Default fallback
    
    FREECAD_LIB = f"{FREECAD_APP}/lib"
    FREECAD_MOD = f"{FREECAD_APP}/Mod"
    FREECAD_BIN = f"{FREECAD_APP}/bin"
    FREECAD_PYTHON = "/usr/bin/python3-freecad"  # Or "freecad-python3"
    SHEETMETAL_PATH = os.path.expanduser("~/.FreeCAD/Mod/sheetmetal")

elif SYSTEM == "Windows":
    # Common Windows paths - adjust as needed
    FREECAD_PATHS = [
        "C:/Program Files/FreeCAD 1.0",
        "C:/Program Files/FreeCAD 0.21",
        "C:/Program Files/FreeCAD 0.20",
        "C:/Program Files (x86)/FreeCAD",
    ]
    
    # Find existing FreeCAD installation
    FREECAD_APP = None
    for path in FREECAD_PATHS:
        if os.path.exists(path):
            FREECAD_APP = path
            break
    
    if FREECAD_APP is None:
        FREECAD_APP = "C:/Program Files/FreeCAD 0.21"  # Default fallback
    
    FREECAD_LIB = f"{FREECAD_APP}/lib"
    FREECAD_MOD = f"{FREECAD_APP}/Mod"
    FREECAD_BIN = f"{FREECAD_APP}/bin"
    FREECAD_PYTHON = f"{FREECAD_BIN}/python.exe"
    SHEETMETAL_PATH = os.path.expanduser("~/AppData/Roaming/FreeCAD/Mod/sheetmetal")

else:
    raise RuntimeError(f"Unsupported operating system: {SYSTEM}")

# Default processing parameters
DEFAULT_THICKNESS = 1.0  # mm
DEFAULT_K_FACTOR = 1.0
DEFAULT_MARGIN = 5.0  # mm
DEFAULT_K_FACTOR_STANDARD = "ansi"  # or "din"

# Material presets (K-factor values)
MATERIAL_PRESETS = {
    "Custom": {"k_factor": 1.0, "description": "User-defined"},
    "Steel (soft)": {"k_factor": 0.42, "description": "Mild steel"},
    "Steel (hard)": {"k_factor": 0.50, "description": "Harder steel grades"},
    "Aluminum": {"k_factor": 0.33, "description": "Aluminum alloys"},
    "Stainless Steel": {"k_factor": 0.50, "description": "Stainless steel"},
    "Copper": {"k_factor": 0.33, "description": "Copper and brass"},
}

# Material densities (g/cm³) for weight calculation
MATERIAL_DENSITIES = {
    "Steel": 7.85,
    "Aluminum": 2.70,
    "Stainless Steel": 8.00,
    "Copper": 8.96,
    "Brass": 8.40,
}


def get_freecad_paths():
    """Return a dictionary of FreeCAD paths"""
    return {
        "app": FREECAD_APP,
        "lib": FREECAD_LIB,
        "mod": FREECAD_MOD,
        "bin": FREECAD_BIN,
        "python": FREECAD_PYTHON,
        "sheetmetal": SHEETMETAL_PATH,
    }


def setup_python_path():
    """Add FreeCAD paths to sys.path"""
    import sys
    
    paths = [FREECAD_LIB, FREECAD_MOD, SHEETMETAL_PATH]
    for path in paths:
        if path not in sys.path:
            sys.path.insert(0, path)
    
    return paths


def verify_installation():
    """Verify that FreeCAD and SheetMetal are installed"""
    errors = []
    
    if not os.path.exists(FREECAD_APP):
        errors.append(f"FreeCAD not found at: {FREECAD_APP}")
    
    if not os.path.exists(FREECAD_LIB):
        errors.append(f"FreeCAD lib not found at: {FREECAD_LIB}")
    
    if not os.path.exists(SHEETMETAL_PATH):
        errors.append(f"SheetMetal workbench not found at: {SHEETMETAL_PATH}")
    
    if not os.path.exists(FREECAD_PYTHON):
        errors.append(f"FreeCAD Python not found at: {FREECAD_PYTHON}")
    
    return errors


if __name__ == "__main__":
    print(f"Operating System: {SYSTEM}")
    print(f"FreeCAD App: {FREECAD_APP}")
    print(f"FreeCAD Lib: {FREECAD_LIB}")
    print(f"FreeCAD Python: {FREECAD_PYTHON}")
    print(f"SheetMetal Path: {SHEETMETAL_PATH}")
    print()
    
    errors = verify_installation()
    if errors:
        print("❌ Errors found:")
        for err in errors:
            print(f"  - {err}")
    else:
        print("✅ All paths verified successfully!")
