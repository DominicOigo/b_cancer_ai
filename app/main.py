"""
main.py — Entry point. Single responsibility: bootstrap the app, wire pages together.
"""
import sys
import os

# ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QStackedWidget, QVBoxLayout
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon

from ui.splash   import SplashScreen
from ui.navbar   import NavBar
from ui.home     import HomePage
from ui.analysis import AnalysisPage
from ui.results  import ResultsPage
from ui.history  import HistoryPage
from ui.help     import HelpPage
from ui.about    import AboutPage
from ui.settings import SettingsPage
from core        import history_db


def load_stylesheet(app: QApplication):
    qss_path = os.path.join(os.path.dirname(__file__), 'assets', 'styles.qss')
    if os.path.isfile(qss_path):
        with open(qss_path) as f:
            app.setStyleSheet(f.read())


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Scancer AI')
        self.setFixedSize(1100, 720)
        self.setObjectName('root')

        root_widget = QWidget()
        root_widget.setObjectName('root')
        self.setCentralWidget(root_widget)

        layout = QVBoxLayout(root_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # navbar
        self._navbar = NavBar()
        self._navbar.page_changed.connect(self._switch_page)
        layout.addWidget(self._navbar)

        # stacked pages
        self._stack = QStackedWidget()
        layout.addWidget(self._stack)

        self._home     = HomePage()
        self._analysis = AnalysisPage()
        self._results  = ResultsPage()
        self._history  = HistoryPage()
        self._help     = HelpPage()
        self._about    = AboutPage()
        self._settings = SettingsPage()

        for page in [self._home, self._analysis, self._results,
                     self._history, self._help, self._about, self._settings]:
            self._stack.addWidget(page)

        # wire signals
        self._home.go_analyze.connect(lambda: self._switch_page('Analyze'))
        self._analysis.prediction_done.connect(self._show_results)
        self._results.go_back.connect(lambda: self._switch_page('Analyze'))

        self._switch_page('Home')

    def _switch_page(self, name: str):
        pages = {
            'Home':     self._home,
            'Analyze':  self._analysis,
            'History':  self._history,
            'Help':     self._help,
            'About':    self._about,
            'Settings': self._settings,
        }
        if name in pages:
            self._stack.setCurrentWidget(pages[name])
            self._navbar.navigate(name)
            if name == 'History':
                self._history.load()

    def _show_results(self, modality: str, image_path: str, result: dict):
        self._results.show_result(modality, image_path, result)
        self._stack.setCurrentWidget(self._results)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName('Scancer AI')
    load_stylesheet(app)

    history_db.init_db()

    # splash
    splash = SplashScreen()
    splash.show()

    window = MainWindow()

    def on_splash_done():
        splash.close()
        window.show()

    splash.finished.connect(on_splash_done)

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
