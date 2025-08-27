import sys
import os
import traceback
from datetime import datetime
from PySide6.QtWidgets import QMessageBox

def install_global_exception_handler(log_dir):
    """
    Installs a global hook to catch any unhandled Python exceptions.
    This is crucial for creating a stable executable file.
    """
    original_hook = sys.excepthook

    def handle_exception(exc_type, exc_value, exc_traceback):
        """
        Logs the exception to a crash file and shows a user-friendly dialog.
        """
        # Format the traceback into a string
        error_message = "".join(traceback.format_exception(exc_type, exc_value, exc_traceback))
        
        # Define the path for the crash log
        crash_log_filename = f"crash_{datetime.now():%Y-%m-%d_%H-%M-%S}.log"
        crash_log_path = os.path.join(log_dir, crash_log_filename)

        # Log the error to the file
        try:
            with open(crash_log_path, "w", encoding="utf-8") as f:
                f.write("--- Unhandled Exception Report ---\n")
                f.write(error_message)
        except Exception as log_e:
            # Fallback if logging fails
            print(f"FATAL: Could not write crash log. Error: {log_e}")
            print(f"Original Error: {error_message}")

        # Show a user-friendly dialog
        error_box = QMessageBox()
        error_box.setIcon(QMessageBox.Critical)
        error_box.setWindowTitle("Application Error")
        error_box.setText("ByteSweep has encountered a critical error and may need to close.")
        error_box.setInformativeText(f"A detailed crash report has been saved to:\n{crash_log_path}\n\nPlease report this issue to the developer.")
        error_box.setStandardButtons(QMessageBox.Ok)
        error_box.exec()

        # Call the original hook which prints to stderr and exits
        original_hook(exc_type, exc_value, exc_traceback)

    sys.excepthook = handle_exception
