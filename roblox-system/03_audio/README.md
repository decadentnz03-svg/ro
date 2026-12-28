# Nhịp dựng = giọng nói
Người dùng duyệt lời và giọng trước. File ghi âm: `03_audio/narration.mp3` (không commit).
Cài `ffmpeg` và `pip install faster-whisper numpy`; lần đầu model Whisper small cần tải từ nguồn chính thức. Nếu bị chặn thì dừng ở bước này và xin người dùng hướng dẫn.
`python 03_audio/align_words.py 03_audio/narration.mp3 --script 02_script/script_v1.md --model small --language vi`
Không đặt API key trong Git. Eleven v3 nếu được user chọn: stability 0.5, similarity 0.8, style 0.3–0.4, speed 1.05; chọn giọng người kể trẻ em **hợp pháp**. Không tự sử dụng giọng hoặc nhạc của người khác.
Bộ test dùng fixture transcript có timestamp tự khai, không phải file giọng thật hay ASR thật. Chờ user chốt kịch bản/giọng.
