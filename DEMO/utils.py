import os
from fpdf import FPDF
import pandas as pd

def save_text_to_pdf(text, output_path):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    for line in text.split('\n'):
        # Chuyển sang latin-1, thay thế ký tự không hợp lệ bằng '?'
        safe_line = line.encode('latin-1', 'replace').decode('latin-1')
        pdf.cell(0, 10, safe_line, ln=True)
    pdf.output(output_path)

def save_text_to_xlsx(text, output_path):
    lines = [line for line in text.split('\n') if line.strip()]
    df = pd.DataFrame({'Text': lines})
    df.to_excel(output_path, index=False)
