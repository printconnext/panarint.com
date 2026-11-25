# panarint.com

เว็บไซต์ทางการของน้ำมังคุด ตรา พนารินทร์ (PANARIN) โดย บริษัท ทิพย์มงคล 555 จำกัด
เป็นเว็บ static (HTML/CSS) รองรับหลายภาษา (ไทย, อังกฤษ `/en/`, จีนตัวย่อ `/zh/`) วางไฟล์ทั้งโฟลเดอร์บนโฮสต์ได้ทันที

## โครงสร้าง

- `tools/i18n.json` การตั้งค่าแต่ละภาษา (เมนู, ส่วนหัว/ส่วนท้าย, URL ของแต่ละหน้า และปุ่มสลับภาษา)
- `tools/pages/th/*.html`, `tools/pages/en/*.html`, `tools/pages/zh/*.html` เนื้อหาแต่ละหน้า พร้อม meta และ JSON-LD
- `tools/data.json` ส่วนประกอบ 24 ชนิด, ใบรับรอง, กิจกรรมและข่าวสาร (รองรับหลายภาษา), ภาพลูกค้าและตัวแทน
- `tools/build_pages.py` สร้างไฟล์ HTML ทุกหน้าของทุกภาษา พร้อมแท็ก `hreflang` และ `sitemap.xml` (ห้ามแก้ไฟล์ HTML ที่สร้างแล้วโดยตรง)
- `assets/img/site/` รูปจากเว็บเดิม thipmongkol555.com (แปลงเป็น WebP)
- `assets/css/site.css` สีและตัวอักษรตาม PANARIN Design System
- `robots.txt`, `sitemap.xml`, `llms.txt` สำหรับ SEO และ AEO

## แก้ไขเนื้อหา / เพิ่มภาษาใหม่

1. แก้ไขเนื้อหาใน `tools/pages/<lang>/*.html` หรือเพิ่มภาษาใหม่ใน `tools/i18n.json` + โฟลเดอร์ `tools/pages/<lang>/`
2. สั่ง build ทุกหน้า:

```bash
python tools/build_pages.py
```

ดูตัวอย่างในเครื่อง: `python -m http.server 8765` แล้วเปิด http://localhost:8765
