"""
ui/about.py — Single responsibility: About page with app info and developer profiles.
"""
import os
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QScrollArea, QFrame, QPushButton)
from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QPixmap, QDesktopServices, QFont

IMAGES_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), '..', '..', 'images'))

DEVELOPERS = [
    {
        'name':    'Dominic Oigo',
        'role':    'Lead Developer & ML Engineer',
        'school':  'Kisii University — Software Engineering',
        'email':   'dominicoigo8@gmail.com',
        'phone':   '+254 796 060 722',
        'bio':     (
            'Passionate software engineering student specializing in AI and '
            'machine learning for healthcare. Built the full classification '
            'pipeline, model training notebooks, and this desktop application.'
        ),
        'icon':    '👨‍💻',
    },
    {
        'name':    'Ian M.',
        'role':    'Co-Developer & Research Contributor',
        'school':  '',
        'email':   'ianm@gmail.com',
        'phone':   '',
        'bio':     (
            'Research contributor and co-developer. Assisted with dataset '
            'curation, model evaluation, and application design.'
        ),
        'icon':    '👨‍🔬',
    },
]


def _card(dev: dict) -> QWidget:
    card = QWidget()
    card.setObjectName('card')
    card.setMinimumWidth(340)

    layout = QVBoxLayout(card)
    layout.setContentsMargins(24, 20, 24, 20)
    layout.setSpacing(8)

    # icon + name row
    top = QHBoxLayout()
    icon_lbl = QLabel(dev['icon'])
    icon_lbl.setFont(QFont('Segoe UI', 32))
    icon_lbl.setFixedWidth(56)
    top.addWidget(icon_lbl)

    name_col = QVBoxLayout()
    name_lbl = QLabel(dev['name'])
    name_lbl.setFont(QFont('Segoe UI', 15, QFont.Weight.Bold))
    name_lbl.setStyleSheet('color:#FFFFFF;')
    name_col.addWidget(name_lbl)

    role_lbl = QLabel(dev['role'])
    role_lbl.setStyleSheet('color:#FF69B4; font-size:12px; font-weight:600;')
    name_col.addWidget(role_lbl)

    if dev['school']:
        school_lbl = QLabel(f'🎓 {dev["school"]}')
        school_lbl.setStyleSheet('color:#8A5A7A; font-size:11px;')
        name_col.addWidget(school_lbl)

    top.addLayout(name_col)
    layout.addLayout(top)

    # divider
    line = QFrame()
    line.setFrameShape(QFrame.Shape.HLine)
    line.setStyleSheet('color:#4A1040;')
    layout.addWidget(line)

    # bio
    bio = QLabel(dev['bio'])
    bio.setWordWrap(True)
    bio.setStyleSheet('color:#C0A0B8; font-size:12px; line-height:1.5;')
    layout.addWidget(bio)

    # contact
    if dev['email']:
        email_btn = QPushButton(f'✉  {dev["email"]}')
        email_btn.setObjectName('secondary')
        email_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        email_btn.setStyleSheet(
            'text-align:left; padding:6px 12px; font-size:12px;')
        email_btn.clicked.connect(
            lambda _, e=dev['email']: QDesktopServices.openUrl(
                QUrl(f'mailto:{e}')))
        layout.addWidget(email_btn)

    if dev['phone']:
        phone_lbl = QLabel(f'📞  {dev["phone"]}')
        phone_lbl.setStyleSheet('color:#8A5A7A; font-size:12px; padding:4px 0;')
        layout.addWidget(phone_lbl)

    return card


class AboutPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        outer.addWidget(scroll)

        content = QWidget()
        scroll.setWidget(content)
        root = QVBoxLayout(content)
        root.setContentsMargins(40, 30, 40, 30)
        root.setSpacing(0)

        # ── App info ──────────────────────────────────────────────────────
        title = QLabel('About Scancer AI')
        title.setObjectName('title')
        root.addWidget(title)
        root.addSpacing(16)

        # logo + description row
        info_row = QHBoxLayout()
        info_row.setSpacing(24)
        info_row.setAlignment(Qt.AlignmentFlag.AlignLeft)

        logo_path = os.path.join(IMAGES_DIR, 'logo.png')
        if os.path.isfile(logo_path):
            logo_lbl = QLabel()
            logo_lbl.setPixmap(QPixmap(logo_path).scaled(
                100, 100,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation))
            logo_lbl.setAlignment(Qt.AlignmentFlag.AlignTop)
            info_row.addWidget(logo_lbl)

        desc_col = QVBoxLayout()
        desc_col.setSpacing(6)

        version = QLabel('Scancer AI  ·  v1.0.0')
        version.setStyleSheet('color:#FF69B4; font-size:14px; font-weight:700;')
        desc_col.addWidget(version)

        desc = QLabel(
            'Scancer AI is a clinical AI consultation tool for breast cancer '
            'image analysis. It assists radiologists, oncologists, and clinicians '
            'in classifying breast tissue across four imaging modalities: '
            'Ultrasound, Histopathology, MRI, and CT/X-ray.\n\n'
            'Powered by EfficientNetB3 with two-phase transfer learning, the '
            'system delivers high-confidence diagnostic findings alongside '
            'structured clinical recommendations — acting as a second-opinion '
            'consultant at the point of care.'
        )
        desc.setWordWrap(True)
        desc.setStyleSheet('color:#C0A0B8; font-size:13px; line-height:1.6;')
        desc_col.addWidget(desc)

        # tech stack badges
        tech_row = QHBoxLayout()
        tech_row.setSpacing(8)
        for tech in ['Python 3.13', 'TensorFlow 2.20', 'EfficientNetB3',
                     'PyQt6', 'SQLite']:
            badge = QLabel(tech)
            badge.setStyleSheet(
                'background:#3A0A38; color:#FF69B4; border-radius:6px;'
                'padding:4px 10px; font-size:11px; font-weight:600;')
            tech_row.addWidget(badge)
        tech_row.addStretch()
        desc_col.addLayout(tech_row)

        info_row.addLayout(desc_col)
        root.addLayout(info_row)
        root.addSpacing(32)

        # awareness image strip
        awareness_path = os.path.join(IMAGES_DIR, 'breast_cancer_awareness.jpeg')
        if os.path.isfile(awareness_path):
            strip = QLabel()
            strip.setPixmap(QPixmap(awareness_path).scaled(
                700, 120,
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation))
            strip.setFixedHeight(120)
            strip.setStyleSheet('border-radius:12px;')
            strip.setScaledContents(False)
            strip.setAlignment(Qt.AlignmentFlag.AlignCenter)
            root.addWidget(strip)
            root.addSpacing(8)

        ribbon_note = QLabel('🎀  October is Breast Cancer Awareness Month — Early detection saves lives.')
        ribbon_note.setStyleSheet(
            'color:#FF69B4; font-size:12px; font-style:italic;')
        ribbon_note.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(ribbon_note)
        root.addSpacing(32)

        # ── Developers ────────────────────────────────────────────────────
        dev_title = QLabel('Developers')
        dev_title.setObjectName('section')
        root.addWidget(dev_title)
        root.addSpacing(14)

        dev_row = QHBoxLayout()
        dev_row.setSpacing(20)
        dev_row.setAlignment(Qt.AlignmentFlag.AlignLeft)
        for dev in DEVELOPERS:
            dev_row.addWidget(_card(dev))
        dev_row.addStretch()
        root.addLayout(dev_row)
        root.addSpacing(32)

        # ── Disclaimer ────────────────────────────────────────────────────
        disclaimer = QLabel(
            '⚕  Medical Disclaimer: Scancer AI is an AI-assisted diagnostic '
            'consultation tool designed to support — not replace — the clinical '
            'judgment of qualified medical professionals. All findings must be '
            'reviewed and confirmed by a licensed physician before any clinical '
            'decision is made. The system does not constitute a certified medical '
            'device under any regulatory framework.')
        disclaimer.setWordWrap(True)
        disclaimer.setStyleSheet(
            'background:#1A0010; color:#FF6688; font-size:12px; '
            'border:1px solid #4A1040; border-radius:10px; padding:14px;')
        root.addWidget(disclaimer)
        root.addStretch()
