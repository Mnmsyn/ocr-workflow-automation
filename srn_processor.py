import pandas as pd
from pathlib import Path
import cv2
import numpy as np
from pdf2image import convert_from_path
import pytesseract
import re
import shutil
from rapidfuzz import fuzz
from tqdm import tqdm

def read_excel():
    #reads excel
    sheets = pd.read_excel("Copy of 07.SRN Oct'25-NSKG(1).xlsx",sheet_name=["SRN BF", "SRN Current Month"], parse_dates=["Date"])
    df1 = sheets["SRN BF"]
    df2 = sheets["SRN Current Month"]
    #cleans excel columns of trailing/leading spaces and remove case sensitivity
    df1.columns = df1.columns.str.strip().str.lower()
    df2.columns = df2.columns.str.strip().str.lower()
    #concat
    data = pd.concat([df1,df2])
    
    #extract variable
    data["date"] = pd.to_datetime(data["date"], errors="coerce")
    data["return id"] = data["return id"].astype(str).str.replace(".0","").str.strip()
    data["area"] = data["area"].astype(str).str.zfill(3)
    data = data[data["srn copy"].astype(str).str.lower() != "yes"]
    key = data[["supplier name","area","return id","date","srn rename","srn copy"]]

    
    

    return key

    #error handling pending(invalid rows/na)


def selector(key):
    user_input = input("What would you like to do?\nPress 1 to run all pdf files\nPress 2 to run all pdf files in CM\nPress 3 to run all pdf in a folder path of choice\n")

    processed_counter = 0
    supplier_not_found = 0
    amount_not_found = 0
    print_date_not_found = 0
    branch_not_found = 0
    return_id_not_found = 0

    all_pdfs = (r"C:\Users\Yogan\coding\Function_1\2025\10\01")
    all_pdf = Path(all_pdfs)
    all_pdf_in_cfs = (r"C:\Users\Yogan\coding\Function_1\2025\10\03")
    all_pdf_in_cf = Path(all_pdf_in_cfs)

    if user_input == "1":
        folder_path = all_pdf
    elif user_input == "2":
        folder_path = all_pdf_in_cf

    else:
        folder_path = Path(input("Paste your folder path: "))
 
    try:
        pdfs = list(folder_path.rglob("*.pdf"))
    except FileNotFoundError:
        print("Folder or Server can't be accessed at the current moment, please try again later")
        return
    
    for pdf in tqdm(pdfs):
        try:
            for page in preprocess(pdf):
                processed = page

                result = cleaning_text(processed)
                processed_counter += 1
                if result is None:
                    continue

                validator, supplier_name, amount, print_date, branch, return_id = result
                #print(f"{validator}, {supplier_name}, {amount}, {print_date}, {branch}, {return_id}")


                if supplier_name == "Not Found":
                    supplier_not_found += 1
            
                if amount == "Not Found":
                    amount_not_found += 1  

                if print_date == "Not Found":
                    print_date_not_found += 1
        
                if branch == "Not Found":
                    branch_not_found += 1

                if return_id == "Not Found":
                    return_id_not_found += 1

                matches = match(key, return_id, branch, pdf, result, supplier_name)
                if matches is None:
                    continue
        except Exception as e:
            print(f"Error on {pdf.name}: {e}")
            continue
 
    
    print(">> supplier:",supplier_not_found)
    #print(">> amount:",amount_not_found)
    print(">> date:",print_date_not_found)
    print(">> branch:",branch_not_found)
    print(">> return id:", return_id_not_found)
    print(">> processed:", processed_counter)



            


def match(key, return_id, branch, pdf, result, supplier_name):
    
    score = 85
    matches = key[(key["return id"] == return_id) & (key["area"] == branch)] 
    sup_name = None
    status = None
    
    if not matches.empty:
        sup_name = matches.iloc[0]["supplier name"]
        fuzzy_match = fuzz.ratio(sup_name,supplier_name)
        if fuzzy_match < score:
            status = " - Manual Check"
        elif fuzzy_match >= score:
            status = ""



    renamer(key, matches, pdf, result, status)

    if not matches.empty:
        return matches


def renamer(key, matches, pdf, result, status):
    
    matched_folder = (r"C:\Users\Yogan\coding\Function_1\RESULT\SRN RENAMED\matched")
    not_matched_folder = (r"C:\Users\Yogan\coding\Function_1\RESULT\SRN RENAMED\not matched")



    if not matches.empty:
        
        from_excel = matches.iloc[0]["srn rename"]
        destination = Path(matched_folder) / f"{from_excel}{status}.pdf"
        shutil.copy(pdf, destination) 
        


    elif matches.empty:

        sup_name, date, branch, ret_id, amount = clean_filename(result[1]), clean_filename(result[3]), clean_filename(result[4]), clean_filename(result[5]), clean_filename(result[2])
        destination = Path(not_matched_folder) / f"{sup_name}, {date}, {branch}, {ret_id}, {amount}.pdf"
        shutil.copy(pdf, destination)
        


def preprocess(pdf):
    empty_list = []
    #changes pdf to pil image
    pdfimage = convert_from_path(pdf)
    for page in pdfimage:
        
        img_arrays = np.asarray(page)
        inverted_image = cv2.bitwise_not(img_arrays)
        grayscale = cv2.cvtColor(inverted_image, cv2.COLOR_BGR2GRAY)
        thresh, im_bw = cv2.threshold(grayscale, 210, 230, cv2.THRESH_OTSU)
        text = pytesseract.image_to_string(im_bw, config='--psm 4')
        cleaned_text = text.replace("'"," ")
        empty_list.append(cleaned_text)

    return(empty_list)
    
    
def clean_filename(text):
    for _ in r'\/:*?"<>|':
        text = str(text).replace(_, "-")
    return text.strip()

def cleaning_text(text):
       
    validator = re.search(r"Stock Return Note", text, re.MULTILINE)
    if not validator:
        return None  
    
    sup_name = re.search(r"(\w.+\w|\w[&(),\.\w]*?\w*?).+[Pp]ri[ntm].+",text, re.MULTILINE)
    sup_name = sup_name.group(1) if sup_name else "Not Found"

    amount = re.search(r"Grand Total:\s.+\S\d(\s\d.*\..*$)", text, re.MULTILINE)
    amount = amount.group(1) if amount else "Not Found"

    date = re.search(r"Date\s*.\s*(\d{2}-\d{2}-\d{4})", text, re.MULTILINE)
    date = date.group(1) if date else "Not Found"

    return_id = re.search(r"i[d]?\s*[:;=\-]+\s*(\d[\d,]*)", text, re.MULTILINE | re.IGNORECASE)
    return_id = return_id.group(1) if return_id else "Not Found"
    

    branch = {
        "QUILL CITY MALL":"001",
        "QUILLCITY MALL":"001",
        "PARAGON POINT SHOPPING COMPLEX":"002",
        "PARAGONPOINT SHOPPING COMPLEX":"002",
        "3 DAMANSARA":"003",
        "3DAMANSARA":"003",
        "3.DAMANSARA":"003",
        "BERJAYA TIMES SQUARE":"004",
        "BERJAYATIMES SQUARE":"004",
        "BE RJAYA TIMES SQUARE":"004",
        "BERJAYA TIMES: SQUARE":"004",
        "BERJAYA TIMES: SQUARE":"004",
        "THE SUMMIT SUBANG USJ":"005",
        "THESUMMIT SUBANG USJ":"005",
        "THE SUMMIT SUBANG US":"005",
        "AMCORP MALL":"006",
        "AMCORPMALL":"006",
        "THE RIVERCITY":"007",
        "THERIVERCITY":"007",
        "THE RIVERGITY":"007",
        "THE AMERIN MALL":"008",
        "THEAMERIN MALL": "008",
        "THE AMERINYMALL":"008",
        "1 SHAMERLIN MALL":"009",
        "SHAMERLIN MALL":"009",
        "1SHAMERLIN MALL":"009",
        "HAMERLIN MALL":"009",
        "I City":"010"
    }

    branch_code = "Not Found"
    for key, value in branch.items():
        if re.search(key, text, re.IGNORECASE):
            branch_code = value
            break
    

    return validator.group().lower(), sup_name, amount.strip(), date, branch_code, return_id.replace(",","").strip()


key = read_excel()
selector(key)



