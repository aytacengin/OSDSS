"""Progress display shared by the Qt service modules and the customer wizard."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QProgressBar


def style_operation_dialog(dialog, layout, start_button):
    dialog.resize(510, 260)
    layout.setContentsMargins(18, 16, 18, 14)
    layout.setSpacing(10)
    start_button.setStyleSheet(
        "QPushButton {background: #087d71; color: white; border-radius: 5px; padding: 7px 14px;}"
        "QPushButton:disabled {background: #d4dfde; color: #425554;}"
    )


class OperationProgress(QProgressBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedHeight(19)
        self.setStyleSheet(
            "QProgressBar { background: #eaf0ef; border: 1px solid #cad9d6; "
            "border-radius: 5px; color: #143f3a; font-weight: 600; text-align: center; }"
            "QProgressBar::chunk { background: #77c6b7; border-radius: 4px; }"
        )
        self.hide()

    def waiting(self):
        self.setRange(0, 0)
        self.setTextVisible(False)
        self.show()

    def counted(self, done, total):
        if total <= 0:
            self.waiting()
            return
        self.setRange(0, total)
        self.setValue(max(0, min(done, total)))
        self.setFormat("%p%")
        self.setTextVisible(True)
        self.show()
