#!/bin/bash

# Sheet Metal Unfolding App Launcher
# This script sets up the environment and launches the Streamlit app

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# FreeCAD paths
FREECAD_APP="/Applications/FreeCAD.app"
FREECAD_PYTHON="$FREECAD_APP/Contents/Resources/bin/python"
FREECAD_LIB="$FREECAD_APP/Contents/Resources/lib"
FREECAD_MOD="$FREECAD_APP/Contents/Resources/Mod"
SHEETMETAL_PATH="$HOME/Library/Application Support/FreeCAD/Mod/sheetmetal"

# Check if FreeCAD is installed
if [ ! -d "$FREECAD_APP" ]; then
    echo "❌ Error: FreeCAD not found at $FREECAD_APP"
    echo "Please install FreeCAD from https://www.freecad.org/downloads.php"
    exit 1
fi

# Check if SheetMetal workbench is installed
if [ ! -d "$SHEETMETAL_PATH" ]; then
    echo "❌ Error: SheetMetal workbench not found at $SHEETMETAL_PATH"
    echo "Please install the SheetMetal workbench from FreeCAD's Addon Manager"
    exit 1
fi

echo "✅ FreeCAD found at: $FREECAD_APP"
echo "✅ SheetMetal workbench found"
echo "🚀 Starting Sheet Metal Unfolding App..."

# Set Python path to include necessary directories
export PYTHONPATH="$FREECAD_LIB:$FREECAD_MOD:$SHEETMETAL_PATH:$PYTHONPATH"

# Set DYLD_LIBRARY_PATH for macOS libraries
export DYLD_LIBRARY_PATH="$FREECAD_LIB:$DYLD_LIBRARY_PATH"

# Change to script directory
cd "$SCRIPT_DIR"

# Install required packages using FreeCAD's Python if needed
"$FREECAD_PYTHON" -c "import streamlit" 2>/dev/null || {
    echo "📦 Installing Streamlit (this may take a moment)..."
    "$FREECAD_PYTHON" -m pip install streamlit pandas numpy
}

# Run the Streamlit app
exec "$FREECAD_PYTHON" -m streamlit run app.py "$@"
