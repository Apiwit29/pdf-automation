import os
import shutil

# 1. พาธโฟลเดอร์ต้นทาง (โฟลเดอร์ย่อยในไดรฟ์ X)
target_base = r"X:\9.งานเบิก กยศ\2.เบิกงานบังคับคดี ปี 2569\ข้อมูลการส่งเบิก บริษัท เอ็มเจ ทำคดี จำกัด\2.ส่งเบิก เดือน 2569\1.บริษัท เอ็มเจ ทำคดี จำกัด_เบิกค่าจ้างสวมสิทธิ"

# 2. พาธโฟลเดอร์ปลายทางที่จะเอาไฟล์ทั้งหมดมารวมกัน (ตั้งชื่อโฟลเดอร์รวมไว้ที่นี่)
output_combined_dir = r"X:\9.งานเบิก กยศ\2.เบิกงานบังคับคดี ปี 2569\ข้อมูลการส่งเบิก บริษัท เอ็มเจ ทำคดี จำกัด\2.ส่งเบิก เดือน 2569\รวมไฟล์ PDF ทั้งหมด"

# สร้างโฟลเดอร์ปลายทางถ้ายังไม่มี
os.makedirs(output_combined_dir, exist_ok=True)

print("🔍 กำลังสแกนค้นหาไฟล์ PDF ในโฟลเดอร์ย่อยทั้งหมด...")

# ดึงรายการโฟลเดอร์ย่อยและเรียงลำดับตามชื่อ (เช่น 1., 2., 3. ...)
subfolders = sorted(os.listdir(target_base))

files_to_copy = []

for folder_name in subfolders:
    folder_path = os.path.join(target_base, folder_name)
    
    # สนใจเฉพาะที่เป็นโฟลเดอร์
    if os.path.isdir(folder_path):
        # ค้นหาไฟล์ PDF ทั้งหมดในโฟลเดอร์ย่อยนั้น
        pdf_files = [f for f in os.listdir(folder_path) if f.lower().endswith('.pdf')]
        
        for pdf in pdf_files:
            src_file_path = os.path.join(folder_path, pdf)
            dest_file_path = os.path.join(output_combined_dir, pdf)
            
            files_to_copy.append({
                "filename": pdf,
                "from": src_file_path,
                "to": dest_file_path,
                "folder": folder_name
            })

# 3. สรุปรายการไฟล์ที่พบ
total_files = len(files_to_copy)

print("\n" + "="*60)
print(f"📊 สรุปรายการสแกน:")
print(f" - พบบ้าน/โฟลเดอร์รวมไฟล์ PDF ทั้งหมด: {total_files} ไฟล์")
print(f" - ปลายทางที่จะนำมารวมกัน: {output_combined_dir}")
print("="*60)

if files_to_copy:
    print("\n📋 ตัวอย่างไฟล์ที่จะคัดลอกมารวมกัน:")
    for idx, item in enumerate(files_to_copy[:5], 1):
        print(f"  {idx}. [{item['filename']}] (จากโฟลเดอร์: {item['folder']})")
        
    if total_files > 5:
        print(f"  ... และรายการอื่นอีก {total_files - 5} รายการ")

    # 4. ถามยืนยันก่อนคัดลอกไฟล์
    print("\n" + "-"*60)
    confirm = input(f"❓ ยืนยันคัดลอกไฟล์ทั้ง {total_files} รายการ มารวมไว้ในโฟลเดอร์เดียวหรือไม่? (กด y เพื่อตกลง / กด n เพื่อยกเลิก): ").strip().lower()
    print("-"*60)

    if confirm == 'y':
        print("\n🚀 กำลังคัดลอกไฟล์...")
        success_count = 0
        
        for idx, item in enumerate(files_to_copy, 1):
            try:
                shutil.copy2(item['from'], item['to']) # copy2 ช่วยรักษา Date modified เดิมไว้
                print(f"  ✅ ({idx}/{total_files}) คัดลอกเรียบร้อย: {item['filename']}")
                success_count += 1
            except Exception as e:
                print(f"  ❌ ({idx}/{total_files}) เกิดข้อผิดพลาดกับไฟล์ {item['filename']}: {e}")

        print("\n" + "="*60)
        print(f"🎉 คัดลอกสำเร็จทั้งหมด {success_count}/{total_files} ไฟล์!")
        print(f"📁 สามารถเข้าไปเช็กไฟล์ทั้งหมดได้ที่:\n{output_combined_dir}")
        print("="*60)
    else:
        print("\n⛔ ยกเลิกการทำงาน ไม่มีการคัดลอกไฟล์ใดๆ")
else:
    print("\n⚠️ ไม่พบไฟล์ PDF ในโฟลเดอร์ย่อยเลยครับ")