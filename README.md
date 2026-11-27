# panarint.com

เว็บไซต์ทางการของน้ำมังคุด ตรา พนารินทร์ (PANARIN) โดย บริษัท ทิพย์มงคล 555 จำกัด
เป็นเว็บ static (HTML/CSS) รองรับ 12 ภาษา (ไทย, อังกฤษ `/en/`, จีน `/zh/`, รัสเซีย `/ru/`, ฮินดี `/hi/`, เกาหลี `/ko/`, เขมร `/km/`, เวียดนาม `/vi/`, ญี่ปุ่น `/ja/`, มาเลย์ `/ms/`, พม่า `/my/`, อาหรับ `/ar/` แบบ RTL) วางไฟล์ทั้งโฟลเดอร์บนโฮสต์ได้ทันที

## โครงสร้าง

- `tools/i18n.json` การตั้งค่าแต่ละภาษา (เมนู, ส่วนหัว/ส่วนท้าย, ฟอนต์, RTL, URL และปุ่มสลับภาษา)
- `tools/pages/<lang>/*.html` เนื้อหาแต่ละหน้า พร้อม meta และ JSON-LD ของทั้ง 12 ภาษา (`th`, `en`, `zh`, `ru`, `hi`, `ko`, `km`, `vi`, `ja`, `ms`, `my`, `ar`)
- `tools/data.json` ส่วนประกอบ 24 ชนิด, ใบรับรอง, กิจกรรมและข่าวสาร (แปลครบทั้ง 12 ภาษา), ภาพลูกค้าและตัวแทน
- `tools/build_pages.py` สร้างไฟล์ HTML ทุกหน้าของทุกภาษา พร้อมแท็ก `hreflang` และ `sitemap.xml` (ห้ามแก้ไฟล์ HTML ที่สร้างแล้วโดยตรง)
- `assets/img/site/` รูปจากเว็บเดิม thipmongkol555.com (แปลงเป็น WebP)
- `assets/css/site.css` สีและตัวอักษรตาม PANARIN Design System พร้อมรองรับฟอนต์ทุกภาษาและ RTL
- `robots.txt`, `sitemap.xml`, `llms.txt` สำหรับ SEO และ AEO

## แก้ไขเนื้อหา / เพิ่มภาษาใหม่

1. แก้ไขเนื้อหาใน `tools/pages/<lang>/*.html` หรือเพิ่มภาษาใหม่ใน `tools/i18n.json` + โฟลเดอร์ `tools/pages/<lang>/`
2. สั่ง build ทุกหน้า:

```bash
python tools/build_pages.py
```

ดูตัวอย่างในเครื่อง: `python -m http.server 8765` แล้วเปิด http://localhost:8765
