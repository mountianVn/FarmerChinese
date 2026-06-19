import random
from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QShortcut, QKeySequence
from PySide6.QtWidgets import (
    QAbstractItemView,
    QApplication,
    QButtonGroup,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSlider,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from modules.ai_chat import LocalChineseTutor
from modules.importer import DataImporter
from modules.scoring import similarity_score
from modules.tts import TextToSpeechService
from utils.logger import setup_logger


LIGHT_QSS = """
QMainWindow, QWidget { background: #f3f6fb; color: #0f172a; font-family: "%FONT_FAMILY%"; font-size: %FONT_SIZE%px; }
QLabel { background: transparent; color: #0f172a; }
QScrollArea { border: 0; }
QFrame#Sidebar { background: #ffffff; border-right: 1px solid #e5e7eb; }
QPushButton { border: 0; border-radius: 8px; padding: 10px 14px; background: #e8f0ff; color: #0f172a; font-weight: 700; }
QPushButton:hover { background: #dbeafe; color: #0f172a; }
QPushButton:pressed { background: #bfdbfe; color: #0f172a; }
QPushButton#Primary { background: #bfdbfe; color: #0f172a; }
QPushButton#Success { background: #bbf7d0; color: #0f172a; }
QPushButton#Danger { background: #fecaca; color: #0f172a; }
QPushButton#HeroPrimary { background: #ffffff; color: #0f172a; padding: 11px 18px; }
QPushButton#HeroSecondary { background: rgba(255, 255, 255, 0.42); color: #0f172a; border: 1px solid rgba(15, 23, 42, 0.12); padding: 11px 18px; }
QPushButton#Ghost { background: transparent; color: #0f172a; text-align: left; padding: 10px 12px; }
QPushButton#Ghost:checked { background: #e8f0ff; color: #0f172a; }
QFrame#Card, QFrame#MetricCard { background: #ffffff; border: 1px solid #e5edf7; border-radius: 8px; }
QFrame#MetricCard { background: #ffffff; }
QFrame#Hero { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #dcfce7, stop:0.52 #dbeafe, stop:1 #fef3c7); border: 1px solid #dbe6f3; border-radius: 8px; }
QLabel#Title { font-size: 24px; font-weight: 800; color: #111827; }
QLabel#HeroKicker { color: #0f172a; font-size: 12px; font-weight: 800; letter-spacing: 0; }
QLabel#HeroTitle { color: #0f172a; font-size: 34px; font-weight: 900; }
QLabel#HeroSubtitle { color: #0f172a; font-size: 14px; }
QLabel#HeroChinese { color: #0f172a; font-size: 42px; font-weight: 900; }
QLabel#HeroMeta { color: #0f172a; font-size: 13px; font-weight: 700; }
QLabel#Metric { font-size: 28px; font-weight: 900; color: #0f172a; }
QLabel#Muted { color: #0f172a; }
QLineEdit, QTextEdit, QComboBox { background: #ffffff; border: 1px solid #d9e2ef; border-radius: 8px; padding: 8px; }
QTableWidget { background: #ffffff; border: 1px solid #e5e7eb; gridline-color: #eef2f7; border-radius: 8px; }
QHeaderView::section { background: #eef4ff; padding: 7px; border: 0; font-weight: 700; }
QProgressBar { border: 0; background: #e2e8f0; border-radius: 6px; height: 12px; text-align: center; }
QProgressBar::chunk { background: #22c55e; border-radius: 6px; }
"""

DARK_QSS = """
QMainWindow, QWidget { background: #0f172a; color: #e5e7eb; font-family: "%FONT_FAMILY%"; font-size: %FONT_SIZE%px; }
QLabel { background: transparent; color: #e5e7eb; }
QScrollArea { border: 0; }
QFrame#Sidebar { background: #111827; border-right: 1px solid #263244; }
QFrame#Card, QFrame#MetricCard { background: #162033; border: 1px solid #263244; border-radius: 8px; }
QPushButton { border: 0; border-radius: 8px; padding: 10px 14px; background: #263244; color: #e5e7eb; font-weight: 700; }
QPushButton:hover { background: #334155; color: #ffffff; }
QPushButton:pressed { background: #475569; color: #ffffff; }
QPushButton#Primary { background: #3b82f6; color: #ffffff; }
QPushButton#Success { background: #16a34a; color: #ffffff; }
QPushButton#Danger { background: #dc2626; color: #ffffff; }
QPushButton#HeroPrimary { background: #f8fafc; color: #0f172a; padding: 11px 18px; }
QPushButton#HeroSecondary { background: rgba(15, 23, 42, 0.35); color: #f8fafc; border: 1px solid rgba(248, 250, 252, 0.22); padding: 11px 18px; }
QPushButton#Ghost { background: transparent; color: #d1d5db; text-align: left; padding: 10px 12px; }
QPushButton#Ghost:checked { background: #1e3a5f; color: #ffffff; }
QFrame#Hero { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #13251d, stop:0.48 #12395b, stop:1 #312e81); border: 1px solid #263244; border-radius: 8px; }
QLabel#Title { font-size: 24px; font-weight: 800; color: #f8fafc; }
QLabel#HeroKicker { color: #bbf7d0; font-size: 12px; font-weight: 800; letter-spacing: 0; }
QLabel#HeroTitle { color: #ffffff; font-size: 34px; font-weight: 900; }
QLabel#HeroSubtitle { color: #dbeafe; font-size: 14px; }
QLabel#HeroChinese { color: #ffffff; font-size: 42px; font-weight: 900; }
QLabel#HeroMeta { color: #dbeafe; font-size: 13px; font-weight: 700; }
QLabel#Metric { font-size: 26px; font-weight: 800; color: #ffffff; }
QLabel#Muted { color: #cbd5e1; }
QLineEdit, QTextEdit, QComboBox { background: #0f172a; border: 1px solid #334155; border-radius: 8px; padding: 8px; color: #e5e7eb; }
QTableWidget { background: #111827; border: 1px solid #334155; gridline-color: #263244; border-radius: 8px; color: #e5e7eb; }
QHeaderView::section { background: #1e293b; padding: 7px; border: 0; font-weight: 700; color: #f8fafc; }
QProgressBar { border: 0; background: #334155; border-radius: 6px; height: 12px; text-align: center; }
QProgressBar::chunk { background: #22c55e; border-radius: 6px; }
QCheckBox { color: #e5e7eb; }
"""


class BarChart(QWidget):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.dark_mode = False
        self.setMinimumHeight(280)

    def set_data(self, rows):
        self.rows = rows
        self.update()

    def set_dark_mode(self, enabled: bool):
        self.dark_mode = enabled
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        rect = self.rect().adjusted(18, 34, -18, -58)
        text_color = QColor("#e5e7eb") if self.dark_mode else QColor("#0f172a")
        total_color = QColor("#334155") if self.dark_mode else QColor("#dbeafe")
        learned_color = QColor("#60a5fa") if self.dark_mode else QColor("#2563eb")
        painter.setPen(text_color)
        painter.setFont(QFont("Segoe UI", 11, QFont.Bold))
        painter.drawText(18, 20, "HSK progress")
        if not self.rows:
            painter.drawText(rect.center(), "No data")
            return
        gap = 14
        width = max(24, int((rect.width() - gap * (len(self.rows) - 1)) / len(self.rows)))
        max_total = max([row["total"] for row in self.rows] + [1])
        for index, row in enumerate(self.rows):
            x = rect.left() + index * (width + gap)
            total_h = int(rect.height() * (row["total"] / max_total))
            learned_h = int(total_h * ((row["learned"] or 0) / row["total"])) if row["total"] else 0
            base_y = rect.bottom()
            painter.setBrush(total_color)
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(x, base_y - total_h, width, total_h, 5, 5)
            painter.setBrush(learned_color)
            painter.drawRoundedRect(x, base_y - learned_h, width, learned_h, 5, 5)
            painter.setPen(text_color)
            painter.setFont(QFont("Segoe UI", 10, QFont.Bold))
            painter.drawText(x, rect.bottom() + 28, width, 22, Qt.AlignCenter, row["hsk_level"].replace("HSK", "H"))


class HeroGlyph(QWidget):
    def __init__(self):
        super().__init__()
        self.dark_mode = False
        self.setFixedSize(170, 86)

    def set_dark_mode(self, enabled: bool):
        self.dark_mode = enabled
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(255, 255, 255, 38) if self.dark_mode else QColor(255, 255, 255, 82))
        painter.drawRoundedRect(18, 10, self.width() - 36, self.height() - 20, 8, 8)
        painter.setBrush(QColor(255, 255, 255, 58) if self.dark_mode else QColor(255, 255, 255, 118))
        painter.drawRoundedRect(42, 28, self.width() - 84, self.height() - 56, 8, 8)
        painter.setPen(QColor("#ffffff") if self.dark_mode else QColor("#0f172a"))
        painter.setFont(QFont("Microsoft YaHei", max(26, min(54, int(self.property("hanziSize") or 38))), QFont.Bold))
        painter.drawText(self.rect(), Qt.AlignCenter, "中文")


class MainWindow(QMainWindow):
    def __init__(self, db):
        super().__init__()
        self.db = db
        self.logger = setup_logger()
        self.tts = TextToSpeechService(int(self.db.get_setting("tts_rate", "155")))
        self.importer = DataImporter()
        self.tutor = LocalChineseTutor()
        self.current_word = None
        self.flash_words = []
        self.flash_index = 0
        self.flash_front = True
        self.quiz_answer = None
        self.quiz_input = None
        self.quiz_option_buttons = []
        self.quiz_xp_awarded = False
        self.quiz_refreshing = False
        self.listen_word = None
        self.listen_xp_awarded = False
        self.tab_keys = ["dashboard", "vocabulary", "flashcard", "listening", "quiz", "hsk", "chat", "settings"]
        self.tab_labels = ["Dashboard", "Từ vựng", "Flashcard", "Luyện nghe", "Quiz", "HSK", "AI Chat", "Cài đặt"]
        self.page_roots = {}
        self.guide_widgets = {}
        self.syncing_font_controls = False
        self.auto_timer = QTimer(self)
        self.auto_timer.timeout.connect(self.next_flashcard)

        self.setWindowTitle("Farmer Chinese by Mountain")
        self.resize(1180, 760)
        self.setMinimumSize(900, 620)
        self._build_shell()
        self._build_pages()
        self._apply_theme()
        self.refresh_all()
        self.flash_shortcuts = [
            QShortcut(QKeySequence("Space"), self, self.flip_flashcard),
            QShortcut(QKeySequence("Right"), self, self.next_flashcard),
            QShortcut(QKeySequence("S"), self, self.speak_current_flashcard),
        ]
        self.pages.currentChanged.connect(self.update_shortcuts)
        self.update_shortcuts()

    def _build_shell(self):
        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(238)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(18, 18, 18, 18)
        brand = QLabel("中  Farmer Chinese")
        brand.setFont(QFont("Segoe UI", 16, QFont.Bold))
        side_layout.addWidget(brand)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        items = [
            ("Dashboard", "⌂  Dashboard"),
            ("Vocabulary", "▣  Từ vựng"),
            ("Flashcard", "◫  Flashcard"),
            ("Listening", "♪  Luyện nghe"),
            ("Quiz", "?  Quiz"),
            ("HSK", "▤  HSK"),
            ("AI Chat", "✦  AI Chat"),
            ("Settings", "⚙  Cài đặt"),
        ]
        for index, (_, label) in enumerate(items):
            btn = QPushButton(label)
            btn.setObjectName("Ghost")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked=False, i=index: self.go_to_page(i))
            self.nav_group.addButton(btn, index)
            side_layout.addWidget(btn)
            if index == 0:
                btn.setChecked(True)
        side_layout.addStretch()
        self.level_label = QLabel("XP 0 · Level 1")
        self.level_label.setObjectName("Muted")
        side_layout.addWidget(self.level_label)

        self.pages = QStackedWidget()
        layout.addWidget(sidebar)
        layout.addWidget(self.pages, 1)
        self.setCentralWidget(root)

    def go_to_page(self, index: int):
        self.pages.setCurrentIndex(index)
        button = self.nav_group.button(index)
        if button:
            button.setChecked(True)
        if hasattr(self, "font_tab_combo") and 0 <= index < len(self.tab_keys):
            self.syncing_font_controls = True
            self.font_tab_combo.setCurrentIndex(index)
            self.syncing_font_controls = False
            self.load_tab_font_controls()

    def page(self, title: str | None, tab_key: str):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 24, 28, 28)
        layout.setSpacing(16)
        if title:
            label = QLabel(title)
            label.setObjectName("Title")
            layout.addWidget(label)
        scroll.setWidget(content)
        self.pages.addWidget(scroll)
        self.page_roots[tab_key] = content
        return layout

    def card(self):
        frame = QFrame()
        frame.setObjectName("Card")
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(10)
        return frame, layout

    def guide(self, tab_key: str, text: str):
        frame, box = self.card()
        title = QLabel("Hướng dẫn sử dụng")
        title.setFont(QFont("Segoe UI", 13, QFont.Bold))
        body = QLabel(text)
        body.setWordWrap(True)
        body.setObjectName("Muted")
        box.addWidget(title)
        box.addWidget(body)
        frame.setVisible(self.are_guides_visible())
        self.guide_widgets[tab_key] = frame
        return frame

    def _build_pages(self):
        self._dashboard_page()
        self._vocab_page()
        self._flashcard_page()
        self._listening_page()
        self._quiz_page()
        self._hsk_page()
        self._chat_page()
        self._settings_page()

    def _dashboard_page(self):
        layout = self.page(None, "dashboard")
        layout.addWidget(self.guide("dashboard", "Dashboard hiển thị tổng quan tiến độ học, XP, streak và biểu đồ HSK. Bấm Bắt đầu học, Flashcard hoặc Quiz nhanh để chuyển sang chức năng tương ứng."))

        hero = QFrame()
        hero.setObjectName("Hero")
        hero.setMinimumHeight(220)
        hero_layout = QHBoxLayout(hero)
        hero_layout.setContentsMargins(28, 24, 28, 24)
        hero_layout.setSpacing(24)

        hero_left = QVBoxLayout()
        hero_left.setSpacing(10)
        kicker = QLabel("HSK LEARNING DASHBOARD")
        kicker.setObjectName("HeroKicker")
        title = QLabel("Học tiếng Trung mỗi ngày")
        title.setObjectName("HeroTitle")
        title.setWordWrap(True)
        subtitle = QLabel("Theo dõi tiến độ, luyện từ vựng, flashcard và quiz trong một không gian học tập tập trung.")
        subtitle.setObjectName("HeroSubtitle")
        subtitle.setWordWrap(True)
        hero_actions = QHBoxLayout()
        start_btn = QPushButton("Bắt đầu học")
        start_btn.setObjectName("HeroPrimary")
        start_btn.clicked.connect(lambda: self.go_to_page(1))
        flash_btn = QPushButton("Flashcard")
        flash_btn.setObjectName("HeroSecondary")
        flash_btn.clicked.connect(lambda: self.go_to_page(2))
        quiz_btn = QPushButton("Quiz nhanh")
        quiz_btn.setObjectName("HeroSecondary")
        quiz_btn.clicked.connect(lambda: self.go_to_page(4))
        hero_actions.addWidget(start_btn)
        hero_actions.addWidget(flash_btn)
        hero_actions.addWidget(quiz_btn)
        hero_actions.addStretch()
        hero_left.addWidget(kicker)
        hero_left.addWidget(title)
        hero_left.addWidget(subtitle)
        hero_left.addSpacing(8)
        hero_left.addLayout(hero_actions)
        hero_left.addStretch()

        hero_right = QVBoxLayout()
        hero_right.setSpacing(10)
        self.hero_chinese = QLabel("今天也要进步")
        self.hero_chinese.setObjectName("HeroChinese")
        self.hero_chinese.setAlignment(Qt.AlignRight)
        self.hero_meta = QLabel("XP 0 · Level 1 · Streak 0 ngày")
        self.hero_meta.setObjectName("HeroMeta")
        self.hero_meta.setAlignment(Qt.AlignRight)
        self.hero_progress_text = QLabel("Tiến độ tổng: 0%")
        self.hero_progress_text.setObjectName("HeroMeta")
        self.hero_progress_text.setAlignment(Qt.AlignRight)
        self.hero_progress = QProgressBar()
        self.hero_progress.setRange(0, 100)
        self.hero_progress.setTextVisible(False)
        hero_right.addStretch()
        hero_right.addWidget(self.hero_chinese)
        self.hero_glyph = HeroGlyph()
        hero_right.addWidget(self.hero_glyph, 0, Qt.AlignRight)
        hero_right.addWidget(self.hero_meta)
        hero_right.addWidget(self.hero_progress_text)
        hero_right.addWidget(self.hero_progress)
        hero_right.addStretch()

        hero_layout.addLayout(hero_left, 3)
        hero_layout.addLayout(hero_right, 2)
        layout.addWidget(hero)

        metrics = QGridLayout()
        metrics.setSpacing(16)
        self.metric_labels = {}
        for idx, (key, title) in enumerate([("total_learned", "Từ đã học"), ("today_count", "Hôm nay"), ("streak", "Streak ngày"), ("xp", "XP")]):
            frame = QFrame()
            frame.setObjectName("MetricCard")
            box = QVBoxLayout(frame)
            box.setContentsMargins(18, 16, 18, 16)
            box.setSpacing(8)
            value = QLabel("0")
            value.setObjectName("Metric")
            muted = QLabel(title)
            muted.setObjectName("Muted")
            box.addWidget(value)
            box.addWidget(muted)
            self.metric_labels[key] = value
            metrics.addWidget(frame, idx // 4, idx % 4)
        layout.addLayout(metrics)

        frame, box = self.card()
        box.setContentsMargins(16, 14, 16, 22)
        chart_title = QLabel("Tiến độ HSK")
        chart_title.setObjectName("Title")
        box.addWidget(chart_title)
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setTextVisible(False)
        box.addWidget(self.progress)
        self.chart = BarChart()
        box.addWidget(self.chart)
        layout.addWidget(frame)
        layout.addStretch()

    def _vocab_page(self):
        layout = self.page("Học từ vựng", "vocabulary")
        layout.addWidget(self.guide("vocabulary", "Chọn cấp HSK để lọc từ. Bấm Import để thêm file CSV, Excel hoặc JSON. Chọn một dòng trong bảng để xem chi tiết, nghe audio, đánh dấu đã nhớ/chưa nhớ hoặc thêm vào yêu thích."))
        controls = QHBoxLayout()
        self.vocab_level = QComboBox()
        self.vocab_level.addItems(["All", "HSK1", "HSK2", "HSK3", "HSK4", "HSK5", "HSK6"])
        self.vocab_level.currentTextChanged.connect(self.load_vocabulary)
        controls.addWidget(self.vocab_level)
        controls.addStretch()
        import_btn = QPushButton("Import")
        import_btn.clicked.connect(self.import_data)
        controls.addWidget(import_btn)
        layout.addLayout(controls)

        self.vocab_table = QTableWidget(0, 7)
        self.vocab_table.setHorizontalHeaderLabels(["HSK", "Hanzi", "Pinyin", "Nghĩa", "Ví dụ", "Pinyin ví dụ", "Nghĩa ví dụ"])
        self.vocab_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.vocab_table.itemSelectionChanged.connect(self.select_vocab_word)
        layout.addWidget(self.vocab_table)

        detail, box = self.card()
        self.word_hanzi = QLabel("选择一个词")
        self.word_hanzi.setObjectName("HanziText")
        self.word_hanzi.setFont(QFont("Segoe UI", 34, QFont.Bold))
        self.word_pinyin = QLabel("Pinyin: --")
        self.word_meaning = QLabel("Nghĩa tiếng Việt: --")
        self.word_example = QLabel("")
        for widget in [self.word_pinyin, self.word_meaning, self.word_example]:
            widget.setWordWrap(True)
        actions = QHBoxLayout()
        for text, obj, slot in [
            ("▶ Audio", "Primary", self.speak_current_word),
            ("Đã nhớ", "Success", lambda: self.mark_current_word(True)),
            ("Chưa nhớ", "Danger", lambda: self.mark_current_word(False)),
            ("Yêu thích", "", self.favorite_current_word),
        ]:
            btn = QPushButton(text)
            if obj:
                btn.setObjectName(obj)
            btn.clicked.connect(slot)
            actions.addWidget(btn)
        box.addWidget(self.word_hanzi)
        box.addWidget(self.word_pinyin)
        box.addWidget(self.word_meaning)
        box.addWidget(self.word_example)
        box.addLayout(actions)
        layout.addWidget(detail)

    def _flashcard_page(self):
        layout = self.page("Flashcard", "flashcard")
        layout.addWidget(self.guide("flashcard", "Chọn cấp HSK rồi ôn bằng thẻ. Bấm Lật thẻ hoặc phím Space để xem nghĩa và ví dụ. Bấm Next hoặc phím mũi tên phải để sang từ mới, Audio hoặc phím S để nghe phát âm."))
        controls = QHBoxLayout()
        self.flash_level = QComboBox()
        self.flash_level.addItems(["All", "HSK1", "HSK2", "HSK3", "HSK4", "HSK5", "HSK6"])
        self.flash_level.currentTextChanged.connect(self.reset_flashcards)
        self.auto_next = QCheckBox("Auto next")
        self.auto_next.toggled.connect(lambda enabled: self.auto_timer.start(3500) if enabled else self.auto_timer.stop())
        controls.addWidget(self.flash_level)
        controls.addWidget(self.auto_next)
        controls.addStretch()
        layout.addLayout(controls)

        self.flash_card, card_layout = self.card()
        self.flash_card.setMinimumHeight(390)
        self.flash_text = QLabel("点击翻卡")
        self.flash_text.setObjectName("FlashHanziText")
        self.flash_text.setAlignment(Qt.AlignCenter)
        self.flash_text.setWordWrap(True)
        self.flash_text.setFont(QFont("Segoe UI", 38, QFont.Bold))
        card_layout.addWidget(self.flash_text, 1)
        layout.addWidget(self.flash_card)

        actions = QHBoxLayout()
        for label, slot in [("Lật thẻ (Space)", self.flip_flashcard), ("Next (→)", self.next_flashcard), ("Audio (S)", self.speak_current_flashcard), ("Random", self.reset_flashcards)]:
            btn = QPushButton(label)
            btn.clicked.connect(slot)
            actions.addWidget(btn)
        layout.addLayout(actions)
        layout.addStretch()

    def _listening_page(self):
        layout = self.page("Luyện nghe", "listening")
        layout.addWidget(self.guide("listening", "Bấm Play để app phát một câu tiếng Trung. Nhập lại nội dung nghe được rồi bấm Chấm điểm để xem độ giống và đáp án đúng."))
        frame, box = self.card()
        self.listen_prompt = QLabel("Nhấn Play để nghe một câu tiếng Trung.")
        self.listen_prompt.setObjectName("Muted")
        self.listen_input = QLineEdit()
        self.listen_input.setPlaceholderText("Nhập lại nội dung nghe được...")
        self.listen_score = QLabel("Score: --")
        actions = QHBoxLayout()
        play = QPushButton("▶ Play")
        play.setObjectName("Primary")
        play.clicked.connect(self.play_listening)
        check = QPushButton("Chấm điểm")
        check.clicked.connect(self.check_listening)
        actions.addWidget(play)
        actions.addWidget(check)
        actions.addStretch()
        box.addWidget(self.listen_prompt)
        box.addWidget(self.listen_input)
        box.addLayout(actions)
        box.addWidget(self.listen_score)
        layout.addWidget(frame)
        layout.addStretch()

    def _quiz_page(self):
        layout = self.page("Quiz", "quiz")
        layout.addWidget(self.guide("quiz", "Chọn dạng câu hỏi hoặc Random. Trả lời bằng cách bấm đáp án hoặc nhập vào ô trả lời. Bấm Câu mới để đổi câu hỏi. Có thể bật/tắt Pinyin ngay trong màn Quiz."))
        frame, box = self.card()
        self.quiz_type = QComboBox()
        self.quiz_type.addItems(["Random", "Chọn đáp án đúng", "Điền từ thiếu", "Sắp xếp câu", "Nối từ"])
        self.quiz_type.currentTextChanged.connect(self.new_quiz)
        self.quiz_show_pinyin = QCheckBox("Hiển thị Pinyin")
        self.quiz_show_pinyin.setChecked(self.is_quiz_pinyin_visible())
        self.quiz_show_pinyin.toggled.connect(self.toggle_quiz_pinyin)
        self.quiz_question = QLabel("")
        self.quiz_question.setWordWrap(True)
        self.quiz_question.setFont(QFont("Segoe UI", 18, QFont.Bold))
        self.quiz_options = QVBoxLayout()
        self.quiz_feedback = QLabel("")
        next_btn = QPushButton("Câu mới")
        next_btn.setObjectName("Primary")
        next_btn.clicked.connect(self.new_quiz)
        box.addWidget(self.quiz_type)
        box.addWidget(self.quiz_show_pinyin)
        box.addWidget(self.quiz_question)
        box.addLayout(self.quiz_options)
        box.addWidget(self.quiz_feedback)
        box.addWidget(next_btn)
        layout.addWidget(frame)
        layout.addStretch()

    def _hsk_page(self):
        layout = self.page("Hệ thống HSK", "hsk")
        layout.addWidget(self.guide("hsk", "Bảng HSK cho biết tổng số từ, số từ đã học và phần trăm hoàn thành từng cấp. Hoàn thành thử thách hằng ngày để duy trì tiến độ học."))
        self.hsk_table = QTableWidget(0, 4)
        self.hsk_table.setHorizontalHeaderLabels(["Cấp", "Tổng từ", "Đã học", "Tiến độ"])
        layout.addWidget(self.hsk_table)
        challenge, box = self.card()
        box.addWidget(QLabel("Daily challenge"))
        self.challenge_label = QLabel("Hoàn thành 5 từ bất kỳ hôm nay để nhận XP.")
        self.challenge_label.setObjectName("Muted")
        box.addWidget(self.challenge_label)
        layout.addWidget(challenge)

    def _chat_page(self):
        layout = self.page("AI Chat luyện tiếng Trung", "chat")
        layout.addWidget(self.guide("chat", "Chọn trình độ Beginner, Intermediate hoặc Advanced. Nhập tiếng Việt, tiếng Anh hoặc tiếng Trung để nhận gợi ý luyện hội thoại và sửa câu cơ bản."))
        self.chat_level = QComboBox()
        self.chat_level.addItems(["Beginner", "Intermediate", "Advanced"])
        self.chat_box = QTextEdit()
        self.chat_box.setReadOnly(True)
        self.chat_input = QLineEdit()
        self.chat_input.setPlaceholderText("Nhập tiếng Việt, tiếng Anh hoặc tiếng Trung...")
        send = QPushButton("Gửi")
        send.setObjectName("Primary")
        send.clicked.connect(self.send_chat)
        row = QHBoxLayout()
        row.addWidget(self.chat_input, 1)
        row.addWidget(send)
        layout.addWidget(self.chat_level)
        layout.addWidget(self.chat_box)
        layout.addLayout(row)

    def _settings_page(self):
        layout = self.page("Cài đặt", "settings")
        layout.addWidget(self.guide("settings", "Cài đặt dùng để bật dark mode, đổi font/cỡ chữ từng tab, bật/tắt Pinyin, chỉnh tốc độ TTS, backup database, export JSON, reset level hoặc xóa dữ liệu đã import."))
        frame, box = self.card()
        self.dark_mode = QCheckBox("Dark mode")
        self.dark_mode.setChecked(self.db.get_setting("dark_mode", "false") == "true")
        self.dark_mode.toggled.connect(self.toggle_theme)
        self.show_guides = QCheckBox("Hiển thị hướng dẫn")
        self.show_guides.setChecked(self.are_guides_visible())
        self.show_guides.toggled.connect(self.toggle_guides)
        self.font_tab_combo = QComboBox()
        self.font_tab_combo.addItems(self.tab_labels)
        self.font_tab_combo.currentIndexChanged.connect(self.load_tab_font_controls)
        self.font_combo = QComboBox()
        self.font_combo.addItems(["Segoe UI", "Arial", "Microsoft YaHei", "Noto Sans CJK SC"])
        self.font_combo.currentTextChanged.connect(self.update_font_family)
        self.font_size_slider = QSlider(Qt.Horizontal)
        self.font_size_slider.setRange(11, 22)
        self.font_size_slider.valueChanged.connect(self.update_font_size)
        self.font_size_label = QLabel("Cỡ chữ: 13px")
        self.hanzi_size_slider = QSlider(Qt.Horizontal)
        self.hanzi_size_slider.setRange(22, 72)
        self.hanzi_size_slider.setValue(int(self.db.get_setting("hanzi_font_size", "34")))
        self.hanzi_size_slider.valueChanged.connect(self.update_hanzi_font_size)
        self.hanzi_size_label = QLabel(f'Cỡ chữ Hán: {self.hanzi_size_slider.value()}px')
        self.show_pinyin = QCheckBox("Hiển thị Pinyin")
        self.show_pinyin.setChecked(self.is_pinyin_visible())
        self.show_pinyin.toggled.connect(self.toggle_pinyin)
        self.rate_slider = QSlider(Qt.Horizontal)
        self.rate_slider.setRange(90, 230)
        self.rate_slider.setValue(int(self.db.get_setting("tts_rate", "155")))
        self.rate_slider.valueChanged.connect(self.update_tts_rate)
        backup_btn = QPushButton("Backup database")
        backup_btn.clicked.connect(self.backup_database)
        export_btn = QPushButton("Export JSON")
        export_btn.clicked.connect(self.export_json)
        reset_level_btn = QPushButton("Reset level")
        reset_level_btn.setObjectName("Danger")
        reset_level_btn.clicked.connect(self.reset_level)
        delete_imported_btn = QPushButton("Xóa toàn bộ từ đã import")
        delete_imported_btn.setObjectName("Danger")
        delete_imported_btn.clicked.connect(self.delete_imported_words)
        ocr_btn = QPushButton("OCR ảnh chữ Trung")
        ocr_btn.clicked.connect(lambda: QMessageBox.information(self, "OCR", "OCR cần cài thêm pytesseract và Tesseract language pack chi_sim. Khung tính năng đã sẵn sàng để mở rộng."))
        box.addWidget(self.dark_mode)
        box.addWidget(self.show_guides)
        box.addWidget(QLabel("Tab áp dụng font"))
        box.addWidget(self.font_tab_combo)
        box.addWidget(QLabel("Font chữ"))
        box.addWidget(self.font_combo)
        box.addWidget(self.font_size_label)
        box.addWidget(self.font_size_slider)
        box.addWidget(self.hanzi_size_label)
        box.addWidget(self.hanzi_size_slider)
        box.addWidget(self.show_pinyin)
        box.addWidget(QLabel("Tốc độ đọc TTS"))
        box.addWidget(self.rate_slider)
        box.addWidget(backup_btn)
        box.addWidget(export_btn)
        box.addWidget(reset_level_btn)
        box.addWidget(delete_imported_btn)
        box.addWidget(ocr_btn)
        layout.addWidget(frame)
        layout.addStretch()
        self.load_tab_font_controls()

    def refresh_all(self):
        self.refresh_dashboard()
        self.load_vocabulary()
        self.reset_flashcards()
        self.new_quiz()
        self.refresh_hsk()

    def refresh_dashboard(self):
        stats = self.db.dashboard_stats()
        for key, label in self.metric_labels.items():
            label.setText(str(stats[key]))
        self.progress.setValue(stats["progress"])
        self.hero_progress.setValue(stats["progress"])
        self.hero_progress_text.setText(f"Tiến độ tổng: {stats['progress']}%")
        self.chart.set_data(stats["hsk"])
        level = max(1, stats["xp"] // 100 + 1)
        self.hero_meta.setText(f"XP {stats['xp']} · Level {level} · Streak {stats['streak']} ngày")
        self.level_label.setText(f"XP {stats['xp']} · Level {level}")

    def is_pinyin_visible(self) -> bool:
        return self.db.get_setting("show_pinyin", "true") == "true"

    def is_quiz_pinyin_visible(self) -> bool:
        return self.db.get_setting("quiz_show_pinyin", "true") == "true"

    def are_guides_visible(self) -> bool:
        return self.db.get_setting("show_guides", "false") == "true"

    def hanzi_font_size(self) -> int:
        return int(self.db.get_setting("hanzi_font_size", "34"))

    def contains_hanzi(self, text: str) -> bool:
        return any("\u4e00" <= ch <= "\u9fff" for ch in text or "")

    def load_vocabulary(self):
        rows = self.db.fetch_words(self.vocab_level.currentText())
        self.vocab_rows = rows
        self.vocab_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            pinyin = row["pinyin"] if self.is_pinyin_visible() else ""
            example_pinyin = row["example_pinyin"] if "example_pinyin" in row.keys() else ""
            for c, value in enumerate([row["hsk_level"], row["hanzi"], pinyin, row["meaning_vi"], row["example_cn"], example_pinyin, row["example_vi"]]):
                item = QTableWidgetItem(str(value))
                if c in {1, 4} and self.contains_hanzi(str(value)):
                    item.setFont(QFont("Microsoft YaHei", max(12, self.hanzi_font_size() - 14), QFont.Bold if c == 1 else QFont.Normal))
                self.vocab_table.setItem(r, c, item)
        self.vocab_table.verticalHeader().setDefaultSectionSize(max(32, self.hanzi_font_size() + 8))
        self.vocab_table.resizeColumnsToContents()
        if rows:
            self.vocab_table.selectRow(0)
        else:
            self.current_word = None
            self.word_hanzi.setText("Chưa có từ")
            self.word_pinyin.setVisible(True)
            self.word_pinyin.setText("Pinyin: --")
            self.word_meaning.setText("Hãy import dữ liệu hoặc chọn cấp HSK khác.")
            self.word_example.setText("")

    def select_vocab_word(self):
        indexes = self.vocab_table.selectionModel().selectedRows()
        if not indexes:
            return
        self.current_word = self.vocab_rows[indexes[0].row()]
        self.word_hanzi.setText(self.current_word["hanzi"])
        self.word_hanzi.setFont(QFont("Microsoft YaHei", self.hanzi_font_size(), QFont.Bold))
        self.word_pinyin.setVisible(self.is_pinyin_visible())
        self.word_pinyin.setText(f'Pinyin: {self.current_word["pinyin"]}' if self.is_pinyin_visible() else "")
        self.word_meaning.setText(f'Nghĩa tiếng Việt: {self.current_word["meaning_vi"]}')
        self.word_example.setText(f'{self.current_word["example_cn"]}\n{self.current_word["example_vi"]}')

    def speak_current_word(self):
        if self.current_word:
            ok, message = self.tts.speak(self.current_word["hanzi"])
            if not ok and "still speaking" not in message:
                QMessageBox.warning(self, "TTS", message)

    def mark_current_word(self, remembered: bool):
        if not self.current_word:
            return
        self.db.mark_word(self.current_word["id"], remembered)
        self.refresh_dashboard()
        self.refresh_hsk()
        self.load_vocabulary()

    def favorite_current_word(self):
        if self.current_word:
            self.db.toggle_favorite(self.current_word["id"])
            self.load_vocabulary()

    def reset_flashcards(self):
        self.flash_words = self.db.random_words(30, self.flash_level.currentText())
        self.flash_index = 0
        self.flash_front = True
        self.show_flashcard()

    def show_flashcard(self):
        if not self.flash_words:
            self.flash_text.setText("No words")
            return
        word = self.flash_words[self.flash_index % len(self.flash_words)]
        if self.flash_front:
            self.flash_text.setObjectName("FlashHanziText")
            self.flash_text.style().unpolish(self.flash_text)
            self.flash_text.style().polish(self.flash_text)
            self.flash_text.setFont(QFont("Microsoft YaHei", max(28, self.hanzi_font_size() + 8), QFont.Bold))
            self.flash_text.setText(word["hanzi"])
            return
        self.flash_text.setObjectName("FlashBackText")
        self.flash_text.style().unpolish(self.flash_text)
        self.flash_text.style().polish(self.flash_text)
        self.flash_text.setFont(QFont(self.db.get_setting("font_family_flashcard", "Segoe UI"), int(self.db.get_setting("font_size_flashcard", "13")) + 10, QFont.Bold))
        parts = []
        if self.is_pinyin_visible():
            parts.append(f'Từ: {word["pinyin"]}')
        parts.append(f'Nghĩa: {word["meaning_vi"]}')
        parts.append("")
        parts.append(word["example_cn"])
        if self.is_pinyin_visible():
            example_pinyin = word["example_pinyin"] if "example_pinyin" in word.keys() and word["example_pinyin"] else word["pinyin"]
            parts.append(f'Pinyin câu: {example_pinyin}')
        if word["example_vi"]:
            parts.append(f'Nghĩa câu: {word["example_vi"]}')
        self.flash_text.setText("\n".join(parts))

    def flip_flashcard(self):
        if self.pages.currentIndex() != 2:
            return
        anim = QPropertyAnimation(self.flash_card, b"maximumHeight", self)
        anim.setDuration(180)
        anim.setStartValue(self.flash_card.height())
        anim.setKeyValueAt(0.5, 40)
        anim.setEndValue(300)
        anim.setEasingCurve(QEasingCurve.InOutCubic)
        anim.finished.connect(lambda: None)
        anim.start()
        self.flash_anim = anim
        self.flash_front = not self.flash_front
        QTimer.singleShot(90, self.show_flashcard)

    def next_flashcard(self):
        if not self.flash_words:
            return
        self.flash_index = (self.flash_index + 1) % len(self.flash_words)
        self.flash_front = True
        self.show_flashcard()

    def speak_current_flashcard(self):
        if self.flash_words:
            word = self.flash_words[self.flash_index % len(self.flash_words)]
            ok, message = self.tts.speak(word["hanzi"])
            if not ok and "still speaking" not in message:
                QMessageBox.warning(self, "TTS", message)

    def play_listening(self):
        words = self.db.random_words(1)
        if not words:
            self.listen_word = None
            self.listen_xp_awarded = False
            self.listen_prompt.setText("Chưa có từ để luyện nghe. Hãy import dữ liệu trước.")
            self.listen_score.setText("Score: --")
            return
        self.listen_word = words[0]
        self.listen_xp_awarded = False
        self.listen_prompt.setText("Đã phát audio. Hãy nhập lại chữ Hán bạn nghe được.")
        self.listen_input.clear()
        self.listen_score.setText("Score: --")
        self.listen_score.setFont(QFont(self.db.get_setting("font_family_listening", "Segoe UI"), int(self.db.get_setting("font_size_listening", "13"))))
        ok, message = self.tts.speak(self.listen_word["example_cn"])
        if not ok and "still speaking" not in message:
            QMessageBox.warning(self, "TTS", message)

    def check_listening(self):
        if not self.listen_word:
            QMessageBox.information(self, "Listening", "Nhấn Play trước.")
            return
        score = similarity_score(self.listen_word["example_cn"], self.listen_input.text())
        self.listen_score.setText(f'Score: {score}% · Đáp án: {self.listen_word["example_cn"]}')
        self.listen_score.setFont(QFont("Microsoft YaHei", max(14, self.hanzi_font_size() - 10), QFont.Bold))
        if not self.listen_xp_awarded:
            self.db.increment_xp(max(1, score // 20))
            self.listen_xp_awarded = True
        self.refresh_dashboard()

    def new_quiz(self):
        if self.quiz_refreshing:
            return
        self.quiz_refreshing = True
        try:
            self.build_quiz()
        finally:
            self.quiz_refreshing = False

    def build_quiz(self):
        while self.quiz_options.count():
            item = self.quiz_options.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.quiz_input = None
        self.quiz_option_buttons = []
        self.quiz_xp_awarded = False
        words = self.db.random_words(4)
        if len(words) < 4:
            self.quiz_answer = None
            self.quiz_question.setText("Cần ít nhất 4 từ vựng để tạo quiz. Hãy import thêm dữ liệu.")
            self.quiz_feedback.setText("")
            return
        qtype = self.quiz_type.currentText()
        if qtype == "Random":
            qtype = random.choice(["Chọn đáp án đúng", "Điền từ thiếu", "Sắp xếp câu", "Nối từ"])
        answer = words[0]
        self.quiz_answer = answer["meaning_vi"]
        if qtype in {"Chọn đáp án đúng", "Nối từ"}:
            pinyin_hint = f' ({answer["pinyin"]})' if self.is_quiz_pinyin_visible() else ""
            self.quiz_question.setText(f'{qtype}: "{answer["hanzi"]}"{pinyin_hint} nghĩa là gì?')
            self.quiz_question.setFont(QFont("Microsoft YaHei", max(18, self.hanzi_font_size() - 8), QFont.Bold))
            options = [row["meaning_vi"] for row in words]
            random.shuffle(options)
            for opt in options:
                btn = QPushButton(opt)
                btn.clicked.connect(lambda checked=False, value=opt, button=btn: self.check_quiz(value, button))
                self.quiz_options.addWidget(btn)
                self.quiz_option_buttons.append(btn)
        elif qtype == "Điền từ thiếu":
            pinyin_hint = f' ({answer["pinyin"]})' if self.is_quiz_pinyin_visible() else ""
            self.quiz_question.setText(f'Điền nghĩa tiếng Việt cho: {answer["hanzi"]}{pinyin_hint}')
            self.quiz_question.setFont(QFont("Microsoft YaHei", max(18, self.hanzi_font_size() - 8), QFont.Bold))
            edit = QLineEdit()
            edit.setStyleSheet("")
            edit.setPlaceholderText("Nhập đáp án tiếng Việt...")
            edit.returnPressed.connect(lambda e=edit: self.check_quiz(e.text()))
            self.quiz_options.addWidget(edit)
            self.quiz_input = edit
            QTimer.singleShot(0, edit.setFocus)
        else:
            chars = list(answer["example_cn"])
            random.shuffle(chars)
            pinyin_hint = f'\nPinyin: {answer["pinyin"]}' if self.is_quiz_pinyin_visible() else ""
            self.quiz_question.setText("Sắp xếp câu: " + " / ".join(chars) + pinyin_hint)
            self.quiz_question.setFont(QFont("Microsoft YaHei", max(16, self.hanzi_font_size() - 12), QFont.Bold))
            edit = QLineEdit()
            edit.setPlaceholderText("Nhập lại câu đúng")
            self.quiz_answer = answer["example_cn"]
            edit.returnPressed.connect(lambda e=edit: self.check_quiz(e.text()))
            edit.setStyleSheet("")
            self.quiz_options.addWidget(edit)
            self.quiz_input = edit
            QTimer.singleShot(0, edit.setFocus)
        self.quiz_feedback.setText("")

    def check_quiz(self, value: str, selected_button: QPushButton | None = None):
        if not self.quiz_answer:
            return
        score = similarity_score(self.quiz_answer, value)
        if score >= 80:
            if self.quiz_xp_awarded:
                self.quiz_feedback.setText("Đúng.")
            else:
                self.quiz_feedback.setText("Đúng. +10 XP")
                self.db.increment_xp(10)
                self.quiz_xp_awarded = True
            self.mark_quiz_result(True, selected_button)
        else:
            self.quiz_feedback.setText(f"Chưa đúng. Đáp án: {self.quiz_answer}")
            self.mark_quiz_result(False, selected_button)
        self.refresh_dashboard()

    def mark_quiz_result(self, correct: bool, selected_button: QPushButton | None = None):
        if self.quiz_option_buttons:
            for button in self.quiz_option_buttons:
                button.setEnabled(False)
                if similarity_score(self.quiz_answer, button.text()) >= 80:
                    button.setStyleSheet("background: #16a34a; color: white; font-weight: 800;")
                elif button is selected_button:
                    button.setStyleSheet("background: #dc2626; color: white; font-weight: 800;")
            return

        if self.quiz_input:
            if correct:
                self.quiz_input.setStyleSheet("border: 2px solid #16a34a; color: #16a34a; font-weight: 800;")
            else:
                self.quiz_input.setStyleSheet("border: 2px solid #dc2626; color: #dc2626; font-weight: 800;")

    def refresh_hsk(self):
        rows = self.db.dashboard_stats()["hsk"]
        self.hsk_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            learned = row["learned"] or 0
            progress = int((learned / row["total"]) * 100) if row["total"] else 0
            for c, value in enumerate([row["hsk_level"], row["total"], learned, f"{progress}%"]):
                self.hsk_table.setItem(r, c, QTableWidgetItem(str(value)))
        self.hsk_table.resizeColumnsToContents()

    def send_chat(self):
        message = self.chat_input.text().strip()
        if not message:
            return
        level = self.chat_level.currentText()
        reply = self.tutor.reply(message, level)
        self.db.save_chat(level, message, reply)
        self.chat_box.append(f"You: {message}\nTutor: {reply}\n")
        self.chat_input.clear()

    def import_data(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import vocabulary", "", "Data files (*.csv *.xlsx *.xls *.json)")
        if not path:
            return
        try:
            rows = self.importer.load(path)
            inserted = self.db.add_words(rows)
            QMessageBox.information(self, "Import", f"Imported {inserted} words.")
            self.refresh_all()
        except Exception as exc:
            self.logger.exception("Import failed")
            QMessageBox.critical(self, "Import error", str(exc))

    def backup_database(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose backup folder")
        if not folder:
            return
        try:
            target = self.db.backup(Path(folder))
            QMessageBox.information(self, "Backup", f"Saved: {target}")
        except Exception as exc:
            self.logger.exception("Backup failed")
            QMessageBox.critical(self, "Backup error", str(exc))

    def export_json(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export JSON", "data/vocabulary_export.json", "JSON (*.json)")
        if not path:
            return
        try:
            target = self.db.export_json(Path(path))
            QMessageBox.information(self, "Export", f"Saved: {target}")
        except Exception as exc:
            self.logger.exception("Export failed")
            QMessageBox.critical(self, "Export error", str(exc))

    def delete_imported_words(self):
        count = self.db.imported_word_count()
        if count == 0:
            QMessageBox.information(self, "Xóa từ import", "Không có từ đã import để xóa.")
            return
        answer = QMessageBox.question(
            self,
            "Xóa từ import",
            f"Bạn có chắc muốn xóa toàn bộ {count} từ đã import? Dữ liệu mẫu HSK sẽ được giữ lại.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        try:
            deleted = self.db.delete_imported_words()
            QMessageBox.information(self, "Xóa từ import", f"Đã xóa {deleted} từ đã import.")
            self.refresh_all()
        except Exception as exc:
            self.logger.exception("Delete imported words failed")
            QMessageBox.critical(self, "Xóa từ import", str(exc))

    def reset_level(self):
        answer = QMessageBox.question(
            self,
            "Reset level",
            "Bạn có chắc muốn reset level? XP, streak, số từ đã học và lịch sử học sẽ về 0.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        try:
            self.db.reset_level()
            QMessageBox.information(self, "Reset level", "Đã reset level về 1.")
            self.refresh_all()
        except Exception as exc:
            self.logger.exception("Reset level failed")
            QMessageBox.critical(self, "Reset level", str(exc))

    def toggle_theme(self, enabled: bool):
        self.db.set_setting("dark_mode", "true" if enabled else "false")
        self._apply_theme()

    def update_font_family(self, value: str):
        if self.syncing_font_controls:
            return
        tab_key = self.current_font_tab_key()
        self.db.set_setting(f"font_family_{tab_key}", value)
        self.apply_tab_font(tab_key)

    def update_font_size(self, value: int):
        if self.syncing_font_controls:
            return
        tab_key = self.current_font_tab_key()
        self.db.set_setting(f"font_size_{tab_key}", str(value))
        self.font_size_label.setText(f"Cỡ chữ: {value}px")
        self.apply_tab_font(tab_key)

    def update_hanzi_font_size(self, value: int):
        self.db.set_setting("hanzi_font_size", str(value))
        self.hanzi_size_label.setText(f"Cỡ chữ Hán: {value}px")
        self.apply_all_tab_fonts()
        self.load_vocabulary()
        self.show_flashcard()
        self.new_quiz()
        if self.current_word:
            self.word_hanzi.setFont(QFont("Microsoft YaHei", value, QFont.Bold))
        if hasattr(self, "hero_glyph"):
            self.hero_glyph.setProperty("hanziSize", value)
            self.hero_glyph.update()

    def current_font_tab_key(self) -> str:
        index = self.font_tab_combo.currentIndex() if hasattr(self, "font_tab_combo") else 0
        if index < 0 or index >= len(self.tab_keys):
            return "dashboard"
        return self.tab_keys[index]

    def load_tab_font_controls(self):
        if not hasattr(self, "font_combo"):
            return
        tab_key = self.current_font_tab_key()
        family = self.db.get_setting(f"font_family_{tab_key}", self.db.get_setting("font_family", "Segoe UI"))
        size = int(self.db.get_setting(f"font_size_{tab_key}", self.db.get_setting("font_size", "13")))
        self.syncing_font_controls = True
        self.font_combo.setCurrentText(family)
        self.font_size_slider.setValue(size)
        self.font_size_label.setText(f"Cỡ chữ: {size}px")
        self.syncing_font_controls = False

    def apply_tab_font(self, tab_key: str):
        root = self.page_roots.get(tab_key)
        if not root:
            return
        family = self.db.get_setting(f"font_family_{tab_key}", self.db.get_setting("font_family", "Segoe UI"))
        size = int(self.db.get_setting(f"font_size_{tab_key}", self.db.get_setting("font_size", "13")))
        hanzi_size = self.hanzi_font_size()
        font = QFont(family, size)
        root.setFont(font)
        root.setStyleSheet(
            f"""
            QWidget {{
                font-family: "{family}";
                font-size: {size}px;
            }}
            QLabel {{
                font-family: "{family}";
                font-size: {size}px;
            }}
            QPushButton, QLineEdit, QTextEdit, QComboBox, QCheckBox, QTableWidget {{
                font-family: "{family}";
                font-size: {size}px;
            }}
            QLabel#Title {{
                font-family: "{family}";
                font-size: {size + 11}px;
            }}
            QLabel#HeroTitle {{
                font-family: "{family}";
                font-size: {size + 21}px;
            }}
            QLabel#HeroChinese {{
                font-family: "Microsoft YaHei";
                font-size: {hanzi_size + 8}px;
            }}
            QLabel#HanziText {{
                font-family: "Microsoft YaHei";
                font-size: {hanzi_size}px;
                font-weight: 800;
            }}
            QLabel#FlashHanziText {{
                font-family: "Microsoft YaHei";
                font-size: {hanzi_size + 8}px;
                font-weight: 800;
            }}
            QLabel#FlashBackText {{
                font-family: "{family}";
                font-size: {size + 6}px;
                font-weight: 800;
            }}
            QLabel#HeroKicker, QLabel#HeroSubtitle, QLabel#HeroMeta, QLabel#Muted {{
                font-family: "{family}";
                font-size: {size}px;
            }}
            QLabel#Metric {{
                font-family: "{family}";
                font-size: {size + 15}px;
            }}
            """
        )
        root.update()
        root.repaint()

    def apply_all_tab_fonts(self):
        for tab_key in self.tab_keys:
            self.apply_tab_font(tab_key)

    def toggle_pinyin(self, enabled: bool):
        self.db.set_setting("show_pinyin", "true" if enabled else "false")
        self.load_vocabulary()
        self.show_flashcard()
        self.new_quiz()

    def toggle_quiz_pinyin(self, enabled: bool):
        self.db.set_setting("quiz_show_pinyin", "true" if enabled else "false")
        self.new_quiz()

    def toggle_guides(self, enabled: bool):
        self.db.set_setting("show_guides", "true" if enabled else "false")
        for widget in self.guide_widgets.values():
            widget.setVisible(enabled)

    def update_tts_rate(self, value: int):
        self.db.set_setting("tts_rate", str(value))
        self.tts.set_rate(value)

    def _apply_theme(self):
        dark_enabled = self.db.get_setting("dark_mode", "false") == "true"
        qss = DARK_QSS if dark_enabled else LIGHT_QSS
        qss = qss.replace("%FONT_FAMILY%", self.db.get_setting("font_family", "Segoe UI"))
        qss = qss.replace("%FONT_SIZE%", self.db.get_setting("font_size", "13"))
        QApplication.instance().setStyleSheet(qss)
        self.apply_all_tab_fonts()
        if hasattr(self, "chart"):
            self.chart.set_dark_mode(dark_enabled)
        if hasattr(self, "hero_glyph"):
            self.hero_glyph.setProperty("hanziSize", self.hanzi_font_size())
            self.hero_glyph.set_dark_mode(dark_enabled)

    def update_shortcuts(self):
        enabled = self.pages.currentIndex() == 2
        for shortcut in self.flash_shortcuts:
            shortcut.setEnabled(enabled)

    def closeEvent(self, event):
        self.auto_timer.stop()
        super().closeEvent(event)
