# 📄 SRN OCR Automation System

This project automates the processing of **Stock Return Note (SRN) PDF documents** using OCR and Excel-based validation.

It extracts key information from scanned PDFs, matches them with structured Excel records, and automatically renames and organizes files into appropriate folders for matched and unmatched cases.

---

## 🚀 Project Overview

Manual SRN processing is time-consuming and prone to human error.  
This tool was built to automate the workflow:

- Convert PDF documents into images
- Extract text using OCR (Tesseract)
- Clean and parse important fields using regex
- Match extracted data with Excel records
- Validate supplier names using fuzzy matching
- Automatically rename and sort files

---

## ⚙️ Features

### 📄 OCR Processing
- Converts PDF files into images using `pdf2image`
- Extracts text using `pytesseract`
- Applies image preprocessing using OpenCV for better accuracy

### 📊 Excel Integration
- Reads multiple Excel sheets using `pandas`
- Cleans and standardizes data (date, return ID, branch code)
- Filters unnecessary records

### 🔍 Data Extraction
Extracts key fields using regex:
- Supplier Name
- Return ID
- Date
- Amount
- Branch Code

### 🧠 Smart Matching
- Matches PDF data with Excel records using:
  - Return ID
  - Branch code
- Uses fuzzy matching (`rapidfuzz`) to validate supplier names

### 📁 File Automation
- Renames matched files using Excel-defined naming format
- Separates files into:
  - Matched folder
  - Not matched folder (for manual review)

### 📈 Progress Tracking
- Uses `tqdm` to show processing progress
- Tracks missing or failed extractions

---

## 🛠️ Tech Stack

- Python
- pandas
- OpenCV (cv2)
- pytesseract (OCR)
- pdf2image
- numpy
- rapidfuzz
- tqdm
- regex
- pathlib
- shutil

---
```text
## 📂 Project Workflow
Excel File
↓
Load & Clean Data (pandas)
↓
PDF Folder Selection
↓
Convert PDF → Images
↓
OCR Text Extraction
↓
Regex Data Parsing
↓
Match with Excel Data
↓
Fuzzy Validation (Supplier Name)
↓
Rename & Sort Files
↓
Output to Matched / Not Matched Folders
```
---

## 📁 Output Structure

- RESULT/
  - SRN RENAMED/
    - matched/
      - renamed files (validated SRNs)
    - not matched/
      - files requiring manual review

---

## ⚙️ Setup Instructions

### 1. Install dependencies
`pip install pandas opencv-python pytesseract pdf2image rapidfuzz tqdm numpy
### 2. Install system dependencies
Install Tesseract OCR
Install Poppler (required for PDF processing)

###
🔮 Future Improvements
📧 Email Automation
Send processed results automatically via email
Attach matched/unmatched reports
🧠 OCR Improvements
Improve preprocessing (noise reduction, threshold tuning)
Experiment with better OCR engines (EasyOCR / PaddleOCR)
Add confidence scoring for extracted fields

