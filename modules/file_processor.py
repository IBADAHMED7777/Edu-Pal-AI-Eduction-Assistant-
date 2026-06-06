"""
File Processor Module
Handles extraction of text from various file formats
"""

import os
from PIL import Image
import pytesseract
from pdf2image import convert_from_path
import PyPDF2
from pptx import Presentation
from docx import Document

class FileProcessor:
    def __init__(self):
        # Configure pytesseract path if needed (Windows)
        # Uncomment and modify if tesseract is not in PATH
        # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        print("FileProcessor initialized")
    
    def process_file(self, filepath):
        """Process file based on extension and extract text"""
        print(f"Processing file: {filepath}")
        
        if not os.path.exists(filepath):
            print(f"ERROR: File not found: {filepath}")
            return None
            
        ext = os.path.splitext(filepath)[1].lower()
        print(f"File extension: {ext}")
        
        try:
            if ext == '.pdf':
                text = self.extract_from_pdf(filepath)
            elif ext in ['.ppt', '.pptx']:
                text = self.extract_from_ppt(filepath)
            elif ext in ['.doc', '.docx']:
                text = self.extract_from_docx(filepath)
            elif ext in ['.jpg', '.jpeg', '.png']:
                text = self.extract_from_image(filepath)
            elif ext == '.txt':
                text = self.extract_from_txt(filepath)
            else:
                print(f"ERROR: Unsupported file type: {ext}")
                return None
            
            if text:
                print(f"Successfully extracted {len(text)} characters")
            else:
                print("WARNING: No text extracted from file")
                
            return text
            
        except Exception as e:
            print(f"ERROR processing file: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def extract_from_pdf(self, filepath):
        """Extract text from PDF"""
        text = ""
        
        try:
            print("Attempting PDF text extraction...")
            # Try text extraction first
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                num_pages = len(pdf_reader.pages)
                print(f"PDF has {num_pages} pages")
                
                for i, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    text += page_text + "\n"
                    print(f"Extracted from page {i+1}: {len(page_text)} chars")
            
            # If no text found, try OCR
            if not text.strip():
                print("No text found, attempting OCR...")
                images = convert_from_path(filepath)
                for i, img in enumerate(images):
                    ocr_text = pytesseract.image_to_string(img)
                    text += ocr_text + "\n"
                    print(f"OCR from page {i+1}: {len(ocr_text)} chars")
        
        except Exception as e:
            print(f"Error extracting from PDF: {e}")
            import traceback
            traceback.print_exc()
            return None
        
        return text.strip()
    
    def extract_from_ppt(self, filepath):
        """Extract text from PowerPoint"""
        text = ""
        
        try:
            print("Extracting from PowerPoint...")
            prs = Presentation(filepath)
            num_slides = len(prs.slides)
            print(f"PowerPoint has {num_slides} slides")
            
            for i, slide in enumerate(prs.slides):
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text += shape.text + "\n"
                print(f"Extracted from slide {i+1}")
                
        except Exception as e:
            print(f"Error extracting from PPT: {e}")
            import traceback
            traceback.print_exc()
            return None
        
        return text.strip()
    
    def extract_from_docx(self, filepath):
        """Extract text from Word document"""
        text = ""
        
        try:
            print("Extracting from Word document...")
            doc = Document(filepath)
            num_paragraphs = len(doc.paragraphs)
            print(f"Document has {num_paragraphs} paragraphs")
            
            for i, para in enumerate(doc.paragraphs):
                text += para.text + "\n"
                
        except Exception as e:
            print(f"Error extracting from DOCX: {e}")
            import traceback
            traceback.print_exc()
            return None
        
        return text.strip()
    
    def extract_from_image(self, filepath):
        """Extract text from image using OCR"""
        try:
            print("Extracting text from image using OCR...")
            img = Image.open(filepath)
            print(f"Image size: {img.size}")
            text = pytesseract.image_to_string(img)
            print(f"OCR extracted: {len(text)} characters")
            return text.strip()
        except Exception as e:
            print(f"Error extracting from image: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def extract_from_txt(self, filepath):
        """Extract text from text file"""
        try:
            print("Reading text file...")
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                text = file.read().strip()
                print(f"Read {len(text)} characters from text file")
                return text
        except Exception as e:
            print(f"Error reading text file: {e}")
            import traceback
            traceback.print_exc()
            return None