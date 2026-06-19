# Chinese Desktop

Ứng dụng học tiếng Trung chạy desktop bằng Python, PySide6 và SQLite.

## Tính năng

- Dashboard: tổng từ đã học, từ hôm nay, streak, XP level, biểu đồ HSK.
- Học từ vựng: chữ Hán, pinyin, nghĩa tiếng Việt, ví dụ, TTS, đánh dấu nhớ/chưa nhớ/yêu thích.
- Flashcard: random từ, lật thẻ animation, auto next, phím tắt `Space`, `Right`, `S`.
- Luyện nghe: phát câu tiếng Trung và chấm độ giống nội dung nhập.
- Quiz: chọn đáp án, nối từ dạng lựa chọn, điền từ, sắp xếp câu, random.
- HSK1-HSK6 với dữ liệu mẫu tự seed vào SQLite.
- AI Chat offline: luyện hội thoại, sửa gợi ý cơ bản theo level.
- Import CSV, Excel, JSON.
- Cài đặt: dark mode, font, tốc độ TTS, backup database, export JSON, xóa toàn bộ từ đã import.
- Bonus scaffold: OCR/cloud/AI dịch có điểm mở rộng trong UI.

## Cài đặt

Yêu cầu Python 3.10 trở lên.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Nếu `.venv\Scripts\python.exe` báo lỗi trỏ tới Python gốc không còn tồn tại, hãy xóa thư mục `.venv` rồi tạo lại theo các lệnh trên.

## Chạy app

```bash
python main.py
```

Database sẽ tự tạo tại `database/chinese_learning.db` nếu chưa tồn tại.

## Format import dữ liệu

CSV/Excel/JSON nên có các cột:

```text
hsk_level, hanzi, pinyin, meaning_vi, example_cn, example_vi, audio_path
```

File mẫu nằm ở `data/sample_vocabulary.json`.

## Ghi chú TTS

App dùng `pyttsx3`, phụ thuộc voice cài trong hệ điều hành. Nếu máy chưa có giọng Trung, hãy cài thêm Chinese language/voice trong Windows Settings để phát âm chuẩn hơn.
