import os
from PySide6.QtGui import QAction

# --- Plugin Metadata ---
def get_plugin_details():
    """Provides detailed information about the plugin for the 'Manage Plugins' dialog."""
    return {
        "name": "Rainbow Theme",
        "author": "ByteSweep Plugins",
        "version": "1.0",
        "description": "A vibrant, colorful theme for ByteSweep.",
        "license": "MIT",
        "created_date": "2025-08-28"
    }

# --- Plugin Core Logic ---
RAINBOW_QSS = """
QMenuBar {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                      stop:0 #ff0000, stop:0.2 #ff7f00,
                                      stop:0.4 #ffff00, stop:0.6 #00ff00,
                                      stop:0.8 #0000ff, stop:1 #8b00ff);
    color: white;
    border-bottom: 1px solid #ff00ff;
}
QDockWidget::title {
    background-color: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                                      stop:0 #8b00ff, stop:1 #ff0000);
    color: white;
    padding: 5px;
    border: 1px solid #ffff00;
}
QTreeView::item:selected {
    background-color: #ff7f00; /* Orange */
    color: white;
}
QStatusBar {
    background-color: #ffff00;
    color: black;
}
"""

def setup_plugin(main_window):
    """
    This function is called by ByteSweep to initialize the plugin.
    It creates the theme file and adds a menu action to apply it.
    """
    # 1. Ensure the custom theme directory exists
    themes_dir = os.path.join(os.path.dirname(__file__), "..", "ui", "custom", "themes")
    os.makedirs(themes_dir, exist_ok=True)
    
    # 2. Write the QSS to a file, overwriting if it exists
    theme_file_path = os.path.join(themes_dir, "rainbow.qss")
    try:
        with open(theme_file_path, "w") as f:
            f.write(RAINBOW_QSS)
    except Exception as e:
        print(f"Rainbow Theme plugin could not write theme file: {e}")

    # 3. Create a QAction to be added to the main window's menu
    # This plugin doesn't add a menu item, it integrates with the Settings dialog.
    # We can return None if no menu action is needed.
    return None
