import os
from PySide6.QtCore import QThread, Signal

class ScanWorker(QThread):
    """
    A worker thread that runs a cleaner scan in the background,
    preventing the GUI from freezing. It emits signals to update the UI.
    """
    # Signal format: (int) progress percentage
    progress_updated = Signal(int)
    # Signal format: (str) current status message
    status_updated = Signal(str)
    # Signal format: (list) list of found items
    scan_finished = Signal(list)

    def __init__(self, scan_function, path, parent=None):
        super().__init__(parent)
        self.scan_function = scan_function
        self.path = path
        self.is_interrupted = False

    def run(self):
        """The main work of the thread. Executes the scan."""
        try:
            # The scan function is now a generator that yields progress
            results = list(self.scan_function(self.path, self.update_progress))
            if not self.is_interrupted:
                self.scan_finished.emit(results)
        except Exception as e:
            # In a real app, you might emit an error signal here
            print(f"Error in scan worker: {e}")

    def update_progress(self, progress, status):
        """
        Receives updates from the scan generator and emits them as signals.
        Also checks if the user has requested to cancel the scan.
        """
        if self.isInterruptionRequested():
            self.is_interrupted = True
            return False # Signal to the generator to stop

        self.progress_updated.emit(progress)
        self.status_updated.emit(status)
        return True # Signal to the generator to continue

    def stop(self):
        """Requests the thread to stop its work."""
        self.requestInterruption()
