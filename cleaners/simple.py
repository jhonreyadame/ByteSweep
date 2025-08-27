import os

def get_cleaner_info():
    """Returns the name of the cleaner for the UI."""
    return "Simple Scan (Temp Files)"

def run_scan(path, progress_callback):
    """
    Performs a simple scan for temporary files. This is now a generator.
    
    Args:
        path (str): The directory path to start the scan from.
        progress_callback (function): A function to call with progress updates.
    
    Yields:
        str: The path of each found temporary file.
    """
    temp_extensions = ['.tmp', '.log', '.bak', '.temp', '._mp']
    files_to_scan = []
    
    # First pass: count files for accurate progress reporting
    for root, _, files in os.walk(path, topdown=True):
        for file in files:
            files_to_scan.append(os.path.join(root, file))
    
    total_files = len(files_to_scan)
    if total_files == 0:
        progress_callback(100, "No files to scan.")
        return

    for i, file_path in enumerate(files_to_scan):
        # Update progress and check for cancellation request
        if not progress_callback(int((i / total_files) * 100), os.path.basename(file_path)):
            # User cancelled the scan
            break

        if any(file_path.lower().endswith(ext) for ext in temp_extensions):
            yield file_path # Yield each found file
    
    progress_callback(100, "Scan complete.")
