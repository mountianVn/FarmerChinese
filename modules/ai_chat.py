class LocalChineseTutor:
    def reply(self, message: str, level: str) -> str:
        text = message.strip()
        if not text:
            return "Hãy viết một câu tiếng Trung hoặc câu hỏi luyện tập."

        tips = {
            "Beginner": "Mẫu đơn giản: Chủ ngữ + động từ + tân ngữ. Ví dụ: 我学习中文。",
            "Intermediate": "Hãy chú ý trật tự thời gian/địa điểm trước động từ, ví dụ: 我今天在家学习中文。",
            "Advanced": "Thử dùng liên từ như 虽然...但是... hoặc 不但...而且... để câu tự nhiên hơn.",
        }
        if any("\u4e00" <= ch <= "\u9fff" for ch in text):
            return f"Bạn viết: {text}\nGợi ý sửa: câu ổn để luyện. {tips.get(level, tips['Beginner'])}"
        return f"Bản dịch gợi ý: {self._rough_translate(text)}\n{tips.get(level, tips['Beginner'])}"

    def _rough_translate(self, text: str) -> str:
        lower = text.lower()
        pairs = {
            "hello": "你好",
            "thank": "谢谢",
            "study": "学习",
            "i": "我",
            "you": "你",
            "chinese": "中文",
            "friend": "朋友",
        }
        words = [value for key, value in pairs.items() if key in lower]
        return "".join(words) if words else "请用中文再说一遍。"
