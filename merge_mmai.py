import os
import re
from pypdf import PdfWriter

source_base = r"Y:\__โฟล์เดอร์รวม_คดี กยศ. ทุกบริษัท\2.บริษัท เอ็มเจ ทำคดี จำกัด\2.งานบังคับคดี"
target_base = r"X:\9.งานเบิก กยศ\2.เบิกงานบังคับคดี ปี 2569\ข้อมูลการส่งเบิก บริษัท เอ็มเจ ทำคดี จำกัด\2.ส่งเบิก เดือน 2569\3.บริษัท เอ็มเจ ทำคดี จำกัด_เบิกค่าออกหมายตั้ง"

BATCH_SIZE = 5

def extract_zmj_number(text):
    match = re.search(r'ZMJ\s*[-_]?\s*(\d+)', text, re.IGNORECASE)
    return str(int(match.group(1))) if match else None

def extract_number_suffix(folder_name):
    parts = folder_name.split('_')
    if len(parts) > 1:
        num_match = re.search(r'\d+', parts[-1])
        if num_match: return num_match.group(0)
    return ""

def get_sort_key(folder_name):
    match = re.match(r'^(\d+)\.', folder_name)
    return int(match.group(1)) if match else 999999

# สแกนโฟลเดอร์ต้นทาง
source_folders = {}
if os.path.exists(source_base):
    for folder_name in os.listdir(source_base):
        full_path = os.path.join(source_base, folder_name)
        if os.path.isdir(full_path):
            zmj_num = extract_zmj_number(folder_name)
            if zmj_num:
                source_folders[zmj_num] = full_path

tasks_to_process = []
skipped_count = 0
incomplete_count = 0

if not os.path.exists(target_base):
    print("❌ ไม่พบโฟลเดอร์ปลายทาง กรุณาตรวจสอบเส้นทางไฟล์")
    exit()

print("🔍 กำลังสแกนตรวจสอบรายการโฟลเดอร์งานเบิกค่าออกหมายตั้ง...")

target_folders = sorted(os.listdir(target_base), key=get_sort_key)

for target_folder_name in target_folders:
    target_folder_path = os.path.join(target_base, target_folder_name)
    if not os.path.isdir(target_folder_path):
        continue
        
    zmj_num = extract_zmj_number(target_folder_name)
    suffix_id = extract_number_suffix(target_folder_name)
    if not zmj_num:
        continue

    zmj_code = f"ZMJ{zmj_num}"
    output_filename = f"{zmj_code}_{suffix_id}.pdf" if suffix_id else f"{zmj_code}.pdf"
    output_file_path = os.path.join(target_folder_path, output_filename)

    existing_files = [f for f in os.listdir(target_folder_path) if f.lower().endswith('.pdf')]
    if len(existing_files) > 0:
        skipped_count += 1
        continue

    if zmj_num in source_folders:
        src_path = source_folders[zmj_num]
        try:
            files_in_src = os.listdir(src_path)
        except Exception:
            continue

        file_khorong = None
        file_mmai = None
        file_bunchi = None

        for f in files_in_src:
            f_lower = f.lower()
            if f_lower.endswith('.pdf'):
                if ("ออกหมายตั้ง" in f_lower or "ขอออกหมาย" in f_lower) and not file_khorong:
                    file_khorong = os.path.join(src_path, f)
                elif "หมายบังคับ" in f_lower and not file_mmai:
                    file_mmai = os.path.join(src_path, f)
                elif ("บัญชี" in f_lower or "ฤชา" in f_lower or "ธรรมเนียม" in f_lower) and not file_bunchi:
                    file_bunchi = os.path.join(src_path, f)

        if file_khorong and file_mmai and file_bunchi:
            tasks_to_process.append({
                "zmj_code": zmj_code,
                "target_folder": target_folder_name,
                "output_filename": output_filename,
                "output_path": output_file_path,
                "file_khorong": file_khorong,
                "file_mmai": file_mmai,
                "file_bunchi": file_bunchi
            })
        else:
            incomplete_count += 1

total_tasks = len(tasks_to_process)
print("\n" + "="*60)
print(f"📊 สรุปการสแกน:")
print(f" - ข้ามโฟลเดอร์ที่มีไฟล์แล้ว: {skipped_count}")
print(f" - ข้ามโฟลเดอร์ที่เอกสารไม่ครบ: {incomplete_count}")
print(f" - พร้อมรวมไฟล์: {total_tasks} โฟลเดอร์")
print("="*60)

if not tasks_to_process:
    print("\n✨ ไม่พบรายการที่ต้องทำเพิ่มแล้วครับ!")
    exit()

processed_count = 0

for i in range(0, total_tasks, BATCH_SIZE):
    batch = tasks_to_process[i : i + BATCH_SIZE]
    print(f"\n📦 [ ชุดที่ {i//BATCH_SIZE + 1} ] รายการที่จะทำในรอบนี้ ({len(batch)} ไฟล์):")
    for idx, task in enumerate(batch, 1):
        print(f"  {idx}. จะวาง [{task['output_filename']}] -> ในโฟลเดอร์ [{task['target_folder']}]")
    
    print("-" * 60)
    confirm = input(f"❓ ยืนยันทำชุดนี้ {len(batch)} ไฟล์เลยไหม? (กด y เพื่อตกลง / กด n เพื่อหยุดรัน): ").strip().lower()
    
    if confirm == 'y':
        print("\n🚀 กำลังรวมเอกสาร PDF...")
        for task in batch:
            try:
                merger = PdfWriter()
                merger.append(task['file_khorong'])
                merger.append(task['file_mmai'])
                merger.append(task['file_bunchi'])
                
                with open(task['output_path'], "wb") as f_out:
                    merger.write(f_out)
                merger.close()
                
                print(f"  ✅ สำเร็จ: {task['output_filename']}")
                print("-" * 50)
                
            except Exception as e:
                print(f"  ❌ ผิดพลาดที่ {task['zmj_code']}: {e}")
        
        processed_count += len(batch)
        remaining = total_tasks - processed_count
        if remaining > 0:
            print(f"\n🔍 รวมไฟล์เสร็จแล้ว {len(batch)} รายการ! (เหลืออีก {remaining} รายการ)")
        else:
            print("\n🎉 ทำงานครบทุกรายการเรียบร้อยแล้วครับ!")
    else:
        print(f"\n⛔ หยุดการทำงานเรียบร้อย")
        break