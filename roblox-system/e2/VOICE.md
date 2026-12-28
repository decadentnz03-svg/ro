# Giọng và mốc thoại
**Bản cố định dùng cho Actions:** `python3 e2/unpack.py` ghép file Ogg Opus đã kiểm SHA-256 (`57220d28da73b730c7133b5afdece067267da9819fc3f6b81c3cb8324fa8c433`). Đây là voice tổng hợp riêng của tập, không phải âm thanh từ clip của người dùng. Tạo lại riêng từng câu có thể tạo thời lượng/hơi khác vì mô hình có nhiễu ngẫu nhiên; nếu đổi giọng phải tính lại toàn bộ cue, không dùng clock cũ.

Bản đã dùng: Piper TTS `1.9.2`, ONNX `1.24.0` (cần để lấy phoneme alignments thực), ONNX Runtime `1.32.0`, NumPy `2.5.5`. Model: [vi_VN-vais1000-medium](https://huggingface.co/rhasspy/piper-voices/tree/main/vi/vi_VN/vais1000/medium); weights SHA `0567643f67b8329a46b3f0b549befc58e1e7e21ef558677768068d23a41d8471`, model config SHA `19240ab1eb13e5eb9c7dd00f9d1de5db08ff88d591c5008cbd24f1a25f51e13a`. Xem model card/dataset credit tại EP02.md. Không chứa model weights trong repo.
Từ thư mục `roblox-system`, nếu muốn dựng phiên âm GIỌNG MỚI:
```
python -m venv .venv-voice
. .venv-voice/bin/activate
python -m pip install 'piper-tts==1.9.2' 'onnx==1.24.0' 'onnxruntime==1.32.0' 'numpy==2.5.5'
python e2/synthesize_aligned.py --model /duong-dan/vi_VN-vais1000-medium.onnx --script 02_script/episodes/02-canh-cua-nho-duong.md --out /tmp/canh-cua-voice
python e2/clock.py /tmp/canh-cua-voice
```
Mỗi câu có offset PCM, mỗi tiếng có thời điểm từ phoneme-model. Resolver phải khớp 747/747 tiếng của bản đã lưu. Thử lại từ bản lưu: `python3 e2/clock.py e2/cue`. Place 1: câu L002, 4.36798–10.28907 giây trên voice đầy đủ; 142 frame 24fps. **Không phải ASR đoán timing**, không chia đều theo số từ. Full BGM không có, SFX thêm sau khi có ý kiến; không dùng tài sản âm nhạc bên ngoài.
