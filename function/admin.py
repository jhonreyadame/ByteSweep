import ctypes
import sys
import os

def is_admin():
    """Check if the script is running with administrative privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """
    Re-launches the current script with administrative privileges.
    This is the standard and correct way to handle privilege elevation on Windows.
    It works seamlessly when the application is packaged as an .exe file.
    """
    if sys.platform == 'win32':
        try:
            # Re-launch the main.py script, which is the application's entry point
            script = os.path.abspath(sys.argv[0])
            params = ' '.join([script] + sys.argv[1:])
            ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
            return True
        except Exception as e:
            print(f"Failed to elevate privileges: {e}")
            return False
    return False # Not applicable on other platforms
