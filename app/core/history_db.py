"""
core/history_db.py — Single responsibility: persist and retrieve prediction history.
"""
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'history.db')


def _conn():
    return sqlite3.connect(os.path.abspath(DB_PATH))


def init_db():
    with _conn() as c:
        c.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp  TEXT,
                modality   TEXT,
                image_path TEXT,
                top_class  TEXT,
                confidence REAL,
                all_classes TEXT,
                all_scores  TEXT
            )
        ''')


def save_prediction(modality: str, image_path: str, result: dict):
    with _conn() as c:
        c.execute('''
            INSERT INTO predictions
            (timestamp, modality, image_path, top_class, confidence, all_classes, all_scores)
            VALUES (?,?,?,?,?,?,?)
        ''', (
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            modality,
            image_path,
            result['top_class'],
            result['top_confidence'],
            ','.join(result['classes']),
            ','.join(f"{v:.4f}" for v in result['confidences']),
        ))


def get_all() -> list[dict]:
    with _conn() as c:
        rows = c.execute(
            'SELECT id,timestamp,modality,image_path,top_class,confidence FROM predictions ORDER BY id DESC'
        ).fetchall()
    return [
        {'id': r[0], 'timestamp': r[1], 'modality': r[2],
         'image_path': r[3], 'top_class': r[4], 'confidence': r[5]}
        for r in rows
    ]


def delete_record(record_id: int):
    with _conn() as c:
        c.execute('DELETE FROM predictions WHERE id=?', (record_id,))


def clear_all():
    with _conn() as c:
        c.execute('DELETE FROM predictions')
