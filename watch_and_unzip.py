import os
import sys
import time
import zipfile
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# --- 1. ตั้งค่า ---

# หา Path ของโฟลเดอร์ Downloads อัตโนมัติ
DOWNLOADS_PATH = os.path.join(os.path.expanduser('~'), 'Downloads')

# (ไม่บังคับ) คุณอยากลบไฟล์ .zip ทิ้งหลังจากแตกไฟล์สำเร็จหรือไม่?
DELETE_ZIP_AFTER_EXTRACTION = False 

# --- 2. สร้างตัวจัดการเหตุการณ์ (Event Handler) ---

class ZipFileHandler(FileSystemEventHandler):
    """
    คลาสนี้จะถูกเรียกโดย Watchdog เมื่อมี "เหตุการณ์" เกิดขึ้นในโฟลเดอร์
    """

    def on_created(self, event):
        """
        ฟังก์ชันนี้จะทำงาน "เมื่อมีไฟล์ใหม่ถูกสร้างขึ้น"
        """
        # 1. เราไม่สนใจถ้ามันเป็นโฟลเดอร์
        if event.is_directory:
            return

        filepath = event.src_path
        
        # 2. ตรวจสอบว่าเป็นไฟล์ .zip หรือไม่
        if filepath.lower().endswith('.zip'):
            print(f"[!] ตรวจพบไฟล์ Zip ใหม่: {os.path.basename(filepath)}")
            
            # 3. (สำคัญ) รอ 5 วินาที
            # เพื่อให้แน่ใจว่าไฟล์ดาวน์โหลด/คัดลอกเสร็จสมบูรณ์
            # (ถ้าไฟล์ใหญ่มาก อาจต้องเพิ่มเวลานี้)
            print("    ...รอ 5 วินาที เพื่อให้ไฟล์ดาวน์โหลดเสร็จ...")
            time.sleep(5)
            
            # 4. เรียกฟังก์ชันแตกไฟล์
            self.unzip_file(filepath)

    def unzip_file(self, zip_path):
        """
        ฟังก์ชันสำหรับแตกไฟล์ .zip
        """
        try:
            # 1. ตรวจสอบว่าไฟล์ยังอยู่ (เผื่อถูกลบไปก่อน)
            if not os.path.exists(zip_path):
                print(f"  !! ERROR: ไฟล์ {zip_path} หายไปก่อนที่จะแตกไฟล์")
                return

            # 2. สร้างโฟลเดอร์ปลายทาง (ใช้ชื่อเดียวกับไฟล์ Zip)
            base_name = os.path.splitext(os.path.basename(zip_path))[0]
            dest_path = os.path.join(os.path.dirname(zip_path), base_name)
            
            os.makedirs(dest_path, exist_ok=True)
            
            print(f"  -> กำลังแตกไฟล์ไปยัง: {dest_path}")
            
            # 3. เปิดและแตกไฟล์
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(dest_path)
                
            print(f"  ✅ แตกไฟล์เรียบร้อย!")

            # 4. (ไม่บังคับ) ลบไฟล์ .zip ต้นฉบับ
            if DELETE_ZIP_AFTER_EXTRACTION:
                os.remove(zip_path)
                print(f"  🗑️ ลบไฟล์ {os.path.basename(zip_path)} เรียบร้อย")

        except zipfile.BadZipFile:
            print(f"  !! ERROR: ไฟล์ Zip เสียหาย หรือยังดาวน์โหลดไม่เสร็จ")
        except PermissionError:
            print(f"  !! ERROR: ไม่มีสิทธิ์เข้าถึงไฟล์ (อาจยังถูกใช้งานโดยเบราว์เซอร์)")
        except Exception as e:
            print(f"  !! ERROR: เกิดข้อผิดพลาดไม่คาดคิด: {e}")

# --- 3. ส่วนหลักของโปรแกรม (Main Program) ---
if __name__ == "__main__":
    print(f"--- 🌀 Auto Unzipper (Watchdog Mode) ---")
    print(f"กำลังเฝ้าดูโฟลเดอร์: {DOWNLOADS_PATH}")
    print("... (สคริปต์นี้จะทำงานไปเรื่อยๆ) ...")
    print("กด [Ctrl+C] เพื่อหยุดการทำงาน")
    print("-" * 30)

    # 1. สร้าง Handler และ Observer
    event_handler = ZipFileHandler()
    observer = Observer()
    
    # 2. กำหนดตารางงาน
    # (recursive=False หมายถึง ไม่ต้องเฝ้าดูโฟลเดอร์ย่อยข้างใน Downloads)
    observer.schedule(event_handler, DOWNLOADS_PATH, recursive=False)
    
    # 3. เริ่มการเฝ้าดู
    observer.start()
    
    # 4. ทำให้สคริปต์รันค้างไว้
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        # (เมื่อผู้ใช้กด Ctrl+C)
        observer.stop()
        print("\n" + "-" * 30)
        print("กำลังหยุดการเฝ้าดู...")
    
    observer.join()
    print("ปิดโปรแกรมเรียบร้อย")