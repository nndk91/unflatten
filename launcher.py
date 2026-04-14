#!/usr/bin/env python3
"""
Launcher script for Sheet Metal Unfolding App
This script properly initializes FreeCAD environment before running Streamlit
"""

import sys
import os
import subprocess

def setup_freecad_env():
    """Set up environment variables for FreeCAD"""
    
    # FreeCAD paths
    freecad_app = "/Applications/FreeCAD.app"
    freecad_python = f"{freecad_app}/Contents/Resources/bin/python"
    freecad_lib = f"{freecad_app}/Contents/Resources/lib"
    freecad_mod = f"{freecad_app}/Contents/Resources/Mod"
    sheetmetal_path = os.path.expanduser("~/Library/Application Support/FreeCAD/Mod/sheetmetal")
    
    # Check FreeCAD installation
    if not os.path.exists(freecad_app):
        print(f"❌ Error: FreeCAD not found at {freecad_app}")
        print("Please install FreeCAD from https://www.freecad.org/downloads.php")
        sys.exit(1)
    
    if not os.path.exists(sheetmetal_path):
        print(f"❌ Error: SheetMetal workbench not found at {sheetmetal_path}")
        print("Please install the SheetMetal workbench from FreeCAD's Addon Manager:")
        print("  1. Open FreeCAD")
        print("  2. Go to Tools → Addon Manager")
        print("  3. Search for 'SheetMetal' and install it")
        sys.exit(1)
    
    # Set environment variables
    env = os.environ.copy()
    
    # Update PYTHONPATH
    python_paths = [freecad_lib, freecad_mod, sheetmetal_path]
    current_pythonpath = env.get('PYTHONPATH', '')
    if current_pythonpath:
        python_paths.append(current_pythonpath)
    env['PYTHONPATH'] = ':'.join(python_paths)
    
    # Update DYLD_LIBRARY_PATH (macOS)
    current_ld_path = env.get('DYLD_LIBRARY_PATH', '')
    if current_ld_path:
        env['DYLD_LIBRARY_PATH'] = f"{freecad_lib}:{current_ld_path}"
    else:
        env['DYLD_LIBRARY_PATH'] = freecad_lib
    
    return freecad_python, env

def install_dependencies(python_exe):
    """Install required packages using FreeCAD's Python"""
    packages = ['streamlit', 'pandas', 'numpy']
    
    for pkg in packages:
        try:
            subprocess.run(
                [python_exe, '-c', f'import {pkg}'],
                capture_output=True,
                check=True
            )
        except subprocess.CalledProcessError:
            print(f"📦 Installing {pkg}...")
            subprocess.run([python_exe, '-m', 'pip', 'install', pkg], check=False)

def main():
    """Main entry point"""
    print("🔧 Sheet Metal Unfolding App Launcher")
    print("=" * 50)
    
    # Setup environment
    python_exe, env = setup_freecad_env()
    print(f"✅ FreeCAD Python: {python_exe}")
    
    # Install dependencies
    print("📦 Checking dependencies...")
    install_dependencies(python_exe)
    
    # Get script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    app_path = os.path.join(script_dir, 'app.py')
    
    # Build command
    cmd = [python_exe, '-m', 'streamlit', 'run', app_path] + sys.argv[1:]
    
    print("🚀 Starting Streamlit app...")
    print("-" * 50)
    
    # Run the app
    subprocess.run(cmd, env=env)

if __name__ == '__main__':
    main()
