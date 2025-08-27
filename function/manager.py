import os
import sys
import shutil
import json
import importlib.util
import zipfile
from PySide6.QtGui import QAction

class PluginManager:
    """
    A kernel for managing the entire lifecycle of ByteSweep plugins.
    It handles loading, validation, registration, and execution of plugin hooks.
    """
    def __init__(self, main_window):
        self.main_window = main_window
        self.plugins = {} # { name: { metadata, module, hooks, actions } }
        self.plugins_dir = os.path.join(os.path.dirname(__file__), "..", "plugins")
        os.makedirs(self.plugins_dir, exist_ok=True)
        self.core_overrides = {}

    def discover_and_load_plugins(self):
        """
        Discovers, validates, and loads all plugins from the plugins directory.
        This version exclusively supports the .zip package format.
        """
        self.main_window.log_to_console("--- Starting Plugin Discovery ---\n")
        disabled_plugins = self.main_window.settings.value("plugins/disabled", [], type=list)

        for filename in os.listdir(self.plugins_dir):
            if filename.endswith(".zip"):
                self._load_zip_plugin(os.path.join(self.plugins_dir, filename), disabled_plugins)

        self._process_core_overrides()
        self._register_all_hooks()
        self.main_window.log_to_console("--- Plugin Discovery Finished ---\n")

    def _load_zip_plugin(self, path, disabled_list):
        """Loads a plugin from a .zip archive."""
        try:
            with zipfile.ZipFile(path, 'r') as zf:
                if 'META-INF/plugin.json' not in zf.namelist():
                    self.main_window.log_to_console(f"ERROR: Invalid plugin package '{os.path.basename(path)}'. Missing META-INF/plugin.json.\n")
                    return

                with zf.open('META-INF/plugin.json') as meta_file:
                    metadata = json.load(meta_file)
                
                name = metadata.get("name")
                if not name:
                    self.main_window.log_to_console(f"ERROR: Plugin metadata in '{os.path.basename(path)}' is missing a name.\n")
                    return

                if name in disabled_list:
                    self.main_window.log_to_console(f"Skipping disabled plugin: {name}\n")
                    return
                
                if name in self.plugins:
                    self.main_window.log_to_console(f"Overriding plugin '{name}' with new version from {os.path.basename(path)}.\n")

                extract_path = os.path.join(self.plugins_dir, f".{name}_extracted")
                if os.path.exists(extract_path):
                    shutil.rmtree(extract_path)
                os.makedirs(extract_path)
                zf.extractall(extract_path)

                entry_point = metadata.get("entry_point", "main.py")
                module_path = os.path.join(extract_path, entry_point)
                
                if not os.path.exists(module_path):
                    self.main_window.log_to_console(f"ERROR: Entry point '{entry_point}' not found for plugin '{name}'.\n")
                    shutil.rmtree(extract_path)
                    return

                self._import_and_register(name, module_path, metadata)

        except Exception as e:
            self.main_window.log_to_console(f"ERROR: Failed to load zip plugin '{os.path.basename(path)}': {e}\n")

    def _import_and_register(self, name, module_path, metadata):
        """Imports a module from a path and registers it as a plugin."""
        try:
            spec = importlib.util.spec_from_file_location(name, module_path)
            module = importlib.util.module_from_spec(spec)
            
            module_dir = os.path.dirname(module_path)
            if module_dir not in sys.path:
                sys.path.insert(0, module_dir)

            spec.loader.exec_module(module)

            if module_dir in sys.path:
                sys.path.remove(module_dir)

            hooks = module.setup_plugin(self.main_window) if hasattr(module, 'setup_plugin') else {}
            
            self.plugins[name] = {"metadata": metadata, "module": module, "hooks": hooks or {}, "actions": []}
            self.main_window.log_to_console(f"Validated and loaded plugin: {name} (Version: {metadata.get('version', 'N/A')})\n")

        except Exception as e:
            self.main_window.log_to_console(f"ERROR: Could not execute plugin '{name}': {e}\n")

    def _process_core_overrides(self):
        """Processes hooks that must run before the main window is fully initialized."""
        for name, data in self.plugins.items():
            if "core_overrides" in data["hooks"]:
                self.core_overrides.update(data["hooks"]["core_overrides"])
        
        if self.core_overrides:
            self.main_window.apply_core_overrides(self.core_overrides)

    def _register_all_hooks(self):
        """Iterates through loaded plugins and registers all their hooks."""
        for name, data in self.plugins.items():
            hooks = data["hooks"]
            if "startup_hook" in hooks:
                self._run_startup_hook(name, hooks["startup_hook"])
            if "themes" in hooks:
                self._register_themes(name, hooks["themes"])
            if "menus" in hooks:
                self._register_menus(name, hooks["menus"])
            if "cleaners" in hooks:
                self._register_cleaners(name, hooks["cleaners"])
            if "dock_widgets" in hooks:
                self._register_dock_widgets(name, hooks["dock_widgets"])

    def get_context_menu_hooks(self, target_type):
        """Gets all registered context menu hooks for a specific target type ('file' or 'folder')."""
        hooks = []
        for name, data in self.plugins.items():
            if "context_menus" in data["hooks"]:
                for hook in data["hooks"]["context_menus"]:
                    if hook.get("target") == target_type or hook.get("target") == "all":
                        hooks.append((data["module"], hook))
        return hooks

    def _run_startup_hook(self, plugin_name, hook):
        module = self.plugins[plugin_name]["module"]
        callback = getattr(module, hook["callback"], None)
        if callable(callback):
            callback()

    def _register_themes(self, plugin_name, themes):
        for theme_info in themes:
            self.main_window.register_custom_theme(theme_info['name'], theme_info['qss_path'])

    def _register_menus(self, plugin_name, menus):
        for menu_info in menus:
            target_menu = self.main_window.get_or_create_menu(menu_info['parent'])
            if menu_info.get('separator'):
                target_menu.addSeparator()
            else:
                action = QAction(menu_info['text'], self.main_window)
                if 'shortcut' in menu_info:
                    action.setShortcut(menu_info['shortcut'])
                
                module = self.plugins[plugin_name]["module"]
                if 'callback' in menu_info and hasattr(module, menu_info['callback']):
                    action.triggered.connect(getattr(module, menu_info['callback']))
                
                target_menu.addAction(action)
                self.plugins[plugin_name]["actions"].append(action)

    def _register_cleaners(self, plugin_name, cleaners):
        for cleaner_info in cleaners:
            module = self.plugins[plugin_name]["module"]
            cleaner_module_name = cleaner_info["module"]
            # This assumes the cleaner module is within the plugin's package
            cleaner_module = importlib.import_module(f"{plugin_name}.{cleaner_module_name}")
            if cleaner_module:
                self.main_window.register_cleaner(cleaner_info["name"], cleaner_module)

    def _register_dock_widgets(self, plugin_name, widgets):
        for widget_info in widgets:
            module = self.plugins[plugin_name]["module"]
            class_path = widget_info["class"].split('.')
            class_name = class_path[-1]
            module_name = ".".join(class_path[:-1])
            widget_module = importlib.import_module(f"{plugin_name}.{module_name}")
            if widget_module and hasattr(widget_module, class_name):
                WidgetClass = getattr(widget_module, class_name)
                self.main_window.add_dock_widget(widget_info["name"], WidgetClass, widget_info["area"])
