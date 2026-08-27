import os
import glob
import re
import sys

try:
    from pypdf import PdfReader, PdfWriter
except ImportError:
    import subprocess
    print("กำลังติดตั้งระบบอ่านไฟล์ PDF กรุณารอสักครู่...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pypdf"])
    from pypdf import PdfReader, PdfWriter

def main():
    if sys.platform == "win32":
        os.system('chcp 65001 > nul')

    current_dir = os.getcwd()

    # 1. ค้นหาโฟลเดอร์ย่อยเฉพาะที่ขึ้นต้นด้วย MJ
    folders = [f for f in os.listdir(current_dir) if os.path.isdir(os.path.join(current_dir, f)) and f.upper().startswith("MJ")]

    # จัดเรียงลำดับโฟลเดอร์ตามตัวเลข
    def natural_sort_key(s):
        return [int(text) if text.isdigit() else text.lower() for text in re.split(r'(\d+)', s)]
    folders.sort(key=natural_sort_key)

    if not folders:
        print("❌ ไม่พบโฟลเดอร์งานที่ขึ้นต้นด้วย 'MJ' ในโฟลเดอร์นี้เลยครับ")
        input("\nกด Enter เพื่อปิดหน้าต่างนี้...")
        return

    print(f"🎯 [ระบบตรวจสอบสำเร็จ] พบโฟลเดอร์งานทั้งหมด {len(folders)} โฟลเดอร์")
    print("==================================================")

    for folder_name in folders:
        match = re.search(r'MJ(?:69-)?(\d+)', folder_name, re.IGNORECASE)
        mj_name = f"MJ{match.group(1)}" if match else folder_name

        folder_path = os.path.join(current_dir, folder_name)
        target_path = folder_path
        
        # 2. มุดเข้าโฟลเดอร์ "เอกสารหลังฟ้อง" เสมอ
        sub_folder = os.path.join(folder_path, "เอกสารหลังฟ้อง")
        if os.path.exists(sub_folder) and os.path.isdir(sub_folder):
            target_path = sub_folder

        # ตั้งค่าตรวจสอบไฟล์เดิมที่ยังค้างอยู่
        file_f1 = os.path.join(target_path, "1.คำฟ้อง.pdf")
        file_rec = os.path.join(target_path, "ใบเสร็จ.pdf")
        
        # 3. ล็อกชื่อไฟล์เป๊ะๆ เฉพาะ "หมายเลข 5" เท่านั้น ไม่เอ๋อไปโดนหมายเลข 1
        file_f2_target = None
        for filename in os.listdir(target_path):
            if filename.replace(" ", "") == "2.เอกสารท้ายคำฟ้องหมายเลข5.pdf":
                file_f2_target = os.path.join(target_path, filename)
                break
        
        # 4. ค้นหาไฟล์ ทร (รองรับ ทร.pdf หรือ ทร..pdf ทุกรูปแบบจุด)
        tr_files = glob.glob(os.path.join(target_path, "ทร*.pdf"))

        check_f1 = os.path.exists(file_f1)
        check_f2 = file_f2_target is not None
        check_f3 = len(tr_files) > 0
        check_rec = os.path.exists(file_rec)

        # 5. ระบบเช็กข้ามอัตโนมัติ: ถ้าไม่มีงานเก่าค้างอยู่เลย ให้ข้ามไปโฟลเดอร์ถัดไปทันที
        if not (check_f1 or check_f2 or check_f3 or check_rec):
            continue

        print(f"\n📂 กำลังทำโฟลเดอร์: {folder_name}")
        id_num = input(f"   👉 ใส่เลขบัตร 13 หลัก ของ {mj_name} (หรือกด Enter เพื่อข้าม): ").strip()
        
        if not id_num:
            print("   >>> ข้ามโฟลเดอร์นี้...")
            continue
            
        try:
            # --- หั่นไฟล์ ใบเสร็จ.pdf ---
            if check_rec:
                reader = PdfReader(file_rec)
                if len(reader.pages) >= 2:
                    w1 = PdfWriter()
                    w1.add_page(reader.pages[0])
                    file4_name = f"4_{mj_name}_{id_num}_ใบเสร็จค่าขึ้นศาล.pdf"
                    with open(os.path.join(target_path, file4_name), "wb") as f:
                        w1.write(f)
                    
                    w2 = PdfWriter()
                    w2.add_page(reader.pages[1])
                    file5_name = f"5_{mj_name}_{id_num}_ใบเสร็จค่าส่งคำคู่ความ.pdf"
                    with open(os.path.join(target_path, file5_name), "wb") as f:
                        w2.write(f)
                    
                    os.remove(file_rec)
                    print("   ⚡ หั่นใบเสร็จเสร็จสมบูรณ์")

            # --- เปลี่ยนชื่อไฟล์ตามโครงสร้าง MJ ---
            if check_f1:
                os.rename(file_f1, os.path.join(target_path, f"1_{mj_name}_{id_num}_สำเนาคำฟ้อง.pdf"))
                print("   ✅ เปลี่ยนชื่อสำเร็จ -> สำเนาคำฟ้อง")

            # เปลี่ยนชื่อเฉพาะ "หมายเลข 5" เท่านั้น หมายเลขอื่นปลอดภัยแน่นอน
            if check_f2:
                os.rename(file_f2_target, os.path.join(target_path, f"2_{mj_name}_{id_num}_ตารางคำนวณยอดหนี้.pdf"))
                print("   ✅ เปลี่ยนชื่อสำเร็จ -> ตารางคำนวณยอดหนี้ (หมายเลข 5)")

            # เปลี่ยนชื่อไฟล์ ทร. หรือ ทร.. ทั้งหมดให้เสร็จสิ้น
            if check_f3:
                for f3 in tr_files:
                    try:
                        os.rename(f3, os.path.join(target_path, f"3_{mj_name}_{id_num}_ทะเบียนราษฎรผู้กู้และผู้ค้ำ.pdf"))
                        print("   ✅ เปลี่ยนชื่อสำเร็จ -> ทะเบียนราษฎรผู้กู้และผู้ค้ำ")
                    except FileExistsError:
                        pass

        except Exception as e:
            print(f"   ❌ เกิดข้อผิดพลาด: {e}")

    print("\n==================================================")
    print("🎉 ทำงานตามคำสั่งครบทุกโฟลเดอร์เรียบร้อยแล้วครับ!")
    input("\nกด Enter เพื่อปิดหน้าต่างนี้...")

if __name__ == "__main__":
    main()