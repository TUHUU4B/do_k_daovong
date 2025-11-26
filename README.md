# Độ chặt đất hiện trường – TCVN 12791:2020 (Dao đai)

Ứng dụng Streamlit hỗ trợ kỹ sư hiện trường xác định khối lượng thể tích tự nhiên/khô của đất theo phương pháp dao đai trong tiêu chuẩn **TCVN 12791:2020**. Phiên bản này được tinh chỉnh từ giao diện AASHTO T191 cũ để tập trung vào quy trình lấy mẫu nguyên dạng bằng dao đai:

- Khai báo thể tích dao đai bằng cách nhập giá trị đã hiệu chuẩn hoặc tính tự động từ đường kính/chiều cao đo được.
- Xác định độ ẩm bằng cách nhập trực tiếp hoặc tính từ số liệu sấy (có khai báo khối lượng hộp).
- Nhập nhanh các khối lượng đo tại hiện trường (dao đai rỗng, dao đai + đất ướt).
- Tự động tính khối lượng thể tích tự nhiên γ, khối lượng thể tích khô γd và hệ số độ chặt K = γd/γdmax.
- Trình bày bảng kết quả, thông số tham khảo và metric đánh giá ngay trên giao diện.

## Yêu cầu hệ thống

- Python 3.10+
- Các thư viện trong `requirements.txt`

## Cài đặt

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Chạy ứng dụng

```bash
streamlit run app.py
```

Ứng dụng sẽ mở trên trình duyệt tại địa chỉ `http://localhost:8501`.

## Cấu trúc dữ liệu chính

- `RingSampler`: mô tả dao đai và tính nhanh thể tích V.
- `compute_moisture_content()`: xử lý độ ẩm từ số liệu sấy hoặc nhập trực tiếp.
- `compute_ring_results()`: tính γ, γd theo tiêu chuẩn dao đai.

## Tùy biến

- Thay logo bằng cách cập nhật `logo.png` trong thư mục gốc.
- Điều chỉnh các giá trị mặc định (γdmax, kích thước dao đai, khối lượng mẫu) trực tiếp trong `app.py` cho phù hợp dự án.

## Góp ý

Liên hệ: **MR Tuấn – 0946 135 156** (Công ty Tứ Hữu).

