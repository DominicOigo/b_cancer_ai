"""
ui/settings.py — Single responsibility: app settings (model paths, threshold, theme).
"""
import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QLineEdit, QSlider, QFileDialog,
                              QMessageBox)
from PyQt6.QtCore import Qt
from core import predictor


class SettingsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(40, 30, 40, 30)
        root.setSpacing(24)

        title = QLabel('Settings')
        title.setObjectName('title')
        root.addWidget(title)

        # ── Model paths ──
        paths_title = QLabel('Model Paths')
        paths_title.setObjectName('section')
        root.addWidget(paths_title)

        self._path_edits: dict[str, QLineEdit] = {}
        for modality in predictor.MODALITY_CONFIG:
            row = QHBoxLayout()
            row.setSpacing(10)

            lbl = QLabel(modality)
            lbl.setFixedWidth(140)
            lbl.setStyleSheet('color:#A0B8E0; font-size:13px;')
            row.addWidget(lbl)

            edit = QLineEdit(predictor.get_model_path(modality))
            edit.setReadOnly(True)
            row.addWidget(edit)
            self._path_edits[modality] = edit

            status = '✅' if predictor.is_model_available(modality) else '❌'
            status_lbl = QLabel(status)
            status_lbl.setFixedWidth(24)
            row.addWidget(status_lbl)

            browse = QPushButton('Browse')
            browse.setObjectName('secondary')
            browse.setFixedWidth(80)
            browse.setCursor(Qt.CursorShape.PointingHandCursor)
            browse.clicked.connect(
                lambda _, m=modality: self._browse_model(m))
            row.addWidget(browse)
            root.addLayout(row)

        # ── Confidence threshold ──
        root.addSpacing(10)
        thresh_title = QLabel('Confidence Threshold')
        thresh_title.setObjectName('section')
        root.addWidget(thresh_title)

        thresh_row = QHBoxLayout()
        self._thresh_slider = QSlider(Qt.Orientation.Horizontal)
        self._thresh_slider.setRange(50, 99)
        self._thresh_slider.setValue(70)
        self._thresh_slider.setFixedWidth(300)
        self._thresh_slider.valueChanged.connect(self._update_thresh_label)
        thresh_row.addWidget(self._thresh_slider)

        self._thresh_label = QLabel('70%')
        self._thresh_label.setStyleSheet('color:#00D4FF; font-size:13px; min-width:40px;')
        thresh_row.addWidget(self._thresh_label)
        thresh_row.addStretch()
        root.addLayout(thresh_row)

        thresh_desc = QLabel(
            'Predictions below this threshold will be flagged as low-confidence.')
        thresh_desc.setStyleSheet('color:#5A7AB5; font-size:12px;')
        root.addWidget(thresh_desc)

        root.addStretch()

        # ── Save button ──
        save_btn = QPushButton('💾  Save Settings')
        save_btn.setObjectName('primary')
        save_btn.setFixedWidth(180)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self._save)
        root.addWidget(save_btn)

    def _browse_model(self, modality: str):
        path, _ = QFileDialog.getOpenFileName(
            self, f'Select {modality} Model', '', 'Keras Models (*.h5 *.keras)')
        if path:
            self._path_edits[modality].setText(path)

    def _update_thresh_label(self, val: int):
        self._thresh_label.setText(f'{val}%')

    def _save(self):
        QMessageBox.information(self, 'Settings', 'Settings saved.')
