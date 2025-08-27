import os
import time
from PySide6.QtWidgets import (
    QTreeView, QFileSystemModel, QDockWidget, QMenu, QInputDialog, QStyledItemDelegate
)
from PySide6.QtCore import Qt, QDir
from PySide6.QtGui import QAction, QIcon, QPainter, QColor

class LockableTreeDelegate(QStyledItemDelegate):
    """
    A delegate to draw a lock icon next to locked files/folders.
    """
    def __init__(self, parent=None):
        super().__init__(parent)
        self.locked_items = set()
        # You would need to load a lock icon here, e.g., from a resource file
        # self.lock_icon = QIcon(":/icons/lock.png") 

    def paint(self, painter: QPainter, option, index):
        super().paint(painter, option, index)
        file_path = index.model().filePath(index)
        if file_path in self.locked_items:
            # This is a placeholder for drawing an icon. A real implementation
            # would use self.lock_icon.paint(painter, option.rect, ...)
            painter.save()
            painter.setBrush(QColor(255, 0, 0, 100))
            painter.drawRect(option.rect)
            painter.restore()


class FileTreeView(QTreeView):
    """ 
    A QTreeView with a custom context menu and double-click handling. 
    """
    def __init__(self, path, parent=None):
        super().__init__(parent)
        self.path = path
        model = QFileSystemModel()
        model.setRootPath(QDir.rootPath())
        self.setModel(model)
        self.setRootIndex(model.index(path))
        self.setSortingEnabled(True)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        
        self.delegate = LockableTreeDelegate(self)
        self.setItemDelegate(self.delegate)
        self.setSelectionMode(QTreeView.ExtendedSelection)

    def show_context_menu(self, pos):
        """Creates and shows a right-click context menu."""
        indexes = self.selectionModel().selectedIndexes()
        if not indexes:
            return

        menu = QMenu(self)
        
        # Actions for single selection
        if len(indexes) == 1:
            file_path = self.model().filePath(indexes[0])
            is_dir = self.model().isDir(indexes[0])

            open_action = QAction("Open", self)
            open_action.triggered.connect(lambda: handler.open_item(file_path, self.window().log_to_console))
            menu.addAction(open_action)

            if is_dir:
                scan_action = QAction("Scan Folder", self)
                menu.addAction(scan_action)
            menu.addSeparator()

        # Actions for single or multiple selections
        select_all_action = QAction("Select All", self)
        select_all_action.triggered.connect(self.selectAll)
        menu.addAction(select_all_action)
        menu.addSeparator()

        lock_action = QAction("Toggle Lock", self)
        lock_action.triggered.connect(self.toggle_lock_on_selected)
        menu.addAction(lock_action)

        delete_action = QAction("Safe Delete (Trash)", self)
        menu.addAction(delete_action)

        menu.exec(self.viewport().mapToGlobal(pos))

    def toggle_lock_on_selected(self):
        """Toggles the locked state for all selected items."""
        for index in self.selectionModel().selectedIndexes():
            if index.column() == 0: # Only act on the name column
                file_path = self.model().filePath(index)
                if file_path in self.delegate.locked_items:
                    self.delegate.locked_items.remove(file_path)
                else:
                    self.delegate.locked_items.add(file_path)
        self.viewport().update() # Redraw the view to show/hide locks


class Tab(QDockWidget):
    """
    Represents a single, dockable tab in the main window.
    """
    def __init__(self, path, is_main_tab=False, parent=None):
        if not path or not isinstance(path, str):
             path = QDir.homePath() # Fallback for safety
        
        tab_name = os.path.basename(os.path.normpath(path)) if path else "Home"
        super().__init__(tab_name, parent)
        
        self.setObjectName(f"Tab_{path.replace(':/', '_').replace('/', '_')}_{time.time()}")
        self.setAllowedAreas(Qt.AllDockWidgetAreas)
        
        self.path = path
        self.tree_view = FileTreeView(path)
        self.setWidget(self.tree_view)

# Import handler at the end to avoid circular import issues
from function import handler
