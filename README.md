# Trợ lý máy tính tiếng Việt

Ra lệnh bằng tiếng Việt để dọn tệp. Luôn **xem trước**, hỏi rồi mới làm, và **hoàn tác được**. Một tệp Python, không cần thư viện, không gửi gì lên mạng.

```bash
python tro_ly.py "phân loại thư mục" --thu-muc ~/Downloads
python tro_ly.py "hoàn tác" --thu-muc ~/Downloads
```

## Lệnh hiểu được

| Lệnh | Việc |
|---|---|
| `phân loại thư mục` | Chia tệp vào `anh`, `video`, `nhac`, `tai-lieu`, `nen`, `cai-dat`, `khac` |
| `sắp xếp theo tháng` | Chia theo tháng sửa tệp |
| `chuyển ảnh vào Du lịch` | Cũng được với video, nhạc, tài liệu, file nén, bộ cài |
| `xóa bộ cài cũ hơn 30 ngày` | Chuyển vào `.thung-rac`, không xóa hẳn |
| `xóa file .tmp` | Như trên |
| `bỏ dấu tên file` | Đổi tên không dấu, khoảng trắng thành gạch ngang |
| `hoàn tác` | Trả lại lệnh gần nhất, gọi nhiều lần để lùi tiếp |

## An toàn

- Không ghi đè: trùng tên thì thêm `(2)`.
- Chỉ đụng tệp nằm ngay trong thư mục bạn chọn, không đi vào thư mục con.
- Từ chối chạy trên gốc ổ đĩa và thư mục người dùng.
- Nhật ký `.tro-ly-nhat-ky.json` ghi trước mỗi lần chuyển.

## Chưa có, nói thẳng

- **Không điều khiển được ứng dụng**, chỉ làm việc với tệp.
- Hiểu lệnh theo mẫu câu cố định, chưa dùng mô hình AI. Nói khác mẫu là nó báo chưa hiểu.
- Chưa có giọng nói và giao diện cửa sổ.
- Hoàn tác không khôi phục được tệp bạn đã tự sửa, xóa hoặc dọn khỏi `.thung-rac` sau đó.

## Gần giống

[Windows-Use](https://github.com/CursorTouch/Windows-Use) điều khiển được cả giao diện Windows. Repo này đi hướng hẹp: ít việc hơn, nhưng đoán trước được và lùi lại được.

## Giấy phép

MIT
