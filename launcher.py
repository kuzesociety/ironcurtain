
import sys
import os
import uvicorn
import multiprocessing

# Necessary for PyInstaller multiprocessing support on Windows
multiprocessing.freeze_support()

def main():
    # If frozen, we need to adjust sys.path or just rely on uvicorn finding the app
    # Uvicorn needs the import string "src.api.main:app" to work if src is in path
    
    # Add the current directory to sys.path so 'src' module can be found
    if getattr(sys, 'frozen', False):
        base_dir = sys._MEIPASS
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))
    
    sys.path.insert(0, base_dir)

    # Launch Uvicorn
    try:
        from src.api.main import app
        uvicorn.run(
            app,
            host="127.0.0.1",
            port=8000,
            log_level="info"
        )
    except Exception as e:
        print(f"Failed to start server: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()
