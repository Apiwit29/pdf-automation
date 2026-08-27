#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import re
import sys
import pdfplumber
import pytesseract
import openpyxl

pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def load_zmd_database(excel_file):
    """
    โหลดข้อมูล ZMD และเลขบัตรจากไฟล์ Excel
    """
    zmd_dict = {}
    
    try:
        wb = openpyxl.load_workbook(excel_file)
        ws = wb.active
        
        for row in ws.iter_rows(min_row=1, values_only=True):
            zmd_code = row[0]
            id_card = row[7]
            
            if zmd_code and id_card:
                zmd_normalized = str(zmd_code).replace('-', '').replace(' ', '')
                id_str = str(int(id_card))
                zmd_dict[zmd_normalized] = id_str
        
        print("✅ โหลดข้อมูล Excel สำเร็จ: พบ {} รายการ ZMD".format(len(zmd_dict)))
        return zmd_dict
        
    except FileNotFoundError:
        print("❌ ไม่พบไฟล์ {}".format(excel_file))
        return {}
    except Exception as e:
        print("❌ เกิดข้อผิดพลาดในการโหลด Excel: {}".format(e))
        return {}

def extract_zmd_from_pdf(pdf_path):
    """
    ฟังก์ชันสแกนหาเลข ZMD จากไฟล์ PDF
    """
    zmd_code = None
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            total_pages = len(pdf.pages)
            if total_pages == 0:
                return None

            last_page = pdf.pages[-1]
            w = last_page.width
            h = last_page.height
            
            bbox = (w * 0.45, h * 0.50, w, h)
            cropped_page = last_page.crop(bbox)
            
            text_fallback = cropped_page.extract_text()
            if text_fallback:
                zmd_match = re.search(r'ZMD[- ]?(\d+)', text_fallback, re.IGNORECASE)
                if zmd_match:
                    zmd_code = "ZMD{}".format(zmd_match.group(1))

            if not zmd_code:
                try:
                    img = cropped_page.to_image(resolution=300).original
                    ocr_text = pytesseract.image_to_string(img, config='--psm 6')
                    zmd_match = re.search(r'ZMD[- ]?(\d+)', ocr_text, re.IGNORECASE)
                    if zmd_match:
                        zmd_code = "ZMD{}".format(zmd_match.group(1))
                except:
                    pass
    except:
        return None

    return zmd_code

def rename_all_pdfs_in_folder(folder_path, excel_file):
    """
    วนลูปเปลี่ยนชื่อไฟล์ PDF โดยใส่เลขบัตรจาก Excel
    """
    print("=" * 60)
    print("  ระบบเปลี่ยนชื่อไฟล์อัตโนมัติ (Lookup เลขบัตรจาก Excel)")
    print("=" * 60)
    
    zmd_database = load_zmd_database(excel_file)
    
    if not zmd_database:
        print("❌ ไม่สามารถโหลดข้อมูล Excel ได้")
        return
    
    files = [f for f in os.listdir(folder_path) if f.lower().endswith('.pdf')]
    
    if not files:
        print("❌ ไม่พบไฟล์ PDF ในโฟลเดอร์นี้")
        return

    success_count = 0
    fail_count = 0
    not_found_count = 0
    
    for filename in files:
        if filename.lower() in ['rename_zmd.py', 'run.bat', 'rename_zmd_v2.py']:
            continue
            
        old_file_path = os.path.join(folder_path, filename)
        
        print("\n📄 ไฟล์: {}".format(filename))
        
        try:
            zmd_code = extract_zmd_from_pdf(old_file_path)
            
            # ถ้าไม่พบจาก PDF ให้ถามผู้ใช้พิมพ์เอง
            if not zmd_code:
                print("⚠️  ไม่พบเลข ZMD ในไฟล์นี้")
                user_zmd = input("➡️  พิมพ์เลข ZMD (เช่น ZMD-45 หรือ ZMD45): ").strip()
                
                if not user_zmd:
                    print("⏭️  ข้ามไฟล์นี้")
                    fail_count += 1
                    continue
                
                # ทำให้ format สม่ำเสมอ
                zmd_code = "ZMD{}".format(re.sub(r'[^0-9]', '', user_zmd))
                if not zmd_code.startswith("ZMD"):
                    zmd_code = "ZMD{}".format(re.sub(r'[^0-9]', '', user_zmd))
            
            print("📌 ตรวจพบรหัส: {}".format(zmd_code))
            
            # Lookup เลขบัตรจาก Excel
            zmd_normalized = zmd_code.replace('-', '')
            user_id = zmd_database.get(zmd_normalized)
            
            if user_id:
                print("🔍 Lookup เลขบัตร: {}".format(user_id))
                new_filename = "{}_คำร้องขอออกหมายตั้ง_{}.pdf".format(zmd_code, user_id)
            else:
                print("⚠️  ⚠️  เลข {} ไม่พบในฐานข้อมูล Excel".format(zmd_code))
                print("     (จะเปลี่ยนชื่อโดยไม่มีเลขบัตร)")
                new_filename = "{}_คำร้องขอออกหมายตั้ง.pdf".format(zmd_code)
                not_found_count += 1
                
            new_file_path = os.path.join(folder_path, new_filename)
            
            # ป้องกันชื่อไฟล์ซ้ำ
            if os.path.exists(new_file_path) and old_file_path != new_file_path:
                base_name, ext = os.path.splitext(filename)
                if user_id:
                    new_filename = "{}_คำร้องขอออกหมายตั้ง_{}_{}{}".format(zmd_code, user_id, base_name, ext)
                else:
                    new_filename = "{}_คำร้องขอออกหมายตั้ง_{}{}".format(zmd_code, base_name, ext)
                new_file_path = os.path.join(folder_path, new_filename)

            os.rename(old_file_path, new_file_path)
            print("✅ เปลี่ยนชื่อ ➡️ {}".format(new_filename))
            success_count += 1
            
        except Exception as e:
            print("❌ เกิดข้อผิดพลาด: {}".format(e))
            fail_count += 1

    print("\n" + "=" * 60)
    print("📊 สรุปผลการทำงาน:")
    print("   ✅ สำเร็จ: {} ไฟล์".format(success_count))
    print("   ❌ ล้มเหลว: {} ไฟล์".format(fail_count))
    print("   ⚠️  ไม่พบในฐานข้อมูล: {} ไฟล์".format(not_found_count))
    print("=" * 60)

if __name__ == "__main__":
    TARGET_FOLDER = "."
    EXCEL_FILE = "ee.xlsx"
    rename_all_pdfs_in_folder(TARGET_FOLDER, EXCEL_FILE)