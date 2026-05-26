"""
ui/help.py — Single responsibility: help page with FAQ accordion and shortcuts.
"""
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
                              QLabel, QPushButton, QFrame)
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont


FAQ = [
    ('What imaging modalities does Scancer AI support?',
     'Ultrasound, Histopathology (BreakHis 400X), MRI, and CT/X-ray colorized images. '
     'Select the correct modality before loading a patient image to ensure the right model is used.'),
    ('How do I load a patient image?',
     'On the Analyze page, drag and drop the image file into the drop zone, or click "Browse" '
     'to open a file picker. Accepted formats: PNG, JPG, JPEG, BMP.'),
    ('Where should the trained model files be placed?',
     'Place all .h5 model files in the /models/ directory at the project root. '
     'The expected filenames are: ultrasound_model.h5, histopathology_model.h5, '
     'mri_model.h5, ct_xray_model.h5.'),
    ('How is the confidence score calculated?',
     'The model outputs a softmax probability distribution across all classes. '
     'The highest probability is reported as the confidence score for the top finding.'),
    ('Can I save a report for the patient record?',
     'Yes. On the Results page, click "Save Clinical Report" to export a structured '
     'text report including the finding, confidence, class breakdown, and clinical recommendation.'),
    ('Is this tool a replacement for a radiologist or pathologist?',
     'No. Scancer AI is an AI-assisted consultation tool. It is designed to support '
     'clinical decision-making, not replace it. All findings must be reviewed and '
     'confirmed by a qualified and licensed physician.'),
    ('What does the clinical recommendation mean?',
     'The recommendation is generated based on the top predicted class: Normal suggests '
     'routine follow-up; Benign suggests correlation and possible 6-month imaging; '
     'Malignant triggers an urgent referral recommendation. These are guidelines only.'),
    ('Why is the model not loading?',
     'Ensure the correct .h5 file exists in /models/ and was saved using model.save() '
     'from the training notebook. You can also verify or change the model path in Settings.'),
]

SHORTCUTS = [
    ('Ctrl+O',  'Open image file'),
    ('Ctrl+R',  'Run analysis'),
    ('Ctrl+S',  'Save report'),
    ('Ctrl+H',  'Go to History'),
    ('Escape',  'Go back / clear'),
]


class AccordionItem(QWidget):
    def __init__(self, question: str, answer: str, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self._btn = QPushButton(f'  ▶  {question}')
        self._btn.setObjectName('secondary')
        self._btn.setCheckable(True)
        self._btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn.setStyleSheet(
            'text-align:left; padding:12px 16px; border-radius:8px;'
            'font-size:13px; font-weight:600;')
        self._btn.clicked.connect(self._toggle)
        layout.addWidget(self._btn)

        self._body = QLabel(answer)
        self._body.setWordWrap(True)
        self._body.setStyleSheet(
            'background:#080F22; color:#A0B8E0; font-size:12px;'
            'padding:12px 20px; border-radius:0 0 8px 8px;')
        self._body.setMaximumHeight(0)
        layout.addWidget(self._body)

    def _toggle(self, checked: bool):
        self._btn.setText(
            f'  {"▼" if checked else "▶"}  {self._btn.text()[4:]}')
        target = self._body.sizeHint().height() if checked else 0
        anim = QPropertyAnimation(self._body, b'maximumHeight', self)
        anim.setDuration(200)
        anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        anim.setEndValue(target)
        anim.start(QPropertyAnimation.DeletionPolicy.DeleteWhenStopped)


class HelpPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        root = QVBoxLayout(self)
        root.setContentsMargins(40, 30, 40, 30)
        root.setSpacing(20)

        title = QLabel('Help & Documentation')
        title.setObjectName('title')
        root.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        inner = QWidget()
        inner_layout = QVBoxLayout(inner)
        inner_layout.setSpacing(8)
        inner_layout.setContentsMargins(0, 0, 0, 0)

        # FAQ
        faq_title = QLabel('Frequently Asked Questions')
        faq_title.setObjectName('section')
        inner_layout.addWidget(faq_title)

        for q, a in FAQ:
            inner_layout.addWidget(AccordionItem(q, a))

        inner_layout.addSpacing(20)

        # Shortcuts
        kb_title = QLabel('Keyboard Shortcuts')
        kb_title.setObjectName('section')
        inner_layout.addWidget(kb_title)

        for key, desc in SHORTCUTS:
            row = QHBoxLayout()
            key_lbl = QLabel(key)
            key_lbl.setFixedWidth(100)
            key_lbl.setStyleSheet(
                'background:#0A1628; border:1px solid #1E3A6E; border-radius:6px;'
                'color:#00D4FF; font-family:monospace; font-size:12px; padding:4px 8px;')
            desc_lbl = QLabel(desc)
            desc_lbl.setStyleSheet('color:#A0B8E0; font-size:13px;')
            row.addWidget(key_lbl)
            row.addWidget(desc_lbl)
            row.addStretch()
            inner_layout.addLayout(row)

        inner_layout.addSpacing(20)

        # About
        about_title = QLabel('About')
        about_title.setObjectName('section')
        inner_layout.addWidget(about_title)

        about = QLabel(
            'Scancer AI v1.0.0\n'
            'Multi-modal classification using EfficientNetB3 transfer learning.\n'
            'Supports Ultrasound, Histopathology, MRI, and CT/X-ray imaging.\n\n'
            '⚠ For research and educational use only. Not for clinical diagnosis.')
        about.setStyleSheet('color:#A0B8E0; font-size:13px; line-height:1.6;')
        about.setWordWrap(True)
        inner_layout.addWidget(about)
        inner_layout.addStretch()

        scroll.setWidget(inner)
        root.addWidget(scroll)
