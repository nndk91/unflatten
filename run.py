#!/usr/bin/env python3
"""
Unified launcher for Sheet Metal Unfolding App
Usage: python run.py [app|batch|test|config]
"""

import sys
import os
import subprocess
import argparse

# Add current directory to path for importing config
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def main():
    parser = argparse.ArgumentParser(
        description="Sheet Metal Unfolding App Launcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py              # Run main app (default)
  python run.py app          # Run main app
  python run.py batch        # Run batch processor
  python run.py test         # Run tests
  python run.py config       # Verify configuration
        """
    )
    parser.add_argument(
        "command",
        nargs="?",
        default="app",
        choices=["app", "batch", "test", "config"],
        help="Command to run (default: app)"
    )
    
    args = parser.parse_args()
    
    # Import config
    try:
        import config
    except ImportError:
        print("❌ Error: config.py not found")
        sys.exit(1)
    
    # Verify installation
    if args.command == "config":
        print("Verifying configuration...")
        print("=" * 50)
        config.verify_installation()
        sys.exit(0)
    
    errors = config.verify_installation()
    if errors:
        print("❌ Configuration errors found:")
        for err in errors:
            print(f"  - {err}")
        print()
        print("Please edit config.py to set the correct paths for your system.")
        sys.exit(1)
    
    # Get FreeCAD Python
    python_exe = config.FREECAD_PYTHON
    
    # Setup environment
    env = os.environ.copy()
    
    # Update PYTHONPATH
    python_paths = [config.FREECAD_LIB, config.FREECAD_MOD, config.SHEETMETAL_PATH]
    current_pythonpath = env.get('PYTHONPATH', '')
    if current_pythonpath:
        python_paths.append(current_pythonpath)
    env['PYTHONPATH'] = os.pathsep.join(python_paths)
    
    # Update library path (platform-specific)
    if config.SYSTEM == "Darwin":  # macOS
        lib_path_var = 'DYLD_LIBRARY_PATH'
    elif config.SYSTEM == "Linux":
        lib_path_var = 'LD_LIBRARY_PATH'
    elif config.SYSTEM == "Windows":
        lib_path_var = 'PATH'
    else:
        lib_path_var = None
    
    if lib_path_var:
        current_lib_path = env.get(lib_path_var, '')
        if current_lib_path:
            env[lib_path_var] = f"{config.FREECAD_LIB}{os.pathsep}{current_lib_path}"
        else:
            env[lib_path_var] = config.FREECAD_LIB
    
    # Get script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Determine which app to run
    if args.command == "app":
        app_file = "app.py"
        print("🚀 Starting Sheet Metal Unfolding App...")
    elif args.command == "batch":
        app_file = "batch_processor.py"
        print("🚀 Starting Batch Processor...")
    elif args.command == "test":
        # Run tests
        print("🧪 Running tests...")
        print("=" * 50)
        print("\n1. Testing FreeCAD imports...")
        result = subprocess.run(
            [python_exe, os.path.join(script_dir, "test_freecad.py")],
            env=env,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        if result.returncode != 0:
            print(result.stderr)
            sys.exit(1)
        
        print("\n2. Testing unfolding...")
        result = subprocess.run(
            [python_exe, os.path.join(script_dir, "test_unfold.py")],
            env=env,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        if result.returncode != 0:
            print(result.stderr)
            sys.exit(1)
        
        print("\n✅ All tests passed!")
        sys.exit(0)
    
    app_path = os.path.join(script_dir, app_file)
    
    # Check if streamlit is installed
    try:
        subprocess.run(
            [python_exe, "-c", "import streamlit"],
            env=env,
            capture_output=True,
            check=True
        )
    except subprocess.CalledProcessError:
        print("📦 Installing required packages (streamlit, pandas, numpy)...")
        subprocess.run(
            [python_exe, "-m", "pip", "install", "streamlit", "pandas", "numpy"],
            env=env,
            check=False
        )
    
    # Run the app
    print(f"Using Python: {python_exe}")
    print("-" * 50)
    
    cmd = [python_exe, "-m", "streamlit", "run", app_path]
    subprocess.run(cmd, env=env)

if __name__ == "__main__":
    main()
