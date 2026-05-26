"""
ui/history.py — Single responsibility: display and manage prediction history.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTableWidget, QTableWidgetItem,
                              QHeaderView, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor
from core import history_db


CLASS_COLORS = {
    'normal':    '#00FF88',
    'benign':    '#FFD700',
    'malignant': '#FF4466',
}


class HistoryPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(40, 30, 40, 30)
        root.setSpacing(16)

        # header
        hdr = QHBoxLayout()
        title = QLabel('Prediction History')
        title.setObjectName('title')
        hdr.addWidget(title)
        hdr.addStretch()

        refresh_btn = QPushButton('🔄  Refresh')
        refresh_btn.setObjectName('secondary')
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.clicked.connect(self.load)
        hdr.addWidget(refresh_btn)

        clear_btn = QPushButton('🗑  Clear All')
        clear_btn.setObjectName('danger')
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.clicked.connect(self._clear_all)
        hdr.addWidget(clear_btn)
        root.addLayout(hdr)

        # table
        self._table = QTableWidget()
        self._table.setColumnCount(5)
        self._table.setHorizontalHeaderLabels(
            ['#', 'Timestamp', 'Modality', 'Prediction', 'Confidence'])
        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch)
        self._table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows)
        self._table.verticalHeader().setVisible(False)
        root.addWidget(self._table)

        self._count_label = QLabel('')
        self._count_label.setStyleSheet('color:#5A7AB5; font-size:12px;')
        root.addWidget(self._count_label)

        self.load()

    def load(self):
        records = history_db.get_all()
        self._table.setRowCount(len(records))
        for row, rec in enumerate(records):
            items = [
                str(rec['id']),
                rec['timestamp'],
                rec['modality'],
                rec['top_class'].upper(),
                f"{rec['confidence']*100:.1f}%",
            ]
            for col, text in enumerate(items):
                item = QTableWidgetItem(text)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if col == 3:
                    color = CLASS_COLORS.get(rec['top_class'], '#E0E8FF')
                    item.setForeground(QColor(color))
                self._table.setItem(row, col, item)

        self._count_label.setText(f'{len(records)} record(s) total')

    def _clear_all(self):
        reply = QMessageBox.question(
            self, 'Clear History',
            'Delete all prediction history?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            history_db.clear_all()
            self.load()
