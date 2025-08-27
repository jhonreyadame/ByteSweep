from PySide6.QtWidgets import QDockWidget, QTextEdit
from PySide6.QtGui import QTextCursor
from PySide6.QtCore import Qt

class ConsoleDock(QDockWidget):
    """
    A dockable widget that contains the developer console.
    """
    def __init__(self, parent=None):
        super().__init__("Developer Console", parent)
        self.setObjectName("DeveloperConsoleDock") # For saving state
        self.setAllowedAreas(Qt.BottomDockWidgetArea)

        self.console_text_edit = QTextEdit()
        self.console_text_edit.setObjectName("DeveloperConsole")
        self.console_text_edit.setReadOnly(True)
        self.setWidget(self.console_text_edit)

    def log(self, text):
        """Appends a message to the console's text edit."""
        self.console_text_edit.moveCursor(QTextCursor.End)
        self.console_text_edit.insertPlainText(str(text))
