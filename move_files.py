import os
import shutil
import re

# ตั้งค่าตำแหน่งโฟลเดอร์
source_dir = r"C:\Users\medee2\Desktop\ZMD"
dest_dir = r"Y:\__โฟล์เดอร์รวม_คดี กยศ. ทุกบริษัท\1.บริษัท ที่ปรึกษากฎหมาย มีดี มาวิน จำกัด\2.งานบังคับคดี\1.งานปี 2569 ลำดับ 1 - 597"

# ตั้งค่าโหมด: True = ทดลอง (ไม่ย้ายไฟล์จริง), False = ย้ายไฟล์จริง
TEST_MODE = False

def run_organizer():
    if not os.path.exists(dest_dir):
        print(f"ข้อผิดพลาด: ไม่พบโฟลเดอร์ปลายทางที่กำหนด: {dest_dir}")
        return

    print(f"โหมดการทำงาน: {'ทดลอง (Dry Run)' if TEST_MODE else 'ย้ายไฟล์จริง'}")
    print("-" * 50)
    
    count = 0
    for filename in os.listdir(source_dir):
        # ปรับเงื่อนไข: ทำงานเฉพาะไฟล์ที่ขึ้นต้นด้วย "ZMD" และลงท้ายด้วย ".pdf"
        if filename.upper().startswith("ZMD") and filename.lower().endswith(".pdf"):
            match = re.search(r"ZMD(\d+)_", filename)
            if match:
                zmd_number = match.group(1)
                target_folder = os.path.join(dest_dir, f"ZMD-{zmd_number}")
                
                if not TEST_MODE:
                    if not os.path.exists(target_folder):
                        os.makedirs(target_folder)
                    shutil.move(os.path.join(source_dir, filename), os.path.join(target_folder, filename))
                
                print(f"[{'จำลอง' if TEST_MODE else 'ย้าย'}] {filename} -> {target_folder}")
                count += 1
            else:
                print(f"[ข้าม] ไม่พบรูปแบบ ZMD เลขที่: {filename}")
        else:
            # ไฟล์ที่ไม่ใช่ ZMD จะไม่ถูกประมวลผลและไม่แสดงผลให้รกตา
            pass
    
    print("-" * 50)
    print(f"สรุป: ดำเนินการย้ายไฟล์กลุ่ม ZMD เรียบร้อยแล้ว {count} ไฟล์")

if __name__ == "__main__":
    run_organizer()