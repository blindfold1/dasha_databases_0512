#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Скрипт для извлечения текста из PDF файлов"""

import sys
import os

def read_pdf(pdf_path):
    """Читает PDF файл и возвращает текст"""
    try:
        import PyPDF2
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ""
            for page_num, page in enumerate(reader.pages):
                text += f"\n--- Страница {page_num + 1} ---\n"
                text += page.extract_text() + "\n"
            return text
    except Exception as e:
        return f"Ошибка при чтении PDF: {e}"

if __name__ == "__main__":
    pdf_files = [
        "Лабораторная работа 1.pdf",
        "Лабораторная работа 2.pdf"
    ]
    
    for pdf_file in pdf_files:
        if os.path.exists(pdf_file):
            print(f"\n{'='*80}")
            print(f"ФАЙЛ: {pdf_file}")
            print(f"{'='*80}\n")
            text = read_pdf(pdf_file)
            print(text)
        else:
            print(f"Файл не найден: {pdf_file}")


