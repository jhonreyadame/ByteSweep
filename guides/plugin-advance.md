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
    2. Bundle libraries like paramiko for SFTP within your .zip.  
    3. Create a QThread worker that takes connection details, performs the network operations (connect, list files, transfer), and emits signals (Signal) with the results (e.g., file\_list\_ready(list), transfer\_progress(int)).  
    4. Register a menu item that creates and adds your dock widget using main\_window.add\_dock\_widget().  
* **Application Lock / Password Protection:**  
  * **Logic:** This plugin type registers a special "startup hook."  
  * **Implementation ("startup\_hook"):** The PluginManager will look for this hook and execute its callback *before* the main window is shown.  
  * The callback function would instantiate and exec() a modal QDialog that asks for a password. If the password is correct, the dialog closes and the application continues loading. If not, it can call QApplication.quit().  
* **AI Assistants / Chatbots:**  
  * **Logic:** This is a combination of a custom UI, a worker thread, and potentially a large model file.  
  * **Implementation:**  
    1. The .zip package must contain the model file (e.g., a .tflite model).  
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
    "scheduled\_tasks": \[  
        {  
            "name": "Daily Temp Cleanup",  
            "schedule": "0 0 \* \* \*", // cron syntax for every day at midnight  
            "callback": "core.tasks.run\_daily\_cleanup"  
        }  
    \]

  * The PluginManager would maintain a central scheduler that runs these callbacks on a separate thread.  
* **Application Overrides ("core\_overrides" hook):**  
  * **Use Case:** A total conversion plugin that rebrands the application, changing its name and icon. This is a powerful and potentially dangerous hook.  
  * **Implementation:** The plugin provides values that the main window will use during its initialization.  
  * **Hook Example:**  
    "core\_overrides": {  
        "app\_name": "FileVerse Explorer",  
        "app\_icon\_path": "resources/icons/new\_icon.ico"  
    }

  * The PluginManager reads this hook at the earliest stage of startup and applies the changes.  
* **Exposing a Plugin API ("api" hook):**  
  * **Use Case:** A powerful FTP plugin could expose an API so that *other* plugins could command it to upload a file. This enables inter-plugin communication.  
  * **Implementation:** The plugin defines a class with publicly callable methods. The hook registers this class with the PluginManager.  
  * **Hook Example:**  
    "api": {  
        "class": "core.api.FTP\_API"  
    }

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