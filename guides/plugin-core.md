# **ByteSweep Plugin Guide, Part 1: Core Concepts & Structure**

Welcome to the ByteSweep Plugin Development Kit. This guide will cover the foundational concepts required to build powerful, packaged plugins. We will focus exclusively on the .zip package format, which is the standard for creating stable, distributable, and feature-rich extensions.

## **1\. The Plugin Philosophy: A Kernel-Based Approach**

ByteSweep's PluginManager is designed to be more than a simple loader; it acts as a central **kernel** for all plugins. This means:

* **Safety and Stability:** The manager validates, registers, and isolates plugins to prevent a single faulty plugin from crashing the entire application.  
* **Metadata-Driven:** Every plugin is defined by a plugin.json metadata file. This allows the manager to understand a plugin's identity, version, and dependencies before ever running its code.  
* **Lifecycle Management:** The manager controls the full lifecycle of a plugin, including safe loading, registration of features (hooks), and clean unloading during a restart.  
* **Extensibility via Hooks:** Plugins don't randomly modify the application. Instead, they register specific "hooks" (like adding a menu or a theme), and the manager integrates these features into the UI in a controlled manner.

## **2\. The .zip Package Structure**

Every plugin must be packaged as a .zip file with a specific internal structure. This ensures the PluginManager can find and validate all necessary components.

**Standard Plugin Structure:**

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

### **2.1. The META-INF/plugin.json File**

This file is **mandatory**. It is a JSON file that describes your plugin to the PluginManager.

{  
  "name": "Power Tools",  
  "author": "Your Name / Company",  
  "version": "1.1.0",  
  "description": "Adds advanced tools and a custom theme to ByteSweep.",  
  "license": "MIT",  
  "created\_date": "2025-08-30",  
  "entry\_point": "main.py"  
}

**Key Fields:**

* **name (string, required):** The unique, human-readable name of your plugin. This is used as the primary identifier. If another plugin with the same name is loaded, the one with the higher version number will take precedence.  
* **version (string, required):** The version of your plugin, preferably following [Semantic Versioning](https://semver.org/) (e.g., "1.0.0"). This will be used for update management in the future.  
* **author (string, required):** The name of the person or organization that created the plugin.  
* **description (string, optional):** A brief summary of what your plugin does. This is shown in the "Manage Plugins" dialog.  
* **entry\_point (string, required):** The relative path within the .zip file to the main Python script that contains the setup\_plugin function.

This concludes the first part of the guide. The next document will cover how to write the main.py entry point and register basic hooks like menus and themes.