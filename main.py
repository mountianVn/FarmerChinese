import os
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QFont, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QSplashScreen

from database.db_manager import DatabaseManager
from ui.main_window import MainWindow
from utils.logger import setup_logger


def resource_path(relative_path: str) -> Path:
    base_path = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base_path / relative_path


def runtime_database_path() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    app_dir = Path(local_app_data) / "FarmerChinese" if local_app_data else Path.home() / ".farmer_chinese"
    target = app_dir / "database" / "chinese_learning.db"
    if target.exists():
        return target

    target.parent.mkdir(parents=True, exist_ok=True)
    bundled_db = resource_path("database/chinese_learning.db")
    if bundled_db.exists():
        shutil.copy2(bundled_db, target)
    return target


def _build_legacy_light_splash(icon_path: Path | None = None) -> QSplashScreen:
    pixmap = QPixmap(720, 420)
    gradient = QLinearGradient(0, 0, 720, 420)
    gradient.setColorAt(0.0, QColor("#dcfce7"))
    gradient.setColorAt(0.48, QColor("#dbeafe"))
    gradient.setColorAt(1.0, QColor("#fef3c7"))
    pixmap.fill(QColor("#f7fbff"))

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.fillRect(pixmap.rect(), gradient)

    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(255, 255, 255, 178))
    painter.drawRoundedRect(34, 34, 652, 352, 24, 24)
    painter.setBrush(QColor(255, 255, 255, 115))
    painter.drawRoundedRect(408, 74, 222, 178, 28, 28)
    painter.setBrush(QColor("#bbf7d0"))
    painter.drawEllipse(620, 34, 88, 88)
    painter.setBrush(QColor("#bfdbfe"))
    painter.drawEllipse(28, 300, 92, 92)

    painter.setBrush(QColor("#ffffff"))
    painter.drawRoundedRect(72, 78, 96, 96, 22, 22)
    if icon_path and icon_path.exists():
        icon_pixmap = QPixmap(str(icon_path))
        painter.drawPixmap(84, 90, 72, 72, icon_pixmap)
    else:
        painter.setBrush(QColor("#2563eb"))
        painter.setPen(QColor("#2563eb"))
        painter.drawRoundedRect(84, 90, 72, 72, 18, 18)
        painter.setPen(QColor("white"))
        painter.setFont(QFont("Microsoft YaHei", 32, QFont.Bold))
        painter.drawText(104, 139, "中")

    painter.setPen(QColor("#14532d"))
    painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
    painter.drawText(190, 92, "HSK LEARNING DESKTOP")

    painter.setPen(QColor("#0f172a"))
    painter.setFont(QFont("Segoe UI", 31, QFont.Bold))
    painter.drawText(188, 132, "Farmer Chinese")
    painter.setFont(QFont("Microsoft YaHei", 28, QFont.Bold))
    painter.drawText(430, 150, "每天进步")

    painter.setPen(QColor("#334155"))
    painter.setFont(QFont("Segoe UI", 12))
    painter.drawText(190, 166, "Loading your vocabulary, flashcards, quiz engine, and study progress.")

    chips = [("HSK 1-6", 190), ("Flashcard", 278), ("Quiz", 394), ("AI Chat", 458)]
    painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
    for text, x in chips:
        painter.setPen(QColor("#0f172a"))
        painter.setBrush(QColor(255, 255, 255, 190))
        painter.drawRoundedRect(x, 198, max(64, len(text) * 9 + 22), 34, 17, 17)
        painter.drawText(x + 14, 220, text)

    painter.setPen(QColor("#0f172a"))
    painter.setFont(QFont("Segoe UI", 11, QFont.Bold))
    painter.drawText(72, 286, "Preparing learning workspace")

    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#dbe4ef"))
    painter.drawRoundedRect(72, 306, 574, 12, 6, 6)
    painter.setBrush(QColor("#22c55e"))
    painter.drawRoundedRect(72, 306, 405, 12, 6, 6)

    painter.setPen(QColor("#475569"))
    painter.setFont(QFont("Segoe UI", 10))
    painter.drawText(72, 344, "SQLite database  •  Text to Speech  •  Daily progress")
    painter.end()
    return QSplashScreen(pixmap)


def _build_legacy_static_splash(icon_path: Path | None = None) -> QSplashScreen:
    pixmap = QPixmap(720, 420)
    gradient = QLinearGradient(0, 0, 720, 420)
    gradient.setColorAt(0.0, QColor("#050816"))
    gradient.setColorAt(0.45, QColor("#0b1026"))
    gradient.setColorAt(1.0, QColor("#111827"))
    pixmap.fill(QColor("#050816"))

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.fillRect(pixmap.rect(), gradient)

    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(34, 211, 238, 34))
    painter.drawEllipse(516, -88, 260, 260)
    painter.setBrush(QColor(236, 72, 153, 38))
    painter.drawEllipse(-96, 242, 260, 260)
    painter.setBrush(QColor(250, 204, 21, 30))
    painter.drawEllipse(262, 78, 210, 210)

    painter.setPen(QPen(QColor("#22d3ee"), 2))
    painter.drawLine(0, 92, 720, 42)
    painter.drawLine(0, 380, 720, 326)
    painter.setPen(QPen(QColor("#ec4899"), 2))
    painter.drawLine(0, 54, 720, 112)
    painter.drawLine(0, 338, 720, 392)

    panel = QPainterPath()
    panel.moveTo(54, 56)
    panel.lineTo(666, 36)
    panel.lineTo(694, 210)
    panel.lineTo(642, 364)
    panel.lineTo(78, 386)
    panel.lineTo(28, 214)
    panel.closeSubpath()
    painter.setPen(QPen(QColor("#38bdf8"), 2))
    painter.setBrush(QColor(15, 23, 42, 212))
    painter.drawPath(panel)

    inner = QPainterPath()
    inner.moveTo(82, 82)
    inner.lineTo(638, 66)
    inner.lineTo(660, 206)
    inner.lineTo(618, 334)
    inner.lineTo(102, 352)
    inner.lineTo(62, 214)
    inner.closeSubpath()
    painter.setPen(QPen(QColor(236, 72, 153, 120), 1))
    painter.setBrush(QColor(2, 6, 23, 188))
    painter.drawPath(inner)

    painter.setPen(QPen(QColor(34, 211, 238, 130), 1))
    for x in range(92, 640, 62):
        painter.drawLine(x, 92, x + 42, 332)
    painter.setPen(QPen(QColor(255, 255, 255, 18), 1))
    for y in range(112, 326, 34):
        painter.drawLine(86, y, 636, y - 14)

    painter.setPen(QPen(QColor("#facc15"), 3))
    painter.drawLine(78, 82, 220, 77)
    painter.drawLine(500, 70, 638, 66)
    painter.setPen(QPen(QColor("#22d3ee"), 3))
    painter.drawLine(64, 346, 222, 340)
    painter.drawLine(500, 336, 620, 332)

    painter.setBrush(QColor(15, 23, 42, 230))
    painter.setPen(QPen(QColor("#22d3ee"), 2))
    painter.drawRoundedRect(316, 260, 88, 88, 12, 12)
    if icon_path and icon_path.exists():
        icon_pixmap = QPixmap(str(icon_path))
        painter.drawPixmap(328, 272, 64, 64, icon_pixmap)
    else:
        painter.setPen(QColor("#f8fafc"))
        painter.setFont(QFont("Microsoft YaHei", 40, QFont.Bold))
        painter.drawText(316, 260, 88, 88, Qt.AlignCenter, "中")

    title_font = QFont("Segoe UI", 50, QFont.Black)
    title = "FarmerChinese"
    title_rect = pixmap.rect().adjusted(0, 112, 0, -218)
    for width, color in [(14, QColor(34, 211, 238, 70)), (8, QColor(236, 72, 153, 100)), (4, QColor(250, 204, 21, 180))]:
        painter.setPen(QPen(color, width))
        painter.setFont(title_font)
        painter.drawText(title_rect, Qt.AlignCenter, title)
    painter.setPen(QColor("#f8fafc"))
    painter.setFont(title_font)
    painter.drawText(title_rect, Qt.AlignCenter, title)

    painter.setPen(QColor("#facc15"))
    painter.setFont(QFont("Segoe UI", 17, QFont.Bold))
    painter.drawText(pixmap.rect().adjusted(0, 194, 0, -184), Qt.AlignCenter, '"Tiếng trung không khó học 100 năm là đủ"')

    painter.setPen(QPen(QColor("#22d3ee"), 1))
    painter.setBrush(QColor(34, 211, 238, 34))
    painter.drawRoundedRect(174, 238, 372, 34, 17, 17)
    painter.setPen(QColor("#e0f2fe"))
    painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
    painter.drawText(174, 238, 372, 34, Qt.AlignCenter, "HSK TRAINING  |  FLASHCARD  |  QUIZ  |  AI CHAT")

    painter.setPen(QColor("#94a3b8"))
    painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
    painter.drawText(112, 326, "LOADING STUDY ARENA")

    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#1e293b"))
    painter.drawRoundedRect(112, 344, 496, 12, 6, 6)
    bar_gradient = QLinearGradient(112, 344, 608, 344)
    bar_gradient.setColorAt(0.0, QColor("#22d3ee"))
    bar_gradient.setColorAt(0.55, QColor("#facc15"))
    bar_gradient.setColorAt(1.0, QColor("#ec4899"))
    painter.setBrush(bar_gradient)
    painter.drawRoundedRect(112, 344, 388, 12, 6, 6)

    painter.setPen(QColor("#64748b"))
    painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
    painter.drawText(112, 374, "SQLITE CORE  /  TTS ENGINE  /  DAILY XP SYSTEM")
    painter.end()
    return QSplashScreen(pixmap)


def draw_esport_splash(icon_path: Path | None, progress: float) -> QPixmap:
    pixmap = QPixmap(720, 420)
    gradient = QLinearGradient(0, 0, 720, 420)
    gradient.setColorAt(0.0, QColor("#050816"))
    gradient.setColorAt(0.45, QColor("#0b1026"))
    gradient.setColorAt(1.0, QColor("#111827"))
    pixmap.fill(QColor("#050816"))

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.Antialiasing)
    painter.fillRect(pixmap.rect(), gradient)

    shift = int((progress * 140) % 70)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(34, 211, 238, 34))
    painter.drawEllipse(516 + shift // 3, -88, 260, 260)
    painter.setBrush(QColor(236, 72, 153, 38))
    painter.drawEllipse(-96 - shift // 4, 242, 260, 260)
    painter.setBrush(QColor(250, 204, 21, 30))
    painter.drawEllipse(262, 78, 210, 210)

    painter.setPen(QPen(QColor("#22d3ee"), 2))
    painter.drawLine(-shift, 92, 720 - shift, 42)
    painter.drawLine(shift, 380, 720 + shift, 326)
    painter.setPen(QPen(QColor("#ec4899"), 2))
    painter.drawLine(0, 54 + shift // 4, 720, 112 + shift // 4)
    painter.drawLine(0, 338 - shift // 4, 720, 392 - shift // 4)

    panel = QPainterPath()
    panel.moveTo(54, 56)
    panel.lineTo(666, 36)
    panel.lineTo(694, 210)
    panel.lineTo(642, 364)
    panel.lineTo(78, 386)
    panel.lineTo(28, 214)
    panel.closeSubpath()
    painter.setPen(QPen(QColor("#38bdf8"), 2))
    painter.setBrush(QColor(15, 23, 42, 212))
    painter.drawPath(panel)

    inner = QPainterPath()
    inner.moveTo(82, 82)
    inner.lineTo(638, 66)
    inner.lineTo(660, 206)
    inner.lineTo(618, 334)
    inner.lineTo(102, 352)
    inner.lineTo(62, 214)
    inner.closeSubpath()
    painter.setPen(QPen(QColor(236, 72, 153, 120), 1))
    painter.setBrush(QColor(2, 6, 23, 188))
    painter.drawPath(inner)

    painter.setPen(QPen(QColor(34, 211, 238, 130), 1))
    for x in range(92 - shift, 720, 62):
        painter.drawLine(x, 92, x + 42, 332)
    painter.setPen(QPen(QColor(255, 255, 255, 18), 1))
    for y in range(112, 326, 34):
        painter.drawLine(86, y, 636, y - 14)

    painter.setPen(QPen(QColor("#facc15"), 3))
    painter.drawLine(78, 82, 220 + shift // 2, 77)
    painter.drawLine(500 - shift // 2, 70, 638, 66)
    painter.setPen(QPen(QColor("#22d3ee"), 3))
    painter.drawLine(64, 346, 222 + shift // 2, 340)
    painter.drawLine(500 - shift // 2, 336, 620, 332)

    title_font = QFont("Segoe UI", 50, QFont.Black)
    title = "FarmerChinese"
    title_rect = pixmap.rect().adjusted(0, 112, 0, -218)
    for width, color in [(14, QColor(34, 211, 238, 70)), (8, QColor(236, 72, 153, 100)), (4, QColor(250, 204, 21, 180))]:
        painter.setPen(QPen(color, width))
        painter.setFont(title_font)
        painter.drawText(title_rect, Qt.AlignCenter, title)
    painter.setPen(QColor("#f8fafc"))
    painter.setFont(title_font)
    painter.drawText(title_rect, Qt.AlignCenter, title)

    painter.setPen(QColor("#facc15"))
    painter.setFont(QFont("Segoe UI", 17, QFont.Bold))
    painter.drawText(pixmap.rect().adjusted(0, 194, 0, -184), Qt.AlignCenter, '"Tiếng trung không khó học 100 năm là đủ"')

    painter.setPen(QPen(QColor("#22d3ee"), 1))
    painter.setBrush(QColor(34, 211, 238, 34))
    painter.drawRoundedRect(174, 238, 372, 34, 17, 17)
    painter.setPen(QColor("#e0f2fe"))
    painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
    painter.drawText(174, 238, 372, 34, Qt.AlignCenter, "HSK TRAINING  |  FLASHCARD  |  QUIZ  |  AI CHAT")

    painter.setBrush(QColor(15, 23, 42, 230))
    painter.setPen(QPen(QColor("#22d3ee"), 2))
    painter.drawRoundedRect(316, 260, 88, 88, 12, 12)
    if icon_path and icon_path.exists():
        icon_pixmap = QPixmap(str(icon_path))
        painter.drawPixmap(328, 272, 64, 64, icon_pixmap)
    else:
        painter.setPen(QColor("#f8fafc"))
        painter.setFont(QFont("Microsoft YaHei", 40, QFont.Bold))
        painter.drawText(316, 260, 88, 88, Qt.AlignCenter, "中")

    percent = max(0, min(100, int(progress * 100)))
    painter.setPen(QColor("#94a3b8"))
    painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
    painter.drawText(112, 326, f"LOADING STUDY ARENA  {percent}%")

    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor("#1e293b"))
    painter.drawRoundedRect(112, 344, 496, 12, 6, 6)
    fill_width = max(12, int(496 * progress))
    bar_gradient = QLinearGradient(112, 344, 608, 344)
    bar_gradient.setColorAt(0.0, QColor("#22d3ee"))
    bar_gradient.setColorAt(0.55, QColor("#facc15"))
    bar_gradient.setColorAt(1.0, QColor("#ec4899"))
    painter.setBrush(bar_gradient)
    painter.drawRoundedRect(112, 344, fill_width, 12, 6, 6)

    shine_x = 112 + int((496 + 80) * progress) - 80
    shine = QLinearGradient(shine_x, 344, shine_x + 80, 344)
    shine.setColorAt(0.0, QColor(255, 255, 255, 0))
    shine.setColorAt(0.5, QColor(255, 255, 255, 120))
    shine.setColorAt(1.0, QColor(255, 255, 255, 0))
    painter.setBrush(shine)
    painter.drawRoundedRect(max(112, shine_x), 344, min(80, 608 - max(112, shine_x)), 12, 6, 6)

    painter.setPen(QColor("#64748b"))
    painter.setFont(QFont("Segoe UI", 9, QFont.Bold))
    painter.drawText(112, 374, "SQLITE CORE  /  TTS ENGINE  /  DAILY XP SYSTEM")
    painter.end()
    return pixmap


class EsportSplash(QSplashScreen):
    def __init__(self, icon_path: Path | None = None):
        self.icon_path = icon_path
        self.progress = 0.0
        super().__init__(draw_esport_splash(self.icon_path, self.progress))
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)
        self.timer.start(28)

    def advance(self) -> None:
        self.progress = min(0.98, self.progress + 0.012)
        self.setPixmap(draw_esport_splash(self.icon_path, self.progress))

    def finish(self, widget) -> None:
        self.timer.stop()
        self.progress = 1.0
        self.setPixmap(draw_esport_splash(self.icon_path, self.progress))
        QApplication.processEvents()
        super().finish(widget)


def build_splash(icon_path: Path | None = None) -> QSplashScreen:
    return EsportSplash(icon_path)


def main() -> int:
    logger = setup_logger()
    logger.info("Starting Chinese learning desktop app")

    app = QApplication(sys.argv)
    app.setApplicationName("Farmer Chinese")
    app.setOrganizationName("Local Learning")

    icon_path = resource_path("logo.ico")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    splash = build_splash(icon_path)
    splash.show()
    app.processEvents()

    db = DatabaseManager(runtime_database_path())
    db.initialize()

    window = MainWindow(db)
    if icon_path.exists():
        window.setWindowIcon(QIcon(str(icon_path)))

    def open_window() -> None:
        window.show()
        splash.finish(window)

    QTimer.singleShot(900, open_window)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
