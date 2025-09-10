from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
import pytesseract
from PIL import Image
import easyocr
import os
from flask import render_template, send_file
from utils import save_text_to_pdf, save_text_to_xlsx

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# OCR bằng pytesseract

def ocr_pytesseract(image_path):
    text = pytesseract.image_to_string(Image.open(image_path), lang='vie')
    return text

# OCR bằng easyocr
reader = easyocr.Reader(['vi', 'en'])
def ocr_easyocr(image_path):
    result = reader.readtext(image_path, detail=0)
    return '\n'.join(result)

@app.route('/extract', methods=['POST'])
def extract_contract_text():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)

    # Chọn phương pháp OCR (pytesseract hoặc easyocr)
    method = request.form.get('method', 'pytesseract')
    if method == 'easyocr':
        text = ocr_easyocr(file_path)
    else:
        text = ocr_pytesseract(file_path)

    # Lưu kết quả thành PDF và XLSX
    pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], filename + '.pdf')
    xlsx_path = os.path.join(app.config['UPLOAD_FOLDER'], filename + '.xlsx')
    save_text_to_pdf(text, pdf_path)
    save_text_to_xlsx(text, xlsx_path)

    # Trả về đường dẫn tải file
    return jsonify({
        'text': text,
        'pdf_url': f'/download/pdf/{filename}.pdf',
        'xlsx_url': f'/download/xlsx/{filename}.xlsx'
    })
@app.route('/download/pdf/<filename>')
def download_pdf(filename):
    pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    return send_file(pdf_path, as_attachment=True)

@app.route('/download/xlsx/<filename>')
def download_xlsx(filename):
    xlsx_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    return send_file(xlsx_path, as_attachment=True)

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
