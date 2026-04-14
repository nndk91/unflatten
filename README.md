# Sheet Metal Unfolding Calculator

A Streamlit-based GUI application for unfolding 3D sheet metal parts and calculating blank sizes, metal requirements, and scrap.

## Features

### Main App (`app.py`)
- 📁 **Upload STEP Files**: Import 3D sheet metal parts (.stp/.step)
- 📐 **Unfold 3D to 2D**: Uses FreeCAD's SheetMetal workbench
- ⚙️ **Customizable Parameters**:
  - Sheet thickness (manual input)
  - K-factor for bend allowance (default: 1.0)
  - Material margin for cutting
  - K-factor standard (ANSI/DIN)
  - Material presets for quick selection
- 📊 **Calculations**:
  - Blank size (flat pattern dimensions)
  - Metal size (with margins)
  - Scrap area and percentage
  - Bend count
  - Weight estimation (steel/aluminum)
- 💾 **Export Results**: JSON and CSV formats
- 📈 **Visual Indicators**: Progress bars, scrap ratio visualization

### Batch Processor (`batch_processor.py`)
- 📦 **Process Multiple Files**: Upload and process multiple STEP files at once
- 📊 **Summary Statistics**: Total metal area, scrap, average scrap percentage
- 💾 **Batch Export**: Export all results as CSV or JSON

## Requirements

- **FreeCAD**: Version 0.21 or later with Python 3.11
  - Download from: https://www.freecad.org/downloads.php
- **SheetMetal Workbench**: Must be installed via FreeCAD's Addon Manager
- **macOS/Linux/Windows**: Cross-platform support (paths configured in `config.py`)

## Quick Start

### 1. Install FreeCAD

```bash
# macOS with Homebrew:
brew install --cask freecad

# Or download from https://www.freecad.org/downloads.php
```

### 2. Install SheetMetal Workbench

1. Open FreeCAD
2. Go to `Tools → Addon Manager`
3. Search for "SheetMetal"
4. Install the workbench
5. Restart FreeCAD

### 3. Run the App

```bash
cd sheetmetal_unfold_app

# Using the unified launcher (recommended):
python3 run.py              # Run main app
python3 run.py batch        # Run batch processor
python3 run.py test         # Run tests
python3 run.py config       # Verify configuration

# Alternative methods:
./run_app.sh                # Shell script
python3 launcher.py         # Python launcher
```

The app will open in your browser at `http://localhost:8501`

## Usage

### Main App

1. **Start the app**: `python3 run.py`
2. **Upload a STEP file** (.stp or .step) of your sheet metal part
3. **Set parameters** in the sidebar:
   - Sheet Thickness (mm)
   - K-factor (0.0 to 2.0, default 1.0)
   - Material Margin (mm)
   - K-factor Standard (ANSI/DIN)
   - Or use Material Presets
4. Click **"Unfold & Calculate"**
5. View the **results** and **export** if needed

### Batch Processor

1. **Start the batch processor**: `python3 run.py batch`
2. **Upload multiple STEP files**
3. **Set common parameters** for all files
4. Click **"Process All Files"**
5. View **summary statistics** and **export** results

## K-Factor Reference

| K-Factor | Bend Line Position | Use Case |
|----------|-------------------|----------|
| 1.0 | Outer surface | Air bending, outer radius |
| 0.5 | Middle (neutral axis) | Theoretical neutral line |
| 0.0 | Inner surface | Coining, inner radius |

**Material Presets:**
- **Soft materials (Aluminum)**: K=0.33
- **Steel**: K=0.42
- **Hard materials**: K=0.50

## File Structure

```
sheetmetal_unfold_app/
├── app.py                 # Main Streamlit application
├── batch_processor.py     # Batch processing for multiple files
├── config.py              # Configuration (paths, defaults)
├── run.py                 # Unified launcher (recommended)
├── launcher.py            # Alternative Python launcher
├── run_app.sh             # Shell script launcher
├── requirements.txt       # Python dependencies
├── test_freecad.py        # Test FreeCAD imports
├── test_unfold.py         # Test unfolding with sample file
└── README.md              # This file
```

## Configuration

Edit `config.py` to customize paths for your system:

```python
# Example for custom FreeCAD location on macOS:
FREECAD_APP = "/Applications/FreeCAD-1.0.app"

# Example for Linux:
FREECAD_APP = "/usr/lib/freecad"
FREECAD_PYTHON = "/usr/bin/freecad-python3"

# Example for Windows:
FREECAD_APP = "C:/Program Files/FreeCAD 0.21"
FREECAD_PYTHON = "C:/Program Files/FreeCAD 0.21/bin/python.exe"
```

## How It Works

1. **File Import**: STEP file loaded into FreeCAD
2. **Face Detection**: Largest flat face identified as base for unfolding
3. **Unfolding**: SheetMetal algorithm flattens 3D part using K-factor
4. **Calculations**:
   - Bounding box → Blank dimensions
   - Blank + Margins → Metal size
   - Metal Area - Part Area → Scrap
5. **Export**: Results saved as JSON/CSV

## Troubleshooting

### "FreeCAD not found"
```bash
# Edit config.py to set correct path
FREECAD_APP = "/path/to/your/FreeCAD"
```

### "SheetMetal workbench not found"
- Install from FreeCAD's Addon Manager
- Default paths:
  - macOS: `~/Library/Application Support/FreeCAD/Mod/sheetmetal`
  - Linux: `~/.FreeCAD/Mod/sheetmetal`
  - Windows: `%APPDATA%/FreeCAD/Mod/sheetmetal`

### Import errors
- Use the launcher scripts which set up the environment correctly
- Run `python3 run.py test` to verify your setup

### Unfolding fails
- Part must be valid sheet metal with recognizable bends
- Try different K-factor values (0.3-0.6 typical for steel)
- Ensure STEP file contains a solid, not just surfaces

## Testing

```bash
# Verify FreeCAD and SheetMetal are properly installed
python3 run.py test

# Or run individual tests
/Applications/FreeCAD.app/Contents/Resources/bin/python test_freecad.py
/Applications/FreeCAD.app/Contents/Resources/bin/python test_unfold.py
```

## Command Reference

```bash
# Main application
python3 run.py
python3 run.py app

# Batch processor
python3 run.py batch

# Run tests
python3 run.py test

# Verify configuration
python3 run.py config
```

## Dependencies

- **FreeCAD**: LGPL-2.0-or-later
- **SheetMetal Workbench**: GPL-2.0-or-later
- **Streamlit**: Apache-2.0
- **Pandas**: BSD-3-Clause
- **NumPy**: BSD-3-Clause

## Support

- **This app**: Check configuration and paths
- **FreeCAD**: https://forum.freecad.org
- **SheetMetal Workbench**: https://github.com/shaise/FreeCAD_SheetMetal

## License

This application is provided as-is for educational and commercial use. Respect the licenses of the underlying software components.
