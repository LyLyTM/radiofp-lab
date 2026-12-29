# radiofp-lab

Mô hình đồ chơi số học chính xác (exact `Fraction`, thư viện chuẩn
Python thuần) quanh các con số headline của bài báo DC offset trong
nhận dạng vân tay tần số vô tuyến (RFFI) — vân tay "không giả được"
thực ra rẻ tới mức nào.

## Nguồn

Chỉ đọc abstract của arXiv:2612.40416, *Is Your Radio Fingerprint
Just a DC Offset? Then You Can Move It* (Gabriele Oligeri, Ingrid
Huso, Savio Sciancalepore; nộp 24/12/2026):

- **12 SDR cùng model**: chỉ đo DC offset từ **một frame 2,8 ms** đã
  nhận dạng máy phát với accuracy trung vị **0,9915**.
- Tiêm bias hằng số khoảng **1,1% thang DAC đầy** vào mẫu phát là
  dời DC offset của mình lên đúng offset của máy khác, không tốn
  chi phí truyền thông, cả qua cáp lẫn qua không khí.
- **16/18** classifier RFFI tái triển khai từ văn liệu không còn
  nhận dạng được sau khi offset bị dời (11 trong số đó bài báo gốc
  không hề nhắc DC offset), cả trên radio của nhóm lẫn dataset
  công khai dùng radio khác.
- Tấn công mất tác dụng khi hệ thống loại DC offset khỏi mỗi frame,
  nhưng đa số classifier giảm accuracy.

Lab này **không** tái lập đo đạc, classifier hay số đo của bài báo.
Mọi thứ ngoài các số trên là hình thức hoá đồ chơi tự dựng.

## Phát hiện chính (kiểm chứng bằng test + benchmark)

- **0,9915 trên 12 máy là gần như trọn vẹn:** đoán mò 1/12 ≈ 8,33%,
  lift **×11,898**, đóng **99,07%** khoảng đoán-mò→hoàn-hảo, tương
  đương **3,585 bit** danh tính — một hằng số phức duy nhất mang
  gần hết danh tính. Census: cùng accuracy đó ở 96 máy vẫn đóng
  99,14% headroom (6,58 bit).
- **Bias 1,1% rẻ tới mức nào:** công suất bias chỉ **121/1.000.000**
  thang đầy, tức **−39,17 dB**; co tín hiệu lại 1−1,1% để tránh cắt
  ngọn chỉ mất **0,096 dB** headroom. Census: bias 5% vẫn chỉ
  −26,02 dB công suất và 0,446 dB headroom — "không tốn chi phí
  truyền thông" là hệ quả số học, không phải may mắn thực nghiệm.
- **Nhưng 1,1% không hề nhỏ trên thang DAC:** bằng **45,06 LSB** ở
  DAC 12-bit, **720,90 LSB** ở 16-bit, và vẫn **2,82 LSB** ở 8-bit.
  Kẻ tấn công có độ phân giải thừa để đặt offset chính xác hơn
  nhiều so với khoảng cách giữa các máy.
- **Hình học mạo danh:** nếu offset các máy nằm trong đĩa bán kính
  1,1% FS (đồ chơi), khoảng cách cặp trung bình **0,996% FS**, tối
  đa 2,2% FS — đúng cỡ bias bài báo báo cáo. Dời offset là phép
  cộng vector đơn giản `target − own`, không cần biết classifier.
- **Độ tách hàm ý:** mô hình đồ chơi lỗi = 11·Q(d/2σ) cho accuracy
  0,9915 khi các offset cách nhau **d ≈ 6,33σ** trong mặt phẳng DC.
  Census d/σ = 2/3/4/5/6/7 cho accuracy
  0/0,265/0,750/0,932/0,985/0,997 — accuracy sụp rất nhanh khi độ
  tách dưới ~5σ, nên headline 0,9915 nói các máy cùng model vẫn
  tách nhau hơn 6σ nhiễu ước lượng DC.
- **Frame 2,8 ms đã thừa mẫu:** ở 1 MHz có 2.800 mẫu, σ ước lượng
  DC = σ/√N ≈ 0,0189σ; ở 20 MHz là 56.000 mẫu, 0,00423σ. Loại DC
  offset khỏi frame chỉ xoá **1/N chiều** (3,57e-4 ở 2.800 mẫu) —
  vậy mà đa số classifier giảm accuracy: phần thông tin danh tính
  tập trung gần như toàn bộ vào đúng một chiều đó.
- **16/18 = 8/9 ≈ 88,89%** classifier sụp, khoảng Wilson 95%
  **[0,672; 0,969]**; **11/16 = 68,75%** số sụp chưa từng nhắc DC
  offset, tức **11/18 = 61,11%** toàn bộ mẫu mù về đặc trưng mà
  mình phụ thuộc. Chỉ 2 classifier sống sót.
- **Phụ thuộc một phần vẫn thua:** đồ chơi trộn trọng số DC w trong
  tranh cặp: accuracy sau khi dời = (1−w)/2 — w=1/2 còn 0,25,
  w=3/4 còn 0,125, w=9/10 còn 0,05. Không cần phụ thuộc hoàn toàn
  vào DC mới bị mạo danh; chỉ cần DC là tiếng nói lớn nhất.

## Chạy

```bash
python3 -m unittest discover -s tests -v   # 22 test
python3 benchmarks/bench.py                # 9 bảng số
```

## English summary

Exact-arithmetic toy models around arXiv:2612.40416 (abstract only):
DC offset alone identifies 12 same-model SDRs at 0.9915 median
accuracy from one 2.8 ms frame (99.07% of the chance-to-perfect
gap, 3.585 identity bits), a ~1.1% full-scale bias (−39.17 dB
power, 0.096 dB headroom cost, yet 45 LSB on a 12-bit DAC) moves
the offset onto another radio, and 16/18 reimplemented RFFI
classifiers collapse (11/16 never mentioned DC offset). Implied
DC-plane separation ≈ 6.33σ; removing the offset deletes only 1/N
dimensions yet costs most classifiers their accuracy.

## Giấy phép

MIT — xem `LICENSE`.
