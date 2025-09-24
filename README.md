1. Giới thiệu
Invoice Extractor App là ứng dụng demo viết bằng Flask cho phép người dùng tải ảnh hóa đơn/chứng từ lên, thực hiện OCR và áp dụng logic trích xuất để lấy các trường quan trọng (ví dụ: mã hóa đơn, ngày, tổng tiền, thuế, tên nhà cung cấp...). Ứng dụng kết hợp Tesseract OCR cho việc nhận dạng ký tự và các bước xử lý ảnh + quy tắc (hoặc mô hình ML) để trích xuất thông tin có cấu trúc.

Mục tiêu:

Minh họa pipeline OCR cơ bản cho hoá đơn.
Dễ cài đặt, dễ mở rộng.
Cung cấp nơi để thử nghiệm các thuật toán tiền xử lý và trích xuất.
2. Yêu cầu hệ thống
Python 3.8+ (khuyến nghị 3.10+)
pip
Tesseract OCR (chạy trên hệ điều hành của bạn)
Thư viện Python (xem requirements.txt)
Phần cứng:

Máy phát triển bình thường có thể chạy được. Để xử lý hàng loạt hoặc mô hình ML nặng, máy có GPU/CPU mạnh hơn sẽ tốt hơn.
3. Cài đặt nhanh
Clone repo:

git clone <repo-url>
cd invoice-extractor-app
Tạo môi trường ảo (khuyến nghị):

python -m venv venv
source venv/bin/activate   # macOS / Linux
venv\Scripts\activate    # Windows
Cài đặt các thư viện Python:

pip install -r requirements.txt
Cài đặt Tesseract OCR (chi tiết ở phần 4)

4. Cấu hình Tesseract
Tải Tesseract từ trang chính thức: https://github.com/tesseract-ocr/tesseract
Cài đặt theo hướng dẫn dành cho hệ điều hành của bạn.
Windows: sau khi cài, thêm đường dẫn C:\Program Files\Tesseract-OCR (hoặc nơi bạn cài) vào biến môi trường PATH.
macOS: có thể cài qua Homebrew: brew install tesseract.
Linux (Ubuntu): sudo apt-get install tesseract-ocr.
Trong mã Python, bạn có thể chỉ định đường dẫn thủ công nếu không có trong PATH:

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
Ngoài ra, nếu cần nhận dạng ngôn ngữ khác (ví dụ tiếng Việt), hãy cài gói ngôn ngữ phù hợp (ví dụ tessdata cho tiếng việt):

# Ubuntu example
sudo apt-get install tesseract-ocr-vie
Và gọi khi OCR:

text = pytesseract.image_to_string(img, lang='vie')
5. Cấu trúc thư mục
- app/
  - __init__.py        # Khởi tạo Flask app
  - routes.py          # Định nghĩa route (upload, xem kết quả...)
  - utils/
    - image_processing.py  # Hàm tiền xử lý ảnh, resize, threshold, deskew...
    - ocr.py               # Wrapper gọi pytesseract, map kết quả
    - extractor.py         # Logic trích xuất các trường (regex, key-value, layout)
  - templates/
    - index.html        # Giao diện upload và hiển thị kết quả
    - result.html       # Hiển thị kết quả chi tiết
- requirements.txt
- README.md
- static/              # (nếu có) css, js, các file tĩnh
6. Mô tả chi tiết các thành phần
app/__init__.py
Tạo và cấu hình Flask app, khởi tạo các biến môi trường, logging, cấu hình upload folder.
app/routes.py
Route chính:

GET / : trang upload
POST /upload : nhận file ảnh, lưu tạm, gọi pipeline xử lý, trả về kết quả
GET /result/<id> : xem kết quả đã xử lý
Xử lý file upload: kiểm tra định dạng (jpg, png, jpeg, pdf), kích thước tối đa.

app/utils/image_processing.py
Chứa các hàm tiền xử lý ảnh để nâng cao chất lượng OCR:

load_image(path) : đọc ảnh (OpenCV / PIL)
to_grayscale(img)
deskew(img) : hiệu chỉnh nghiêng
binarize(img, method='adaptive')
denoise(img) : lọc nhiễu
resize_with_aspect(img, max_dim=2000) : nhân kích thước để OCR tốt hơn
sharpen(img)
Gợi ý: tổ chức pipeline tiền xử lý thành các bước có thể bật/tắt bằng tham số để thử nghiệm.

app/utils/ocr.py
Wrapper gọi pytesseract.image_to_string hoặc image_to_data để thu thập text và bounding boxes.
Tùy chọn: lang, config (ví dụ --psm), trả về cả raw_text và structured_data.
Ví dụ image_to_data trả về dataframe với cột left, top, width, height, text, conf — hữu ích khi làm map key-value theo tọa độ.

app/utils/extractor.py
Logic trích xuất các trường:

Dùng kết hợp regex (ví dụ pattern cho mã hóa đơn, tổng tiền, ngày), từ khoá ("Tổng cộng", "Total"), và mapping vị trí (gần top-right, bottom...) project-specific.

Cách tiếp cận phổ biến:

Lấy toàn bộ văn bản OCR.
Chuẩn hoá (loại bỏ ký tự đặc biệt, chuyển chữ thường/hoa phù hợp).
Tìm theo từ khoá để lấy giá trị liền kề hoặc trong cùng dòng.
Nếu có bounding boxes, tìm cặp key-value dựa trên khoảng cách giữa boxes.
Áp dụng các rule kiểm tra (validate date format, parse tiền bằng regex, loại bỏ giá trị không hợp lệ).
Trả về JSON với các trường: invoice_number, date, vendor, total, tax, currency, line_items[].

7. Chạy ứng dụng
Đặt biến môi trường (Windows):
set FLASK_APP=app
set FLASK_ENV=development   # tuỳ chọn
flask run
macOS / Linux:

export FLASK_APP=app
export FLASK_ENV=development
flask run
Mặc định ứng dụng chạy ở http://127.0.0.1:5000.
Truy cập trang, upload ảnh và xem kết quả. 
