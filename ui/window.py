import os
import sys
import shutil
import logging
import importlib.util
from datetime import datetime
from functools import partial
import subprocess
import zipfile
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QRadioButton, QTreeView, QFileSystemModel, QMenuBar,
    QTextEdit, QSplitter, QMenu, QFileDialog, QToolBar, QStatusBar, QMessageBox,
    QDialog, QButtonGroup, QDialogButtonBox, QDockWidget, QInputDialog
)
from PySide6.QtGui import QAction, QIcon, QFont, QTextCursor, QScreen, QGuiApplication, QPalette
from PySide6.QtCore import Qt, QDir, QSize, QSettings, QTimer

from .settings import SettingsDialog
from .tabs import Tab
from .console import ConsoleDock
from .dialogs import PluginsDialog, ScanProgressDialog
from function import handler, optimizer, admin
from function.worker import ScanWorker
from function.manager import PluginManager # Import the new PluginManager

class MainWindow(QMainWindow):
    """
    The main window for the ByteSweep application.
    """
    LIGHT_THEME_QSS = """
        QMainWindow { background-color: #f0f2f5; }
        QDockWidget, QWidget { color: #1d1d1d; font-family: 'Segoe UI', sans-serif; }
        QMenuBar { background-color: #e8eaed; border-bottom: 1px solid #d1d1d1; }
        QMenu { background-color: #feffff; border: 1px solid #d1d1d1; }
        QMenu::item:selected { background-color: #0078d7; color: white; }
        QStatusBar { background-color: #e8eaed; border-top: 1px solid #d1d1d1; }
        QPushButton { 
            border: 1px solid #cccccc; border-radius: 4px; 
            background-color: #f0f0f0; padding: 6px 12px;
        }
        QPushButton:hover { background-color: #e0e0e0; }
        QPushButton:pressed { background-color: #d0d0d0; }
        QTreeView { 
            border: 1px solid #d1d1d1; background-color: #ffffff;
        }
        QTreeView::item:selected { background-color: #0078d7; color: white; }
        QTextEdit#DeveloperConsole {
            background-color: #1e1e1e; color: #dcdcdc;
            font-family: 'Consolas', 'Monaco', monospace;
        }
        QDockWidget::title { background: #e8eaed; padding: 5px; border: 1px solid #d1d1d1; }
        QDockWidget:focus { border: 2px solid #0078d7; }
    """

    DARK_THEME_QSS = """
        QMainWindow { background-color: #202020; }
        QDockWidget, QWidget { color: #e0e0e0; font-family: 'Segoe UI', sans-serif; }
        QMenuBar { background-color: #2d2d2d; border-bottom: 1px solid #3c3c3c; }
        QMenu { background-color: #2d2d2d; border: 1px solid #3c3c3c; }
        QMenu::item:selected { background-color: #0078d7; color: white; }
        QStatusBar { background-color: #2d2d2d; border-top: 1px solid #3c3c3c; }
        QPushButton { 
            border: 1px solid #555; border-radius: 4px; 
            background-color: #444; padding: 6px 12px;
        }
        QPushButton:hover { background-color: #555; }
        QPushButton:pressed { background-color: #666; }
        QTreeView { 
            border: 1px solid #3c3c3c; background-color: #2d2d2d; 
        }
        QTreeView::item:selected { background-color: #0078d7; color: white; }
        QTextEdit#DeveloperConsole {
            background-color: #1e1e1e; color: #dcdcdc;
            font-family: 'Consolas', 'Monaco', monospace;
        }
        QDockWidget::title { background: #2d2d2d; padding: 5px; border: 1px solid #3c3c3c; }
        QDockWidget:focus { border: 2px solid #0078d7; }
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("ByteSweep")
        self.setDockNestingEnabled(True)
        
        self._ensure_app_dirs_exist()
        self.settings = QSettings(os.path.join(self.temp_path, "settings", "app_settings.ini"), QSettings.IniFormat)
        self.cleaners = {}
        self.plugin_manager = PluginManager(self) # Initialize the Plugin Manager
        self._setup_logging()

        # Create UI elements BEFORE loading settings
        self._create_main_layout()
        self._create_actions()
        self._create_menu_bar()
        self._create_status_bar()

        optimizer.apply_optimizations(self)

        self.load_settings()
        self.plugin_manager.discover_and_load_plugins()
        self._load_cleaners()
        self._populate_scan_menu()

    def _ensure_app_dirs_exist(self):
        """Creates essential directories for the application."""
        project_root = os.path.join(os.path.dirname(__file__), "..")
        self.temp_path = os.path.join(project_root, ".temp")
        os.makedirs(os.path.join(self.temp_path, "logs"), exist_ok=True)
        os.makedirs(os.path.join(self.temp_path, "settings"), exist_ok=True)
        os.makedirs(os.path.join(self.temp_path, "tabs"), exist_ok=True)
        os.makedirs(os.path.join(os.path.dirname(__file__), "custom", "themes"), exist_ok=True)
        os.makedirs(os.path.join(os.path.dirname(__file__), "custom", "interface"), exist_ok=True)


    def _setup_logging(self):
        """Configures logging to a .log file with UTF-8 encoding."""
        log_file_path = os.path.join(self.temp_path, "logs", f"session_{datetime.now():%Y-%m-%d_%H-%M-%S}.log")
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[logging.FileHandler(log_file_path, encoding='utf-8')]
        )

    def _create_actions(self):
        """Create all the QAction objects and their shortcuts."""
        self.new_window_action = QAction("New Window", self, shortcut="Ctrl+Shift+N")
        self.new_window_action.triggered.connect(self.open_new_window)

        self.new_tab_action = QAction("New Tab", self, shortcut="Ctrl+N")
        self.new_tab_action.triggered.connect(lambda: self.add_new_tab())

        self.restart_action = QAction("Restart", self)
        self.restart_action.triggered.connect(self.restart_application)

        self.exit_action = QAction("Exit", self, shortcut="Ctrl+Q")
        self.exit_action.triggered.connect(self.close)
        
        self.settings_action = QAction("Settings...", self, shortcut="Ctrl+,")
        self.settings_action.triggered.connect(self.open_settings_dialog)

        self.load_plugin_action = QAction("Load Plugin...", self, shortcut="Ctrl+L")
        self.load_plugin_action.triggered.connect(self.load_plugin_from_file_dialog)

        self.manage_plugins_action = QAction("Manage Plugins...", self)
        self.manage_plugins_action.triggered.connect(self.show_plugins_dialog)
        
        self.clean_action = QAction("Clean", self, shortcut="Ctrl+C")
        
        self.shortcuts_action = QAction("View Shortcuts...", self, shortcut="F1")
        self.shortcuts_action.triggered.connect(self.show_shortcuts_dialog)

    def _create_menu_bar(self):
        """Set up the main menu bar."""
        self.menu_bar = self.menuBar()

        file_menu = self.menu_bar.addMenu("File")
        file_menu.addAction(self.new_window_action)
        file_menu.addAction(self.new_tab_action)
        file_menu.addSeparator()
        file_menu.addAction(self.settings_action)
        file_menu.addSeparator()
        file_menu.addAction(self.restart_action)
        file_menu.addAction(self.exit_action)
        
        actions_menu = self.menu_bar.addMenu("Actions")
        self.scan_menu = actions_menu.addMenu("Scan")
        actions_menu.addAction(self.clean_action)

        self.plugins_menu = self.menu_bar.addMenu("Plugins")
        self.plugins_menu.addAction(self.load_plugin_action)
        self.plugins_menu.addAction(self.manage_plugins_action)
        
        help_menu = self.menu_bar.addMenu("Help")
        help_menu.addAction(self.shortcuts_action)
        
        self.setMinimumWidth(self.menu_bar.sizeHint().width())

    def _create_status_bar(self):
        self.statusBar = self.statusBar()
        self.statusBar.showMessage("Ready")

    def _create_main_layout(self):
        """Sets up the main layout with dockable tabs."""
        self.console_dock = ConsoleDock(self)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.console_dock)
        self.console_dock.hide()

    def add_new_tab(self, path=None):
        """Adds a new dockable tab to the main window."""
        if path is None:
            default_drive = self.settings.value("general/default_drive", "C:/")
            drives = [d.absolutePath() for d in QDir.drives()]
            
            drive, ok = QInputDialog.getItem(self, "New Tab", "Select a drive for the new tab:", drives, 0, False)
            if ok and drive:
                path = drive
            else:
                return 

        new_tab = Tab(path, parent=self)
        new_tab.tree_view.doubleClicked.connect(self.on_tree_view_double_clicked)
        self.addDockWidget(Qt.TopDockWidgetArea, new_tab)
        
        existing_tabs = self.findChildren(Tab)
        if len(existing_tabs) > 1:
            self.tabifyDockWidget(existing_tabs[0], new_tab)
        
        new_tab.visibilityChanged.connect(self.update_tab_closable_status)
        self.update_tab_closable_status()
        new_tab.show()
        new_tab.raise_()

    def update_tab_closable_status(self):
        """Ensures the last visible tab cannot be closed."""
        visible_tabs = [t for t in self.findChildren(Tab) if t.isVisible()]
        if len(visible_tabs) == 1:
            visible_tabs[0].setFeatures(visible_tabs[0].features() & ~QDockWidget.DockWidgetClosable)
        else:
            for tab in visible_tabs:
                tab.setFeatures(tab.features() | QDockWidget.DockWidgetClosable)


    def on_tree_view_double_clicked(self, index):
        """Handles the double-click event from any tree view."""
        file_path = index.model().filePath(index)
        handler.handle_tree_double_click(file_path, self)

    def _load_cleaners(self):
        """Dynamically loads all available cleaners."""
        self.cleaners.clear()
        project_root = os.path.join(os.path.dirname(__file__), "..")
        cleaner_paths = [
            os.path.join(project_root, "cleaners"),
            os.path.join(project_root, "cleaners", "custom")
        ]

        for path in cleaner_paths:
            if not os.path.exists(path):
                continue
            for filename in os.listdir(path):
                if filename.endswith('.py') and filename != '__init__.py':
                    module_name = filename[:-3]
                    try:
                        spec = importlib.util.spec_from_file_location(module_name, os.path.join(path, filename))
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        if hasattr(module, 'get_cleaner_info') and hasattr(module, 'run_scan'):
                            name = module.get_cleaner_info()
                            self.cleaners[name] = module.run_scan
                            self.log_to_console(f"Loaded cleaner: {name}\n")
                    except Exception as e:
                        self.log_to_console(f"Failed to load cleaner '{module_name}': {e}\n")

    def _populate_scan_menu(self):
        """Adds the loaded cleaners to the Scan submenu."""
        self.scan_menu.clear()
        for name, scan_func in self.cleaners.items():
            action = QAction(name, self)
            action.triggered.connect(partial(self.start_scan, scan_func))
            self.scan_menu.addAction(action)

    def start_scan(self, scan_function):
        """Initiates a scan using the selected cleaner function."""
        if not admin.is_admin():
            reply = QMessageBox.question(self, "Administrator Privileges Required",
                                         "For a comprehensive scan, ByteSweep needs to run as an administrator. Relaunch now?",
                                         QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
            if reply == QMessageBox.Yes:
                admin.run_as_admin()
                self.close()
            return

        current_widget = self.focusWidget()
        if isinstance(current_widget, QTreeView):
            path = current_widget.model().filePath(current_widget.rootIndex())
            self.toggle_developer_console(show=True)
            
            self.progress_dialog = ScanProgressDialog(f"Scanning {path}...", self)
            self.scan_worker = ScanWorker(scan_function, path)
            
            self.scan_worker.progress_updated.connect(self.progress_dialog.setValue)
            self.scan_worker.status_updated.connect(self.progress_dialog.setLabelText)
            self.scan_worker.scan_finished.connect(self.on_scan_finished)
            self.progress_dialog.canceled.connect(self.scan_worker.stop)
            
            self.scan_worker.start()
            self.progress_dialog.exec()
        else:
            self.log_to_console("No active file manager tab selected to scan.\n")

    def on_scan_finished(self, results):
        """Handles the results when a scan is complete."""
        self.log_to_console("Scan finished.\n")
        self.progress_dialog.setValue(100)
        # Process results here, e.g., display them in a new dialog
        for item in results:
            self.log_to_console(f"Found: {item}\n")

    def load_plugins(self):
        """Delegates plugin loading to the PluginManager."""
        self.plugin_manager.load_all_plugins()

    def load_plugin_from_file_dialog(self):
        """Opens a file dialog to select and install a new plugin."""
        project_root = os.path.join(os.path.dirname(__file__), "..")
        plugins_dir = os.path.join(project_root, "plugins")
        os.makedirs(plugins_dir, exist_ok=True)

        file_dialog = QFileDialog(self)
        file_dialog.setWindowTitle("Select Plugin File (.py or .zip)")
        file_dialog.setNameFilter("Plugin Files (*.py *.zip)")
        file_dialog.setFileMode(QFileDialog.ExistingFile)

        if file_dialog.exec():
            selected_file = file_dialog.selectedFiles()[0]
            plugin_filename = os.path.basename(selected_file)
            destination_path = os.path.join(plugins_dir, plugin_filename)

            try:
                shutil.copy(selected_file, destination_path)
                self.log_to_console(f"Copied plugin: {selected_file} to {destination_path}\n")
                
                reply = QMessageBox.question(self, "Plugin Installed", 
                                             f"Plugin '{plugin_filename}' has been installed. Restart now to apply changes?",
                                             QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
                if reply == QMessageBox.Yes:
                    self.restart_application()

            except Exception as e:
                QMessageBox.critical(self, "Plugin Install Error", f"Failed to install plugin '{plugin_filename}': {e}")

    def open_settings_dialog(self):
        dialog = SettingsDialog(self)
        dialog.setStyleSheet(self.styleSheet())
        dialog.exec()
        # Re-apply settings that might require immediate effect
        self.apply_theme(self.settings.value("ui/theme", "System Default"))


    def show_plugins_dialog(self):
        """Shows the plugin management dialog."""
        dialog = PluginsDialog(self.plugin_manager, self.cleaners.keys(), self)
        dialog.setStyleSheet(self.styleSheet())
        dialog.exec()

    def show_shortcuts_dialog(self):
        """Displays a message box with a list of available shortcuts."""
        shortcuts = [
            "New Tab: Ctrl+N", "Scan: Ctrl+S", "Clean: Ctrl+C", "Load Plugin: Ctrl+L",
            "Settings: Ctrl+,", "View Shortcuts: F1", "Exit: Ctrl+Q"
        ]
        QMessageBox.information(self, "Keyboard Shortcuts", "\n".join(shortcuts))

    def toggle_developer_console(self, show=None):
        """Shows or hides the developer console dock widget."""
        if self.console_dock.isVisible():
            self.console_dock.hide()
        else:
            self.console_dock.show()
        
        if self.console_dock.isVisible():
            self.log_to_console("Developer Console Activated.\n")

    def apply_theme(self, theme_name):
        """Applies the selected theme."""
        if theme_name == "System Default":
            # Check system theme
            if self.palette().color(QPalette.Window).lightness() < 128:
                self.apply_theme("Dark")
            else:
                self.apply_theme("Light")
            return

        if theme_name == "Dark":
            self.setStyleSheet(self.DARK_THEME_QSS)
        else: # Default to Light
            self.setStyleSheet(self.LIGHT_THEME_QSS)
        
        QApplication.instance().setStyleSheet(self.styleSheet())
        self.log_to_console(f"Theme set to: {theme_name}\n")

    def apply_custom_theme(self, theme_name):
        """Applies a theme from a .qss file in the custom themes folder."""
        themes_dir = os.path.join(os.path.dirname(__file__), "custom", "themes")
        theme_file = os.path.join(themes_dir, f"{theme_name}.qss")
        if os.path.exists(theme_file):
            with open(theme_file, "r") as f:
                self.setStyleSheet(f.read())
            self.log_to_console(f"Applied custom theme: {theme_name}\n")
        else:
            self.log_to_console(f"Custom theme not found: {theme_name}\n")

    def open_new_window(self):
        """Launches a new instance of the application."""
        subprocess.Popen([sys.executable, os.path.join(os.path.dirname(__file__), "..", "main.py")])
    
    def restart_application(self):
        """Saves settings and restarts the application."""
        self.save_settings()
        QApplication.exit(773) # A special exit code to signal a restart

    def save_settings(self):
        """Saves the current settings to a persistent file."""
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("windowState", self.saveState())

        tabs_dir = os.path.join(self.temp_path, "tabs")
        if os.path.exists(tabs_dir):
            for f in os.listdir(tabs_dir):
                os.remove(os.path.join(tabs_dir, f))

        if self.settings.value("general/save_tabs_enabled", False, type=bool):
            tabs_to_save = [dock.path for dock in self.findChildren(Tab) if hasattr(dock, 'path')]
            self.settings.setValue("saved_tabs", tabs_to_save)
        else:
            self.settings.remove("saved_tabs")
            for i, dock in enumerate(self.findChildren(Tab)):
                if hasattr(dock, 'path'):
                    with open(os.path.join(tabs_dir, f"tab_{i}.session"), "w") as f:
                        f.write(dock.path)

        self.log_to_console("Settings saved.\n")

    def load_settings(self):
        """Loads settings from a persistent file on startup."""
        if self.settings.value("geometry"):
            self.restoreGeometry(self.settings.value("geometry"))
        else:
            self.center_window() 

        # Load tabs before restoring state
        if self.settings.value("general/save_tabs_enabled", False, type=bool):
            tab_paths = self.settings.value("saved_tabs", [])
            for i, path in enumerate(tab_paths):
                self.add_new_tab(path)
        
        if not self.findChildren(Tab):
            default_drive = self.settings.value("general/default_drive", "C:/")
            path = default_drive if QDir(default_drive).exists() else QDir.homePath()
            self.add_new_tab(path)

        if self.settings.value("windowState"):
            self.restoreState(self.settings.value("windowState"))

        theme_setting = self.settings.value("ui/theme", "System Default")
        self.apply_theme(theme_setting)

        if self.settings.value("first_launch", True, type=bool):
            QTimer.singleShot(100, self.show_welcome_message)
            self.settings.setValue("first_launch", False)

    def show_welcome_message(self):
        """Shows a welcome message dialog in the center of the main window."""
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Welcome to ByteSweep!")
        msg_box.setText("Thank you for using ByteSweep. You can find all available actions in the menu bar at the top.")
        msg_box.setStandardButtons(QMessageBox.Ok)
        msg_box.exec()

    def center_window(self):
        """Centers the main window on the screen with a default size."""
        screen = QGuiApplication.primaryScreen().geometry()
        default_size = QSize(1024, 768)
        self.resize(default_size)
        self.move(screen.center() - self.rect().center())

    def log_to_console(self, text):
        """Appends text to the developer console and the log file."""
        message = str(text).strip()
        if message:
            logging.info(message)
            self.console_dock.log(f"{message}\n")

    def closeEvent(self, event):
        """Overrides the close event to save settings before exiting."""
        self.save_settings()
        super().closeEvent(event)
