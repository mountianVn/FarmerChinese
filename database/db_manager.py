import json
import shutil
import sqlite3
import sys
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Iterable

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from utils.logger import setup_logger


SAMPLE_WORDS = [
    ("HSK1", "你好", "nǐ hǎo", "xin chào", "你好，我叫安。", "nǐ hǎo, wǒ jiào Ān.", "Xin chào, tôi tên là An."),
    ("HSK1", "谢谢", "xiè xie", "cảm ơn", "谢谢你的帮助。", "xiè xie nǐ de bāng zhù.", "Cảm ơn sự giúp đỡ của bạn."),
    ("HSK1", "学习", "xué xí", "học tập", "我每天学习中文。", "wǒ měi tiān xué xí zhōng wén.", "Tôi học tiếng Trung mỗi ngày."),
    ("HSK1", "朋友", "péng you", "bạn bè", "她是我的朋友。", "tā shì wǒ de péng you.", "Cô ấy là bạn của tôi."),
    ("HSK2", "旅游", "lǚ yóu", "du lịch", "我喜欢去中国旅游。", "wǒ xǐ huan qù zhōng guó lǚ yóu.", "Tôi thích đi Trung Quốc du lịch."),
    ("HSK2", "运动", "yùn dòng", "vận động", "运动让身体更健康。", "yùn dòng ràng shēn tǐ gèng jiàn kāng.", "Vận động giúp cơ thể khỏe hơn."),
    ("HSK3", "环境", "huán jìng", "môi trường", "这里的环境很好。", "zhè lǐ de huán jìng hěn hǎo.", "Môi trường ở đây rất tốt."),
    ("HSK3", "认真", "rèn zhēn", "nghiêm túc", "他学习很认真。", "tā xué xí hěn rèn zhēn.", "Anh ấy học rất nghiêm túc."),
    ("HSK4", "经验", "jīng yàn", "kinh nghiệm", "这份工作需要经验。", "zhè fèn gōng zuò xū yào jīng yàn.", "Công việc này cần kinh nghiệm."),
    ("HSK4", "解决", "jiě jué", "giải quyết", "我们可以解决这个问题。", "wǒ men kě yǐ jiě jué zhè ge wèn tí.", "Chúng ta có thể giải quyết vấn đề này."),
    ("HSK5", "沟通", "gōu tōng", "giao tiếp", "良好的沟通很重要。", "liáng hǎo de gōu tōng hěn zhòng yào.", "Giao tiếp tốt rất quan trọng."),
    ("HSK5", "效率", "xiào lǜ", "hiệu suất", "这个方法提高了效率。", "zhè ge fāng fǎ tí gāo le xiào lǜ.", "Phương pháp này tăng hiệu suất."),
    ("HSK6", "贯彻", "guàn chè", "quán triệt", "公司贯彻新的策略。", "gōng sī guàn chè xīn de cè lüè.", "Công ty quán triệt chiến lược mới."),
    ("HSK6", "潜力", "qián lì", "tiềm năng", "这个学生很有潜力。", "zhè ge xué sheng hěn yǒu qián lì.", "Học sinh này có rất nhiều tiềm năng."),
]

SAMPLE_HANZI = [word[1] for word in SAMPLE_WORDS]
MOJIBAKE_MARKERS = ("Ã", "Â", "ä", "æ", "è", "ç", "ï")


class DatabaseManager:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.logger = setup_logger()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            self.logger.exception("Database transaction failed")
            raise
        finally:
            conn.close()

    def initialize(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS vocabulary (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hsk_level TEXT NOT NULL,
                    hanzi TEXT NOT NULL,
                    pinyin TEXT NOT NULL,
                    meaning_vi TEXT NOT NULL,
                    example_cn TEXT NOT NULL,
                    example_pinyin TEXT DEFAULT '',
                    example_vi TEXT DEFAULT '',
                    audio_path TEXT DEFAULT '',
                    source TEXT DEFAULT 'sample',
                    is_favorite INTEGER DEFAULT 0,
                    learned_count INTEGER DEFAULT 0,
                    review_count INTEGER DEFAULT 0,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS study_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    word_id INTEGER,
                    status TEXT NOT NULL,
                    studied_at TEXT NOT NULL,
                    FOREIGN KEY(word_id) REFERENCES vocabulary(id)
                );

                CREATE TABLE IF NOT EXISTS app_settings (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    level TEXT NOT NULL,
                    user_message TEXT NOT NULL,
                    bot_message TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            columns = {row["name"] for row in conn.execute("PRAGMA table_info(vocabulary)").fetchall()}
            source_was_missing = "source" not in columns
            migrations = {
                "example_pinyin": "TEXT DEFAULT ''",
                "audio_path": "TEXT DEFAULT ''",
                "source": "TEXT DEFAULT 'sample'",
                "is_favorite": "INTEGER DEFAULT 0",
                "learned_count": "INTEGER DEFAULT 0",
                "review_count": "INTEGER DEFAULT 0",
            }
            for column, definition in migrations.items():
                if column not in columns:
                    conn.execute(f"ALTER TABLE vocabulary ADD COLUMN {column} {definition}")
                    columns.add(column)
            if source_was_missing:
                self._mark_existing_imported_words(conn)
            count = conn.execute("SELECT COUNT(*) FROM vocabulary").fetchone()[0]
            if count == 0:
                self._seed_sample_words(conn)
                self.logger.info("Seeded sample vocabulary")
            else:
                self._repair_mojibake_sample_words(conn)
                self._sync_sample_word_metadata(conn)
            conn.executemany(
                "INSERT OR IGNORE INTO app_settings(key, value) VALUES (?, ?)",
                [
                    ("dark_mode", "false"),
                    ("font_family", "Segoe UI"),
                    ("font_size", "13"),
                    ("hanzi_font_size", "34"),
                    ("quiz_show_pinyin", "true"),
                    ("font_family_dashboard", "Segoe UI"),
                    ("font_size_dashboard", "13"),
                    ("font_family_vocabulary", "Segoe UI"),
                    ("font_size_vocabulary", "13"),
                    ("font_family_flashcard", "Segoe UI"),
                    ("font_size_flashcard", "13"),
                    ("font_family_listening", "Segoe UI"),
                    ("font_size_listening", "13"),
                    ("font_family_quiz", "Segoe UI"),
                    ("font_size_quiz", "13"),
                    ("font_family_hsk", "Segoe UI"),
                    ("font_size_hsk", "13"),
                    ("font_family_chat", "Segoe UI"),
                    ("font_size_chat", "13"),
                    ("font_family_settings", "Segoe UI"),
                    ("font_size_settings", "13"),
                    ("show_guides", "false"),
                    ("show_pinyin", "true"),
                    ("tts_rate", "155"),
                    ("xp", "0"),
                ],
            )

    def _seed_sample_words(self, conn: sqlite3.Connection) -> None:
        conn.executemany(
            """
            INSERT INTO vocabulary
            (hsk_level, hanzi, pinyin, meaning_vi, example_cn, example_pinyin, example_vi, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, 'sample')
            """,
            SAMPLE_WORDS,
        )

    def _repair_mojibake_sample_words(self, conn: sqlite3.Connection) -> None:
        rows = conn.execute(
            """
            SELECT id, hanzi, learned_count, review_count, is_favorite
            FROM vocabulary
            ORDER BY id
            LIMIT ?
            """,
            (len(SAMPLE_WORDS),),
        ).fetchall()
        if len(rows) != len(SAMPLE_WORDS):
            return
        current_hanzi = [row["hanzi"] for row in rows]
        if current_hanzi == SAMPLE_HANZI:
            return
        if not any(any(marker in hanzi for marker in MOJIBAKE_MARKERS) for hanzi in current_hanzi):
            return

        for row, sample in zip(rows, SAMPLE_WORDS):
            conn.execute(
                """
                UPDATE vocabulary
                SET hsk_level = ?, hanzi = ?, pinyin = ?, meaning_vi = ?,
                    example_cn = ?, example_pinyin = ?, example_vi = ?
                WHERE id = ?
                """,
                (*sample, row["id"]),
            )
        self.logger.info("Repaired mojibake sample vocabulary")

    def _sync_sample_word_metadata(self, conn: sqlite3.Connection) -> None:
        rows = conn.execute(
            """
            SELECT id, hanzi
            FROM vocabulary
            WHERE source = 'sample'
            ORDER BY id
            LIMIT ?
            """,
            (len(SAMPLE_WORDS),),
        ).fetchall()
        if len(rows) != len(SAMPLE_WORDS):
            return
        if [row["hanzi"] for row in rows] != SAMPLE_HANZI:
            return
        for row, sample in zip(rows, SAMPLE_WORDS):
            conn.execute(
                """
                UPDATE vocabulary
                SET hsk_level = ?, hanzi = ?, pinyin = ?, meaning_vi = ?,
                    example_cn = ?, example_pinyin = ?, example_vi = ?
                WHERE id = ?
                """,
                (*sample, row["id"]),
            )

    def _mark_existing_imported_words(self, conn: sqlite3.Connection) -> None:
        sample_ids = [
            row["id"]
            for row in conn.execute(
                "SELECT id FROM vocabulary ORDER BY id LIMIT ?",
                (len(SAMPLE_WORDS),),
            ).fetchall()
        ]
        if not sample_ids:
            return
        placeholders = ",".join("?" for _ in sample_ids)
        conn.execute(f"UPDATE vocabulary SET source = 'sample' WHERE id IN ({placeholders})", sample_ids)
        conn.execute(f"UPDATE vocabulary SET source = 'imported' WHERE id NOT IN ({placeholders})", sample_ids)

    def fetch_words(self, level: str | None = None, favorites_only: bool = False) -> list[sqlite3.Row]:
        query = "SELECT * FROM vocabulary WHERE 1=1"
        params: list[Any] = []
        if level and level != "All":
            query += " AND hsk_level = ?"
            params.append(level)
        if favorites_only:
            query += " AND is_favorite = 1"
        query += " ORDER BY hsk_level, id"
        with self.connect() as conn:
            return conn.execute(query, params).fetchall()

    def random_words(self, limit: int = 10, level: str | None = None) -> list[sqlite3.Row]:
        query = "SELECT * FROM vocabulary"
        params: list[Any] = []
        if level and level != "All":
            query += " WHERE hsk_level = ?"
            params.append(level)
        query += " ORDER BY RANDOM() LIMIT ?"
        params.append(limit)
        with self.connect() as conn:
            return conn.execute(query, params).fetchall()

    def add_words(self, rows: Iterable[dict[str, Any]]) -> int:
        inserted = 0
        with self.connect() as conn:
            for row in rows:
                try:
                    conn.execute(
                        """
                        INSERT INTO vocabulary
                        (hsk_level, hanzi, pinyin, meaning_vi, example_cn, example_pinyin, example_vi, audio_path, source)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'imported')
                        """,
                        (
                            row.get("hsk_level", "HSK1"),
                            row["hanzi"],
                            row.get("pinyin", ""),
                            row.get("meaning_vi", ""),
                            row.get("example_cn", ""),
                            row.get("example_pinyin", ""),
                            row.get("example_vi", ""),
                            row.get("audio_path", ""),
                        ),
                    )
                    inserted += 1
                except KeyError:
                    self.logger.warning("Skipped imported row missing hanzi: %s", row)
        return inserted

    def imported_word_count(self) -> int:
        with self.connect() as conn:
            return conn.execute("SELECT COUNT(*) FROM vocabulary WHERE source = 'imported'").fetchone()[0]

    def delete_imported_words(self) -> int:
        with self.connect() as conn:
            ids = [
                row["id"]
                for row in conn.execute("SELECT id FROM vocabulary WHERE source = 'imported'").fetchall()
            ]
            if not ids:
                return 0
            placeholders = ",".join("?" for _ in ids)
            conn.execute(f"DELETE FROM study_logs WHERE word_id IN ({placeholders})", ids)
            conn.execute(f"DELETE FROM vocabulary WHERE id IN ({placeholders})", ids)
            return len(ids)

    def mark_word(self, word_id: int, remembered: bool) -> None:
        status = "remembered" if remembered else "forgot"
        today = datetime.now().isoformat(timespec="seconds")
        with self.connect() as conn:
            conn.execute("INSERT INTO study_logs(word_id, status, studied_at) VALUES (?, ?, ?)", (word_id, status, today))
            if remembered:
                conn.execute("UPDATE vocabulary SET learned_count = learned_count + 1 WHERE id = ?", (word_id,))
                self.increment_xp(8, conn)
            else:
                conn.execute("UPDATE vocabulary SET review_count = review_count + 1 WHERE id = ?", (word_id,))
                self.increment_xp(2, conn)

    def toggle_favorite(self, word_id: int) -> int:
        with self.connect() as conn:
            row = conn.execute("SELECT is_favorite FROM vocabulary WHERE id = ?", (word_id,)).fetchone()
            new_value = 0 if row and row["is_favorite"] else 1
            conn.execute("UPDATE vocabulary SET is_favorite = ? WHERE id = ?", (new_value, word_id))
            return new_value

    def dashboard_stats(self) -> dict[str, Any]:
        today = date.today().isoformat()
        with self.connect() as conn:
            total = conn.execute("SELECT COUNT(*) FROM vocabulary WHERE learned_count > 0").fetchone()[0]
            today_count = conn.execute("SELECT COUNT(DISTINCT word_id) FROM study_logs WHERE date(studied_at)=?", (today,)).fetchone()[0]
            all_words = conn.execute("SELECT COUNT(*) FROM vocabulary").fetchone()[0]
            xp = int(self.get_setting("xp", "0", conn))
            logs = conn.execute("SELECT DISTINCT date(studied_at) AS day FROM study_logs ORDER BY day DESC").fetchall()
            hsk_rows = conn.execute(
                """
                SELECT hsk_level, COUNT(*) AS total,
                SUM(CASE WHEN learned_count > 0 THEN 1 ELSE 0 END) AS learned
                FROM vocabulary GROUP BY hsk_level ORDER BY hsk_level
                """
            ).fetchall()
        streak = self._calculate_streak([row["day"] for row in logs])
        progress = int((total / all_words) * 100) if all_words else 0
        return {"total_learned": total, "today_count": today_count, "streak": streak, "progress": progress, "xp": xp, "hsk": hsk_rows}

    def _calculate_streak(self, days: list[str]) -> int:
        day_set = {datetime.strptime(day, "%Y-%m-%d").date() for day in days if day}
        current = date.today()
        streak = 0
        while current in day_set:
            streak += 1
            current -= timedelta(days=1)
        return streak

    def get_setting(self, key: str, default: str = "", conn: sqlite3.Connection | None = None) -> str:
        if conn:
            row = conn.execute("SELECT value FROM app_settings WHERE key = ?", (key,)).fetchone()
            return row["value"] if row else default
        with self.connect() as local_conn:
            return self.get_setting(key, default, local_conn)

    def set_setting(self, key: str, value: str) -> None:
        with self.connect() as conn:
            conn.execute("INSERT OR REPLACE INTO app_settings(key, value) VALUES (?, ?)", (key, value))

    def increment_xp(self, points: int, conn: sqlite3.Connection | None = None) -> None:
        current = int(self.get_setting("xp", "0", conn))
        if conn:
            conn.execute("INSERT OR REPLACE INTO app_settings(key, value) VALUES ('xp', ?)", (str(current + points),))
        else:
            self.set_setting("xp", str(current + points))

    def reset_level(self) -> None:
        with self.connect() as conn:
            conn.execute("UPDATE vocabulary SET learned_count = 0, review_count = 0")
            conn.execute("DELETE FROM study_logs")
            conn.execute("INSERT OR REPLACE INTO app_settings(key, value) VALUES ('xp', '0')")

    def save_chat(self, level: str, user_message: str, bot_message: str) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT INTO chat_history(level, user_message, bot_message) VALUES (?, ?, ?)",
                (level, user_message, bot_message),
            )

    def backup(self, destination: Path) -> Path:
        destination.mkdir(parents=True, exist_ok=True)
        target = destination / f"chinese_learning_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        shutil.copy2(self.db_path, target)
        return target

    def export_json(self, destination: Path) -> Path:
        rows = [dict(row) for row in self.fetch_words()]
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        return destination
