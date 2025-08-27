import os
import shutil
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QDialogButtonBox, QGroupBox, QFormLayout,
    QCheckBox, QLineEdit, QComboBox, QPushButton, QMessageBox
)
from PySide6.QtCore import QSettings, QStandardPaths, QDir, Qt

class SettingsDialog(QDialog):
    """
    A dialog for configuring application settings.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.setWindowTitle("Settings")
        self.setMinimumSize(450, 500)
        
        self.temp_path = os.path.join(os.path.dirname(__file__), "..", ".temp")
        settings_path = os.path.join(self.temp_path, "settings", "app_settings.ini")
        os.makedirs(os.path.dirname(settings_path), exist_ok=True)
        self.settings = QSettings(settings_path, QSettings.IniFormat)

        main_layout = QVBoxLayout(self)

        # General Settings
        general_group = QGroupBox("General")
        general_layout = QFormLayout()
        self.save_tabs_checkbox = QCheckBox("Save open tabs on exit")
        self.optimize_checkbox = QCheckBox("Enable performance optimizations")
        self.default_drive_combo = QComboBox()
        self.populate_drives()
        
        general_layout.addRow(self.save_tabs_checkbox)
        general_layout.addRow(self.optimize_checkbox)
        general_layout.addRow("Default Drive for New Tabs:", self.default_drive_combo)
        general_group.setLayout(general_layout)
        main_layout.addWidget(general_group)

        # Appearance Settings
        appearance_group = QGroupBox("Appearance")
        appearance_layout = QFormLayout()
        self.theme_combo = QComboBox()
        self.populate_themes()
        appearance_layout.addRow("Theme:", self.theme_combo)
        appearance_group.setLayout(appearance_layout)
        main_layout.addWidget(appearance_group)

        # Interaction Settings
        interaction_group = QGroupBox("File Manager Interaction")
        interaction_layout = QFormLayout()
        self.file_action_combo = QComboBox()
        self.file_action_combo.addItems(["Always Ask", "Always Open", "Do Nothing"])
        self.folder_action_combo = QComboBox()
        self.folder_action_combo.addItems(["Always Ask", "Always Open", "Do Nothing"])
        interaction_layout.addRow("Double-click on a file:", self.file_action_combo)
        interaction_layout.addRow("Double-click on a folder:", self.folder_action_combo)
        interaction_group.setLayout(interaction_layout)
        main_layout.addWidget(interaction_group)

        # Developer & Cache
        dev_group = QGroupBox("Developer & Cache")
        dev_layout = QVBoxLayout()
        self.show_console_button = QPushButton("Show Developer Console")
        self.show_console_button.clicked.connect(self.main_window.toggle_developer_console)
        self.clean_logs_button = QPushButton("Clean Log Files")
        self.clean_logs_button.clicked.connect(self.clean_logs)
        dev_layout.addWidget(self.show_console_button)
        dev_layout.addWidget(self.clean_logs_button)
        dev_group.setLayout(dev_layout)
        main_layout.addWidget(dev_group)

        main_layout.addStretch()

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        main_layout.addWidget(button_box)

        self.load_settings()

    def populate_drives(self):
        """Fills the combo box with available system drives."""
        drives = QDir.drives()
        for drive in drives:
            self.default_drive_combo.addItem(drive.absolutePath())

    def populate_themes(self):
        """Fills the theme combo box with default and custom themes."""
        self.theme_combo.addItems(["System Default", "Light", "Dark"])
        
        themes_dir = os.path.join(os.path.dirname(__file__), "custom", "themes")
        if os.path.exists(themes_dir):
            for filename in os.listdir(themes_dir):
                if filename.endswith(".qss"):
                    theme_name = os.path.splitext(filename)[0]
                    self.theme_combo.addItem(theme_name.capitalize())


    def clean_logs(self):
        """Deletes all files in the .temp/logs directory."""
        logs_path = os.path.join(self.temp_path, "logs")
        if not os.path.exists(logs_path):
            QMessageBox.information(self, "Clean Logs", "Log directory not found.")
            return

        reply = QMessageBox.question(self, "Confirm Clean", 
                                     f"Are you sure you want to delete all log files in {logs_path}?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)

        if reply == QMessageBox.Yes:
            for filename in os.listdir(logs_path):
                file_path = os.path.join(logs_path, filename)
                try:
                    if os.path.isfile(file_path) or os.path.islink(file_path):
                        os.unlink(file_path)
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to delete {file_path}: {e}")
                    return
            QMessageBox.information(self, "Success", "All log files have been cleaned.")


    def load_settings(self):
        """Loads the current settings and updates the UI controls."""
        self.save_tabs_checkbox.setChecked(self.settings.value("general/save_tabs_enabled", False, type=bool))
        self.optimize_checkbox.setChecked(self.settings.value("performance/optimization_enabled", False, type=bool))
        
        theme_setting = self.settings.value("ui/theme", "System Default")
        index = self.theme_combo.findText(theme_setting, Qt.MatchFixedString)
        if index != -1: self.theme_combo.setCurrentIndex(index)

        default_drive = self.settings.value("general/default_drive", "C:/")
        index = self.default_drive_combo.findText(default_drive, Qt.MatchFixedString)
        if index != -1: self.default_drive_combo.setCurrentIndex(index)

        file_action = self.settings.value("double_click/file_action", "ask")
        self.file_action_combo.setCurrentIndex(["ask", "open", "ignore"].index(file_action))
        
        folder_action = self.settings.value("double_click/folder_action", "ask")
        self.folder_action_combo.setCurrentIndex(["ask", "open", "ignore"].index(folder_action))

    def accept(self):
        """Saves the settings when the user clicks OK."""
        self.settings.setValue("general/save_tabs_enabled", self.save_tabs_checkbox.isChecked())
        self.settings.setValue("performance/optimization_enabled", self.optimize_checkbox.isChecked())
        self.settings.setValue("ui/theme", self.theme_combo.currentText())
        self.settings.setValue("general/default_drive", self.default_drive_combo.currentText())

        self.settings.setValue("double_click/file_action", ["ask", "open", "ignore"][self.file_action_combo.currentIndex()])
        self.settings.setValue("double_click/folder_action", ["ask", "open", "ignore"][self.folder_action_combo.currentIndex()])
        
        super().accept()
