import os
import subprocess
import sys
from PySide6.QtWidgets import QMessageBox, QCheckBox
from PySide6.QtCore import QSettings

def handle_tree_double_click(file_path, parent_widget):
    """
    Handles the double-click event from the file tree view.
    Asks the user if they want to open the file or folder and remembers the choice.
    """
    settings_path = os.path.join(os.path.dirname(__file__), "..", ".temp", "settings", "app_settings.ini")
    settings = QSettings(settings_path, QSettings.IniFormat)
    
    action_key = "folder_action" if os.path.isdir(file_path) else "file_action"
    remembered_action = settings.value(f"double_click/{action_key}", "ask")

    if remembered_action == "open":
        open_item(file_path, parent_widget.log_to_console)
        return
    elif remembered_action == "ignore":
        return

    # If action is 'ask', create and show the dialog
    msg_box = QMessageBox(parent_widget)
    item_type = "folder" if os.path.isdir(file_path) else "file"
    msg_box.setWindowTitle(f"Open {item_type.capitalize()}")
    msg_box.setText(f"Do you want to open this {item_type}?\n\nPath: {file_path}")
    msg_box.setIcon(QMessageBox.Question)
    
    open_button = msg_box.addButton("Open", QMessageBox.AcceptRole)
    cancel_button = msg_box.addButton("Cancel", QMessageBox.RejectRole)
    
    remember_checkbox = QCheckBox("Remember my choice")
    msg_box.setCheckBox(remember_checkbox)
    
    msg_box.exec()

    if msg_box.clickedButton() == open_button:
        if remember_checkbox.isChecked():
            settings.setValue(f"double_click/{action_key}", "open")
        open_item(file_path, parent_widget.log_to_console)
    elif remember_checkbox.isChecked():
        settings.setValue(f"double_click/{action_key}", "ignore")

def open_item(path, log_callback):
    """Opens a file or folder using the default system application."""
    log_callback(f"Attempting to open: {path}\n")
    try:
        if sys.platform == "win32":
            os.startfile(path)
        elif sys.platform == "darwin": # macOS
            subprocess.Popen(["open", path])
        else: # linux
            subprocess.Popen(["xdg-open", path])
    except Exception as e:
        log_callback(f"ERROR opening item {path}: {e}\n")

