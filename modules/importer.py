import json
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

import pandas as pd

try:
    from pypinyin import Style, lazy_pinyin
except ImportError:
    Style = None
    lazy_pinyin = None


WORD_TRANSLATIONS = {
    "你好": "xin chào",
    "谢谢": "cảm ơn",
    "再见": "tạm biệt",
    "学习": "học tập",
    "中文": "tiếng Trung",
    "汉语": "tiếng Hán",
    "普通话": "tiếng phổ thông",
    "朋友": "bạn bè",
    "老师": "giáo viên",
    "学生": "học sinh",
    "学校": "trường học",
    "中国": "Trung Quốc",
    "中国人": "người Trung Quốc",
    "越南": "Việt Nam",
    "越南语": "tiếng Việt",
    "英语": "tiếng Anh",
    "法语": "tiếng Pháp",
    "德语": "tiếng Đức",
    "日语": "tiếng Nhật",
    "韩语": "tiếng Hàn",
    "韩国语": "tiếng Hàn",
    "西班牙语": "tiếng Tây Ban Nha",
    "俄语": "tiếng Nga",
    "泰语": "tiếng Thái",
    "对": "đúng",
    "错": "sai",
    "今天": "hôm nay",
    "明天": "ngày mai",
    "昨天": "hôm qua",
    "生日": "sinh nhật",
    "工作": "công việc",
    "旅游": "du lịch",
    "运动": "vận động",
    "环境": "môi trường",
    "认真": "nghiêm túc",
    "经验": "kinh nghiệm",
    "解决": "giải quyết",
    "沟通": "giao tiếp",
    "效率": "hiệu suất",
    "贯彻": "quán triệt",
    "潜力": "tiềm năng",
}

PINYIN_WORDS = {
    "你好": "nǐ hǎo",
    "谢谢": "xiè xie",
    "再见": "zài jiàn",
    "学习": "xué xí",
    "正在": "zhèng zài",
    "这个": "zhè ge",
    "词": "cí",
    "中文": "zhōng wén",
    "汉语": "hàn yǔ",
    "普通话": "pǔ tōng huà",
    "朋友": "péng you",
    "老师": "lǎo shī",
    "学生": "xué sheng",
    "学校": "xué xiào",
    "中国": "zhōng guó",
    "中国人": "zhōng guó rén",
    "越南": "yuè nán",
    "越南语": "yuè nán yǔ",
    "英语": "yīng yǔ",
    "法语": "fǎ yǔ",
    "德语": "dé yǔ",
    "日语": "rì yǔ",
    "韩语": "hán yǔ",
    "韩国语": "hán guó yǔ",
    "西班牙语": "xī bān yá yǔ",
    "俄语": "é yǔ",
    "泰语": "tài yǔ",
    "对": "duì",
    "错": "cuò",
    "见": "jiàn",
    "土": "tǔ",
    "今天": "jīn tiān",
    "明天": "míng tiān",
    "昨天": "zuó tiān",
    "生日": "shēng rì",
    "工作": "gōng zuò",
    "旅游": "lǚ yóu",
    "运动": "yùn dòng",
    "环境": "huán jìng",
    "认真": "rèn zhēn",
    "经验": "jīng yàn",
    "解决": "jiě jué",
    "沟通": "gōu tōng",
    "效率": "xiào lǜ",
    "贯彻": "guàn chè",
    "潜力": "qián lì",
}

PINYIN_CHARS = {
    "我": "wǒ",
    "正": "zhèng",
    "在": "zài",
    "学": "xué",
    "习": "xí",
    "这": "zhè",
    "个": "ge",
    "词": "cí",
    "你": "nǐ",
    "好": "hǎo",
    "谢": "xiè",
    "再": "zài",
    "见": "jiàn",
    "中": "zhōng",
    "文": "wén",
    "汉": "hàn",
    "语": "yǔ",
    "普": "pǔ",
    "通": "tōng",
    "话": "huà",
    "朋": "péng",
    "友": "yǒu",
    "老": "lǎo",
    "师": "shī",
    "生": "shēng",
    "校": "xiào",
    "国": "guó",
    "人": "rén",
    "越": "yuè",
    "南": "nán",
    "英": "yīng",
    "法": "fǎ",
    "德": "dé",
    "日": "rì",
    "韩": "hán",
    "西": "xī",
    "班": "bān",
    "牙": "yá",
    "俄": "é",
    "泰": "tài",
    "对": "duì",
    "错": "cuò",
    "今": "jīn",
    "明": "míng",
    "昨": "zuó",
    "天": "tiān",
    "工": "gōng",
    "作": "zuò",
    "旅": "lǚ",
    "游": "yóu",
    "运": "yùn",
    "动": "dòng",
    "环": "huán",
    "境": "jìng",
    "认": "rèn",
    "真": "zhēn",
    "经": "jīng",
    "验": "yàn",
    "解": "jiě",
    "决": "jué",
    "沟": "gōu",
    "效": "xiào",
    "率": "lǜ",
    "贯": "guàn",
    "彻": "chè",
    "潜": "qián",
    "力": "lì",
    "土": "tǔ",
}


class DataImporter:
    REQUIRED_HINT = "Columns: hanzi, pinyin, meaning_vi, example_cn, example_vi, hsk_level"

    def load(self, path: str) -> list[dict]:
        file_path = Path(path)
        suffix = file_path.suffix.lower()
        if suffix == ".csv":
            frame = pd.read_csv(file_path)
            return self._with_missing_examples(frame.fillna("").to_dict("records"))
        if suffix in {".xlsx", ".xls"}:
            frame = pd.read_excel(file_path)
            return self._with_missing_examples(frame.fillna("").to_dict("records"))
        if suffix == ".json":
            data = json.loads(file_path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                data = data.get("words", [])
            if not isinstance(data, list):
                raise ValueError("JSON must be a list or an object with a words list.")
            return self._with_missing_examples(data)
        raise ValueError(f"Unsupported file type. {self.REQUIRED_HINT}")

    def _with_missing_examples(self, rows: list[dict]) -> list[dict]:
        normalized = []
        for row in rows:
            item = dict(row)
            hanzi = str(item.get("hanzi", "") or "").strip()
            pinyin = str(item.get("pinyin", "") or "").strip()
            meaning_vi = str(item.get("meaning_vi", "") or "").strip()
            example_cn = str(item.get("example_cn", "") or "").strip()

            if hanzi and not pinyin:
                pinyin = self._infer_pinyin(hanzi)
                item["pinyin"] = pinyin
            if hanzi and not meaning_vi:
                meaning_vi = self._lookup_meaning_vi(hanzi)
                item["meaning_vi"] = meaning_vi

            if hanzi and not example_cn:
                item["example_cn"] = f"我正在学习“{hanzi}”这个词。"
                example_cn = item["example_cn"]
            if example_cn and not str(item.get("example_pinyin", "") or "").strip():
                item["example_pinyin"] = self._infer_pinyin(example_cn)
            if example_cn and meaning_vi and not str(item.get("example_vi", "") or "").strip():
                item["example_vi"] = self._lookup_example_vi(example_cn, hanzi, meaning_vi)
            normalized.append(item)
        return normalized

    def _infer_pinyin(self, text: str) -> str:
        if lazy_pinyin and Style:
            return " ".join(lazy_pinyin(text, style=Style.TONE, neutral_tone_with_five=False))
        tokens = self._segment_known_words(text, PINYIN_WORDS)
        parts = []
        for token in tokens:
            if token in PINYIN_WORDS:
                parts.append(PINYIN_WORDS[token])
            elif token in PINYIN_CHARS:
                parts.append(PINYIN_CHARS[token])
            elif not self._contains_hanzi(token):
                parts.append(token)
        return " ".join(part for part in parts if part).replace("  ", " ").strip()

    def _lookup_meaning_vi(self, text: str) -> str:
        if text in WORD_TRANSLATIONS:
            return WORD_TRANSLATIONS[text]

        online = self._translate_online(text)
        if online:
            return online

        return f"chưa có nghĩa: {text}"

    def _lookup_example_vi(self, example_cn: str, hanzi: str, meaning_vi: str) -> str:
        if hanzi and f"“{hanzi}”" in example_cn:
            return f'Tôi đang học từ "{meaning_vi}".'
        return f"Ví dụ với nghĩa: {meaning_vi}." if meaning_vi else ""

    @lru_cache(maxsize=2048)
    def _translate_online(self, text: str) -> str:
        for url in self._translation_urls(text):
            try:
                request = Request(
                    url,
                    headers={
                        "User-Agent": "Mozilla/5.0",
                        "Accept": "application/json,text/plain,*/*",
                        "Referer": "https://hanzii.net/?hl=vi",
                    },
                )
                with urlopen(request, timeout=6) as response:
                    data = json.loads(response.read().decode("utf-8"))
                result = self._extract_translation(data)
                if result:
                    return result
            except Exception:
                continue
        return ""

    def _translation_urls(self, text: str) -> list[str]:
        encoded = quote(text)
        return [
            f"https://api.hanzii.net/api/dictionaries/zhvi/search?keyword={encoded}&type=word",
            f"https://api.hanzii.net/api/dictionaries/search?keyword={encoded}&dict=zhvi&type=word",
            f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=zh-CN&tl=vi&dt=t&q={encoded}",
        ]

    def _extract_translation(self, data) -> str:
        if isinstance(data, list):
            if data and isinstance(data[0], list):
                parts = [item[0] for item in data[0] if isinstance(item, list) and item and isinstance(item[0], str)]
                return " ".join(parts).strip()
            return ""

        candidates = []
        self._collect_translation_fields(data, candidates)
        for value in candidates:
            cleaned = self._clean_translation(value)
            if cleaned:
                return cleaned
        return ""

    def _collect_translation_fields(self, value, candidates: list[str]) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                key_lower = str(key).lower()
                if key_lower in {"meaning", "mean", "means", "content", "definition", "translate", "translation", "vi", "vietnamese"}:
                    if isinstance(item, str):
                        candidates.append(item)
                    else:
                        self._collect_translation_fields(item, candidates)
                elif isinstance(item, (dict, list)):
                    self._collect_translation_fields(item, candidates)
        elif isinstance(value, list):
            for item in value:
                self._collect_translation_fields(item, candidates)

    def _clean_translation(self, value: str) -> str:
        text = " ".join(value.replace("<br>", "; ").replace("\n", "; ").split())
        if not text or self._contains_hanzi(text):
            return ""
        for separator in [";", ",", "；"]:
            if separator in text:
                text = text.split(separator, 1)[0].strip()
        return text[:120].strip(" .;:-")

    def _contains_hanzi(self, text: str) -> bool:
        return any("\u4e00" <= char <= "\u9fff" for char in text)

    def _segment_known_words(self, text: str, dictionary: dict[str, str]) -> list[str]:
        tokens = []
        keys = sorted(dictionary, key=len, reverse=True)
        index = 0
        while index < len(text):
            match = next((key for key in keys if text.startswith(key, index)), None)
            if match:
                tokens.append(match)
                index += len(match)
            else:
                tokens.append(text[index])
                index += 1
        return tokens
