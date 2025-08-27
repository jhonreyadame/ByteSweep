import sys
import os
from PySide6.QtWidgets import QApplication

# This is the application's main entry point.
# Its primary role is to manage the application lifecycle, including restarts.

def setup_and_run_window():
    """Initializes and runs the main application window."""
    # These imports are done inside the function to ensure they are fresh on restart.
    from ui.window import MainWindow
    from function import error_handler

    # Set up the global exception handler BEFORE creating the application window
    project_root = os.path.dirname(__file__)
    log_dir = os.path.join(project_root, ".temp", "logs")
    os.makedirs(log_dir, exist_ok=True)
    error_handler.install_global_exception_handler(log_dir)

    # Create and show the main window
    window = MainWindow()
    window.show()
    return window

if __name__ == "__main__":
    # The QApplication singleton is created only ONCE, here.
    app = QApplication(sys.argv)
    
    exit_code = 773 # Initialize with the restart code to enter the loop first time.
    window = None
    
    # This loop allows the application to be restarted gracefully.
    # The special exit code 773 is used to signal a restart request.
    while exit_code == 773:
        # If a window instance exists from a previous loop, ensure it's closed and deleted.
        if window is not None:
            window.close()
            del window

        window = setup_and_run_window()
        exit_code = app.exec() # This starts the application's event loop.
        # When the app exits with code 773, the loop continues, creating a new window.
        
    sys.exit(exit_code)
