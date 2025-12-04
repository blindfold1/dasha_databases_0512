#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Скрипт для чтения PDF файлов с лабораторными работами"""

import sys
import os

def read_pdf_simple(pdf_path):
    """Попытка прочитать PDF простыми методами"""
    try:
        import PyPDF2
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
    except ImportError:
        try:
            import pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                text = ""
                for page in pdf.pages:
                    text += page.extract_text() + "\n"
                return text
        except ImportError:
            return None
    except Exception as e:
        return f"Error: {e}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python read_pdf.py <pdf_file>")
        sys.exit(1)
    
    pdf_file = sys.argv[1]
    if not os.path.exists(pdf_file):
        print(f"File not found: {pdf_file}")
        sys.exit(1)
    
    text = read_pdf_simple(pdf_file)
    if text:
        print(text)
    else:
        print("PDF libraries not available. Install PyPDF2 or pdfplumber:")
        print("pip install PyPDF2")
        print("or")
        print("pip install pdfplumber")


