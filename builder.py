
import PyInstaller.__main__
import os
import shutil

def build():
    # Define paths
    root_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(root_dir, 'frontend')
    data_dir = os.path.join(root_dir, 'src', 'data')
    icon_path = os.path.join(frontend_dir, 'static', 'images', 'favicon.ico')
    
    # Clean previous builds
    if os.path.exists('build'): shutil.rmtree('build')
    if os.path.exists('dist'): shutil.rmtree('dist')
    
    # PyInstaller Arguments
    args = [
        'launcher.py',                  # Entry point
        '--name=IronCurtain',           # Name of the executable
        '--onedir',                     # Generate a directory (faster startup, easier to debug)
        '--noconfirm',                  # Overwrite output directory
        '--clean',                      # Clean cache
        # '--windowed',                   # Hide console (Optional: keep console for now for debugging)
        '--console',
    ]
    
    # Add Data Files
    # Syntax: source;dest
    # Windows uses ; separator
    
    # 1. Frontend: Copy entire frontend folder to 'frontend' in dist
    args.append(f'--add-data={frontend_dir};frontend')
    
    # 2. Data: Copy src/data (for player_index.json) to 'src/data' in dist
    # We need to be careful. src/data contains python files too. 
    # PyInstaller analyzes imports, so .py files are handled.
    # We just need non-python files (json).
    args.append(f'--add-data={data_dir};src/data')

    # Icon
    if os.path.exists(icon_path):
        args.append(f'--icon={icon_path}')
        
    print("Building Iron Curtain with args:", args)
    
    # Run PyInstaller
    PyInstaller.__main__.run(args)
    
    print("\nBuild Complete!")
    print(f"Executable is located at: {os.path.join(root_dir, 'dist', 'IronCurtain', 'IronCurtain.exe')}")
    print("You can zip the 'dist/IronCurtain' folder to share it.")

if __name__ == "__main__":
    build()
