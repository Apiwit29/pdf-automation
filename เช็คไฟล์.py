#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
from pathlib import Path

def check_pdf_files(folder_path):
    """
    ตรวจสอบว่าโฟลเดอร์มี PDF ไฟล์ไหม
    """
    print("=" * 80)
    print("  ตรวจสอบไฟล์ PDF ในโฟลเดอร์")
    print("=" * 80)
    
    if not os.path.exists(folder_path):
        print("\n❌ โฟลเดอร์ไม่มีอยู่!")
        print("   Path: {}".format(folder_path))
        return False
    
    print("\n📂 โฟลเดอร์: {}".format(folder_path))
    
    # สแกนไฟล์ PDF
    pdf_files = []
    for item in os.listdir(folder_path):
        if item.lower().endswith('.pdf'):
            pdf_files.append(item)
    
    pdf_files = sorted(pdf_files)
    
    if not pdf_files:
        print("\n❌ ไม่มี PDF ไฟล์ในโฟลเดอร์นี้")
        return False
    
    print("\n✅ พบ PDF ไฟล์จำนวน: {} ไฟล์".format(len(pdf_files)))
    print("\n📋 รายชื่อไฟล์:")
    print("-" * 80)
    
    for idx, filename in enumerate(pdf_files, 1):
        file_path = os.path.join(folder_path, filename)
        file_size = os.path.getsize(file_path) / (1024 * 1024)  # แปลง MB
        print("{}. {} ({:.2f} MB)".format(idx, filename, file_size))
    
    print("-" * 80)
    print("\n✅ โฟลเดอร์มี PDF ไฟล์แล้ว!")
    return True

if __name__ == "__main__":
    TARGET_FOLDER = r"Y:\__โฟล์เดอร์รวม_คดี กยศ. ทุกบริษัท\1.บริษัท ที่ปรึกษากฎหมาย มีดี มาวิน จำกัด\2.งานบังคับคดี"
    
    check_pdf_files(TARGET_FOLDER)