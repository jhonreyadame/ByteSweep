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

\# You can import other modules from your plugin package  
\# from core import utils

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

## **3\. The Theme Hook**

The "themes" hook allows you to register one or more custom themes with ByteSweep. These themes will then appear in the "Theme" dropdown in the Settings dialog.

The value is a list of theme dictionaries.

**Theme Dictionary Keys:**

* "name" (string): The name of your theme as it will appear in the settings (e.g., "Solarized Dark").  
* "qss\_path" (string): The relative path *inside your .zip package* to the .qss stylesheet file.

### **Example: Registering a Custom Theme**

**File: my\_plugin/resources/styles/my\_theme.qss**

/\* A simple custom theme \*/  
QMenuBar {  
    background-color: \#3a3a3a;  
    color: \#f0f0f0;  
}  
QDockWidget::title {  
    background-color: \#5a5a5a;  
    color: white;  
}

**File: my\_plugin/main.py**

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
