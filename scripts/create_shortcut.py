
import os
import sys

def create_desktop_shortcut():
    # Paths
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    target_path = os.path.join(root_dir, 'run_app.bat')
    icon_path = os.path.join(root_dir, 'frontend', 'static', 'images', 'favicon.ico') # Try to use favicon if exists, else default

    # VBScript Content
    vbs_content = f'''
    Set oWS = WScript.CreateObject("WScript.Shell")
    sLinkFile = oWS.SpecialFolders("Desktop") & "\\Iron Curtain.lnk"
    Set oLink = oWS.CreateShortcut(sLinkFile)
    oLink.TargetPath = "{target_path}"
    oLink.WorkingDirectory = "{root_dir}"
    oLink.WindowStyle = 1   ' Normal window
    oLink.Description = "Launch Iron Curtain Dashboard"
    ' Use a generic icon if specific one missing, or just let Windows decide
    ' oLink.IconLocation = "shell32.dll, 13" ' Globe icon
    oLink.Save
    '''
    
    vbs_file = os.path.join(root_dir, 'create_shortcut.vbs')
    with open(vbs_file, 'w') as f:
        f.write(vbs_content)
    
    print(f"VBScript created at: {vbs_file}")
    
    # Execute VBScript
    os.system(f'cscript //Nologo "{vbs_file}"')
    print("Shortcut created on Desktop.")
    
    # Cleanup
    try:
        os.remove(vbs_file)
        print("Cleanup complete.")
    except Exception as e:
        print(f"Error cleaning up: {e}")

if __name__ == "__main__":
    create_desktop_shortcut()
