# **ByteSweep Plugin Guide, Part 1: Core Concepts & Structure**

Welcome to the ByteSweep Plugin Development Kit. This guide will cover the foundational concepts required to build powerful, packaged plugins. We will focus exclusively on the .zip package format, which is the standard for creating stable, distributable, and feature-rich extensions.

## **1\. The Plugin Philosophy: A Kernel-Based Approach**

ByteSweep's PluginManager is designed to be more than a simple loader; it acts as a central **kernel** for all plugins. This means:

* **Safety and Stability:** The manager validates, registers, and isolates plugins to prevent a single faulty plugin from crashing the entire application.  
* **Metadata-Driven:** Every plugin is defined by a plugin.json metadata file. This allows the manager to understand a plugin's identity, version, and dependencies before ever running its code.  
* **Lifecycle Management:** The manager controls the full lifecycle of a plugin, including safe loading, registration of features (hooks), and clean unloading during a restart.  
* **Extensibility via Hooks:** Plugins don't randomly modify the application. Instead, they register specific "hooks" (like adding a menu or a theme), and the manager integrates these features into the UI in a controlled manner.

## **2\. The .zip Package Structure**

Every plugin must be packaged as a `.zip` file with a specific internal structure. This ensures the PluginManager can find and validate all necessary components.

**Standard Plugin Structure:**
```
my\_plugin.zip/  
│  
├── META-INF/  
│   └── plugin.json         \# (Required) The heart of your plugin.  
│  
├── main.py                 \# (Required) The entry point defined in plugin.json.  
│  
├── core/                   \# (Optional) Your plugin's internal logic.  
│   ├── \_\_init\_\_.py  
│   └── engine.py  
│  
└── resources/              \# (Optional) All non-code assets.  
    ├── icons/  
    │   └── my\_icon.png  
    └── styles/  
        └── custom\_theme.qss
```
### **2.1. The META-INF/plugin.json File**

This file is **mandatory**. It is a JSON file that describes your plugin to the PluginManager.
```
{  
  "name": "Power Tools",  
  "author": "Your Name / Company",  
  "version": "1.1.0",  
  "description": "Adds advanced tools and a custom theme to ByteSweep.",  
  "license": "MIT",  
  "created\_date": "2025-08-30",  
  "entry\_point": "main.py"  
}
```
**Key Fields:**

* **name (string, required):** The unique, human-readable name of your plugin. This is used as the primary identifier. If another plugin with the same name is loaded, the one with the higher version number will take precedence.  
* **version (string, required):** The version of your plugin, preferably following [Semantic Versioning](https://semver.org/) (e.g., "1.0.0"). This will be used for update management in the future.  
* **author (string, required):** The name of the person or organization that created the plugin.  
* **description (string, optional):** A brief summary of what your plugin does. This is shown in the "Manage Plugins" dialog.  
* **entry\_point (string, required):** The relative path within the `.zip` file to the main Python script that contains the setup\_plugin function.

This concludes the first part of the guide. The next document will cover how to write the main.py entry point and register basic hooks like menus and themes.

# **ByteSweep Plugin Guide, Part 2: Basic Hooks (Menus & Themes)**

This guide covers the practical implementation of your plugin's entry point, main.py, and how to register the most common features: custom menus, actions, and themes.

## **1\. The setup\_plugin Entry Point**

Inside the Python file specified as your entry\_point (e.g., main.py), you must have a function named setup\_plugin.

* setup\_plugin(main\_window) \-\> dict or None  
  The PluginManager calls this function after loading your plugin's module. It is your one opportunity to register all your features with the application.  
  * **main\_window**: An instance of the main application window. Use this to connect signals or call public API methods.  
  * **Return Value**: A dictionary where keys are hook types (e.g., "menus", "themes") and values are lists of definitions.

## **2\. The Menu Hook**

The "menus" hook allows you to add new top-level menus or add items to existing menus. The value is a list of menu item dictionaries.

**Menu Item Dictionary Keys:**

* "parent" (string): The name of the top-level menu to add this item to (e.g., "File", "Actions"). If the menu doesn't exist, the PluginManager will create it.  
* "text" (string): The text displayed on the menu item.  
* "callback" (string): The name of a function *within your plugin's entry point module* to call when the item is clicked.  
* "shortcut" (string, optional): A keyboard shortcut (e.g., "Ctrl+Alt+P"). Ensure it doesn't conflict with core shortcuts.  
* "separator" (bool, optional): If true, this item will be a separator line instead of a clickable item.

### **Example: Adding a "Tools" Menu**

This main.py creates a new "Tools" menu and adds an item to the existing "File" menu.

**File: my\_plugin/main.py**
```
# You can import other modules from your plugin package  
# from core import utils

def my\_tool\_callback():  
    """This function is called when the 'Launch My Tool' menu item is clicked."""  
    print("My custom tool was launched\!")  
    \# Here you would open a custom dialog, run a process, etc.

def export\_callback():  
    """Called when the 'Export' item is clicked."""  
    print("Exporting data...")

def setup\_plugin(main\_window):  
    """Registers all hooks for this plugin."""  
      
    menu\_hooks \= \[  
        {  
            "parent": "Tools",  
            "text": "Launch My Tool",  
            "shortcut": "Ctrl+Alt+T",  
            "callback": "my\_tool\_callback"  
        },  
        {  
            "parent": "Tools",  
            "separator": True  
        },  
        {  
            "parent": "File",  
            "text": "Export Plugin Data",  
            "callback": "export\_callback"  
        }  
    \]  
      
    return {  
        "menus": menu\_hooks  
    }
```
## **3\. The Theme Hook**

The "themes" hook allows you to register one or more custom themes with ByteSweep. These themes will then appear in the "Theme" dropdown in the Settings dialog.

The value is a list of theme dictionaries.

**Theme Dictionary Keys:**

* "name" (string): The name of your theme as it will appear in the settings (e.g., "Solarized Dark").  
* "qss\_path" (string): The relative path *inside your `.zip` package* to the `.qss` stylesheet file.

### **Example: Registering a Custom Theme**

**File: my\_plugin/resources/styles/my\_theme.qss**
```
/\* A simple custom theme \*/  
QMenuBar {  
    background-color: \#3a3a3a;  
    color: \#f0f0f0;  
}  
QDockWidget::title {  
    background-color: \#5a5a5a;  
    color: white;  
}
```
**File: my\_plugin/main.py**
```
def setup\_plugin(main\_window):  
    """Registers all hooks for this plugin."""  
      
    theme\_hooks \= \[  
        {  
            "name": "My Custom Theme",  
            "qss\_path": "resources/styles/my\_theme.qss"  
        }  
    \]  
      
    return {  
        "themes": theme\_hooks  
    }  
```
# **ByteSweep Plugin Guide, Part 3: Advanced Capabilities & Architecture**

The ByteSweep plugin kernel is designed for deep, stable integration. While basic hooks cover common use cases, the architecture allows for nearly unlimited extension of the application's functionality. This guide provides a detailed architectural overview for building complex, professional-grade plugins.

## **1\. Architectural Foundation: The main\_window API**

The key to advanced plugins is the main\_window object passed to your setup\_plugin function. This object is your gateway to the application's core. To ensure stability, direct manipulation of UI widgets is discouraged. Instead, plugins should use the safe, high-level API provided by the main\_window.

**Key main\_window API Methods (Conceptual):**

* main\_window.log\_to\_console(text): Write messages to the developer console.  
* main\_window.get\_or\_create\_menu(name): Get a reference to a top-level menu, creating it if it doesn't exist. This is essential for plugins that want to add their own top-level category.  
* main\_window.add\_action\_to\_menu(menu\_name, action): Add a pre-configured QAction to a specific menu.  
* main\_window.register\_custom\_theme(name, path): Add a new theme to the Settings dialog.  
* main\_window.get\_current\_tab(): Returns the currently focused Tab (QDockWidget) instance, from which you can get the path (tab.path) and the QTreeView (tab.tree\_view).  
* main\_window.settings: Access the application's global QSettings object to store plugin configuration under a unique key (e.g., plugins/MyPluginName/setting1).  
* main\_window.add\_dock\_widget(area, widget): Safely add a custom QDockWidget (like a chatbot panel or an FTP client) to the main window's layout.

## **2\. Implementing Complex Features: A Deeper Dive**

Here is a guide to implementing the advanced features you envisioned, focusing on best practices within the ByteSweep kernel.

* **Custom Settings & Plugin-Specific Dialogs:**  
  * **Logic:** Your plugin should bundle its own QDialog for settings. Register a menu item (e.g., "Tools" \-\> "My Plugin Settings") that, when clicked, instantiates and shows your dialog.  
  * **Persistence:** Use main\_window.settings.setValue('plugins/MyPlugin/my\_setting', value) to save data. This keeps all plugin settings organized in the central app\_settings.ini file.  
* **Soundboards & UI Feedback:**  
  * **Logic:** This is achieved by installing an "event filter" on the application.  
  * **Implementation:**  
    1. Create a QObject subclass in your plugin.  
    2. Re-implement the eventFilter(self, watched, event) method. Inside, check for events like QEvent.MouseButtonPress.  
    3. If it's the right event, play a sound (using libraries like PySide6.QtMultimedia) and then return False to let the event continue to its destination.  
    4. In your setup\_plugin function, instantiate your filter and install it: main\_window.installEventFilter(my\_event\_filter).  
* **API/FTP/SFTP Integration:**  
  * **Logic:** All network operations **must** be performed on a background thread to prevent freezing the UI.  
  * **Implementation:**  
    1. Design a custom QDockWidget for your UI (server address, username, file listings).  
    2. Bundle libraries like paramiko for SFTP within your `.zip`.  
    3. Create a QThread worker that takes connection details, performs the network operations (connect, list files, transfer), and emits signals (Signal) with the results (e.g., file\_list\_ready(list), transfer\_progress(int)).  
    4. Register a menu item that creates and adds your dock widget using main\_window.add\_dock\_widget().  
* **Application Lock / Password Protection:**  
  * **Logic:** This plugin type registers a special "startup hook."  
  * **Implementation ("startup\_hook"):** The PluginManager will look for this hook and execute its callback *before* the main window is shown.  
  * The callback function would instantiate and exec() a modal QDialog that asks for a password. If the password is correct, the dialog closes and the application continues loading. If not, it can call QApplication.quit().  
* **AI Assistants / Chatbots:**  
  * **Logic:** This is a combination of a custom UI, a worker thread, and potentially a large model file.  
  * **Implementation:**  
    1. The `.zip` package must contain the model file (e.g., a .tflite model).  
    2. The UI is a custom QDockWidget with a QTextEdit for input and another for displaying conversation.  
    3. The AI inference (running the model) is performed in a dedicated QThread to prevent UI freezes. The thread takes text input via a signal and emits the model's response via another signal.  
    4. The plugin registers a menu item like "View" \-\> "AI Assistant" that shows/hides the dock widget.

## **3\. The Richer Hook System: A Formal Specification**

To make these advanced features possible, the setup\_plugin function can return a dictionary with the following formally defined hooks.

* "menus": (List of Dicts) As defined in Part 2\.  
* "themes": (List of Dicts) As defined in Part 2\.  
* "cleaners": (List of Dicts) Register a new custom cleaner.  
  * {"name": "My Custom Cleaner", "module": "core.my\_cleaner"}  
  * The specified module must contain get\_cleaner\_info() and run\_scan() functions.  
* "startup\_hook": (Dict) A function to run before the main window is shown.  
  * {"callback": "run\_on\_startup"}  
* "context\_menus": (List of Dicts) Add items to the file manager's right-click menu.  
  * {"target": "file", "text": "Analyze with My Tool", "callback": "analyze\_file"}  
  * target can be "file", "folder", or "all".  
* "dock\_widgets": (List of Dicts) Register a custom dockable panel (like a chatbot or FTP client).  
  * {"name": "AI Assistant", "class": "core.ui.AssistantWidget", "area": "right"}  
  * The manager will import the class, instantiate it, and add it to the specified dock area. area can be "left", "right", "bottom".

## **4\. Advanced Hooks & Plugin API**

For plugins that need to fundamentally alter or communicate with each other, the kernel supports an even more advanced set of hooks and patterns.

* **Scheduled Tasks ("scheduled\_tasks" hook):**  
  * **Use Case:** A plugin that automatically cleans a specific folder every day at midnight or performs a backup on a schedule.  
  * **Implementation:** The plugin registers a task with a callback and a schedule (defined using cron syntax).  
  * **Hook Example:**  
```
    "scheduled\_tasks": \[  
        {  
            "name": "Daily Temp Cleanup",  
            "schedule": "0 0 \* \* \*", // cron syntax for every day at midnight  
            "callback": "core.tasks.run\_daily\_cleanup"  
        }  
    \]
```
  * The PluginManager would maintain a central scheduler that runs these callbacks on a separate thread.  
* **Application Overrides ("core\_overrides" hook):**  
  * **Use Case:** A total conversion plugin that rebrands the application, changing its name and icon. This is a powerful and potentially dangerous hook.  
  * **Implementation:** The plugin provides values that the main window will use during its initialization.  
  * **Hook Example:**  
```
    "core\_overrides": {  
        "app\_name": "FileVerse Explorer",  
        "app\_icon\_path": "resources/icons/new\_icon.ico"  
    }
```
  * The PluginManager reads this hook at the earliest stage of startup and applies the changes.  
* **Exposing a Plugin API ("api" hook):**  
  * **Use Case:** A powerful FTP plugin could expose an API so that *other* plugins could command it to upload a file. This enables inter-plugin communication.  
  * **Implementation:** The plugin defines a class with publicly callable methods. The hook registers this class with the PluginManager.  
  * **Hook Example:**  
```
    "api": {  
        "class": "core.api.FTP\_API"  
    }
```
  * Other plugins can then access this API via the manager: main\_window.plugin\_manager.get\_api("FTP\_Plugin\_Name").upload\_file(...).  
* **Inter-Process Communication (IPC) for Tab Transfer:**  
  * **Use Case:** Dragging a tab out of one ByteSweep window and dropping it onto another.  
  * **Logic:** This is the pinnacle of plugin complexity and requires OS-level communication.  
  * **Implementation:**  
    1. A plugin would register a custom QLocalServer to listen for connections from other ByteSweep instances.  
    2. When a tab drag is initiated, the plugin serializes the tab's state (its path and other properties) into a JSON or binary format.  
    3. It uses QLocalSocket to connect to the other window's server and send the serialized data.  
    4. The receiving window's plugin listens for the newConnection signal, reads the data, and calls main\_window.add\_new\_tab(path) to recreate the tab.  
    5. The original window then safely closes the dragged tab.

By building plugins that conform to this hook-based architecture, you ensure stability and forward compatibility with all future versions of ByteSweep.
