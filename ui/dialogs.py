import os
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QListWidget, QDialogButtonBox, QProgressDialog, QPushButton, QMenu, QMessageBox, QLabel
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction

class PluginsDialog(QDialog):
    """
    A dialog to display and manage loaded plugins and cleaners.
    """
    def __init__(self, plugin_manager, cleaners, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Manage Plugins & Cleaners")
        self.setMinimumSize(450, 350)
        self.plugin_manager = plugin_manager
        self.cleaners = cleaners
        # Correctly access settings via the main_window instance held by the manager
        self.settings = self.plugin_manager.main_window.settings

        layout = QVBoxLayout(self)
        
        self.list_widget = QListWidget()
        self.list_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list_widget.customContextMenuRequested.connect(self.show_context_menu)
        self.list_widget.itemDoubleClicked.connect(self.handle_item_double_click)
        layout.addWidget(self.list_widget)

        self.populate_list()

        button_box = QDialogButtonBox(QDialogButtonBox.Ok)
        button_box.accepted.connect(self.accept)
        layout.addWidget(button_box)

    def populate_list(self):
        """Fills the list with plugins and cleaners and their status."""
        self.list_widget.clear()
        disabled_plugins = self.settings.value("plugins/disabled", [], type=list)

        self.list_widget.addItem("--- Plugins ---")
        if self.plugin_manager.plugins:
            for name, data in self.plugin_manager.plugins.items():
                version = data['metadata'].get('version', 'N/A')
                status = " (Disabled)" if name in disabled_plugins else ""
                item = self.list_widget.addItem(f"  - {name} v{version}{status}")
                if item:
                    item.setData(Qt.UserRole, {"type": "plugin", "name": name, "data": data})
        else:
            self.list_widget.addItem("  (No plugins loaded)")

        self.list_widget.addItem("") # Spacer
        self.list_widget.addItem("--- Cleaners ---")
        if self.cleaners:
            for name in self.cleaners:
                item = self.list_widget.addItem(f"  - {name}")
                if item:
                    item.setData(Qt.UserRole, {"type": "cleaner", "name": name})

    def handle_item_double_click(self, item):
        """Handles double-clicking an item in the list."""
        if item and item.data(Qt.UserRole) and item.data(Qt.UserRole)["type"] == "plugin":
            self.show_plugin_info(item.data(Qt.UserRole)["data"])

    def show_context_menu(self, pos):
        """Shows a right-click context menu for the selected item."""
        item = self.list_widget.itemAt(pos)
        if not item or not item.data(Qt.UserRole):
            return

        data = item.data(Qt.UserRole)
        if data["type"] != "plugin":
            return
            
        menu = QMenu(self)
        disabled_plugins = self.settings.value("plugins/disabled", [], type=list)
        is_disabled = data["name"] in disabled_plugins

        toggle_action = QAction("Enable" if is_disabled else "Disable", self)
        toggle_action.triggered.connect(lambda: self.toggle_plugin_status(data["name"]))
        menu.addAction(toggle_action)

        info_action = QAction("More Info...", self)
        info_action.triggered.connect(lambda: self.show_plugin_info(data["data"]))
        menu.addAction(info_action)
        
        menu.exec(self.list_widget.mapToGlobal(pos))

    def toggle_plugin_status(self, plugin_name):
        """Enables or disables a plugin by updating the settings."""
        disabled_plugins = self.settings.value("plugins/disabled", [], type=list)
        if plugin_name in disabled_plugins:
            disabled_plugins.remove(plugin_name)
        else:
            disabled_plugins.append(plugin_name)
        
        self.settings.setValue("plugins/disabled", disabled_plugins)
        self.populate_list() # Refresh the list to show new status
        QMessageBox.information(self, "Status Changed", "Please restart the application for changes to take full effect.")

    def show_plugin_info(self, plugin_data):
        """Displays metadata from the plugin."""
        details = plugin_data.get("metadata", {})
        info_text = "\n".join(f"<b>{k.replace('_', ' ').title()}:</b> {v}" for k, v in details.items())
        
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle(f"Plugin Info: {details.get('name', 'N/A')}")
        msg_box.setTextFormat(Qt.RichText)
        msg_box.setText(info_text)
        msg_box.exec()


class ScanProgressDialog(QProgressDialog):
    """
    A custom progress dialog for scan and clean operations.
    """
    def __init__(self, title, parent=None):
        super().__init__("", "Cancel", 0, 100, parent)
        self.setWindowTitle(title)
        self.setWindowModality(Qt.WindowModal)
        self.setAutoClose(True)
        self.setAutoReset(True)
