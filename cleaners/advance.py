import os
import hashlib
from collections import defaultdict

def get_cleaner_info():
    """Returns the name of the cleaner for the UI."""
    return "Advanced Deep Scan"

def run_scan(path, progress_callback):
    """
    Performs an advanced scan. This is now a generator.
    
    Args:
        path (str): The directory path to start the scan from.
        progress_callback (function): A function to call with progress updates.
    
    Yields:
        dict: A dictionary containing the type and path of a found item.
    """
    items_to_scan = []
    for root, dirs, files in os.walk(path):
        for name in files:
            items_to_scan.append(os.path.join(root, name))
        for name in dirs:
            items_to_scan.append(os.path.join(root, name))
            
    total_items = len(items_to_scan)
    if total_items == 0:
        progress_callback(100, "No items to scan.")
        return

    # --- Stage 1: Empty Folders ---
    for i, item_path in enumerate(items_to_scan):
        if not progress_callback(int((i / total_items) * 33), f"Checking: {os.path.basename(item_path)}"):
            return
        if os.path.isdir(item_path) and not os.listdir(item_path):
            yield {"type": "Empty Folder", "path": item_path}

    # --- Stage 2: Large Files ---
    size_limit_bytes = 100 * 1024 * 1024 # 100MB
    for i, item_path in enumerate(items_to_scan):
        if not progress_callback(33 + int((i / total_items) * 33), f"Analyzing: {os.path.basename(item_path)}"):
            return
        if os.path.isfile(item_path):
            try:
                file_size = os.path.getsize(item_path)
                if file_size > size_limit_bytes:
                    yield {"type": "Large File", "path": item_path, "size_mb": f"{file_size / 1024 / 1024:.2f}"}
            except OSError:
                continue

    # --- Stage 3: Duplicate Files ---
    hashes = defaultdict(list)
    files_for_hashing = [p for p in items_to_scan if os.path.isfile(p)]
    total_hash_files = len(files_for_hashing)
    
    for i, file_path in enumerate(files_for_hashing):
        if not progress_callback(66 + int((i / total_hash_files) * 34), f"Hashing: {os.path.basename(file_path)}"):
            return
        try:
            if os.path.getsize(file_path) > 1024: # Only hash files > 1KB
                with open(file_path, 'rb') as f:
                    file_hash = hashlib.md5(f.read(1024)).hexdigest() # Hash only first 1KB for speed
                    hashes[file_hash].append(file_path)
        except OSError:
            continue
            
    duplicates = {k: v for k, v in hashes.items() if len(v) > 1}
    for file_list in duplicates.values():
        yield {"type": "Duplicate Set", "paths": file_list}

    progress_callback(100, "Scan complete.")
