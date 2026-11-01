# Data Admiral – Boş vaxt sorğusu (Final layihəsi)

Axın: **İstifadəçi → Forma (HTML+CSS) → Flask → PostgreSQL (Neon) → Power BI → Dashboard**

## Qovluq quruluşu
```
data-admiral/
├── app.py               Flask tətbiqi (forma, yoxlama, INSERT, nəticə, CSV)
├── requirements.txt     Lazım olan paketlər
├── .env.example         Gizli məlumat nümunəsi (.env kimi kopyala)
├── .gitignore           .env GitHub-a getməsin
├── templates/           HTML (Jinja2) səhifələr
├── static/style.css     Dizayn (telefona uyğun)
└── sql/                 Baza faylları (1→4 sıra ilə)
```

---
## ADDIM 1 – Neon bazası (pulsuz PostgreSQL)
1. https://neon.tech → Sign up (Google ilə) → **Create project** → ad: `data-admiral`.
2. Dashboard-da **Connection string** düyməsini bas, `postgresql://...?sslmode=require` ünvanını kopyala. Bu sənin `DATABASE_URL`-indir. Heç kimə göstərmə.
3. Neon-da **SQL Editor** aç. `sql/01_schema.sql` məzmununu yapışdır → **Run**.
   (Sənin `final_layihe_schema.sql` faylın da eynidir, yalnız birini icra et.)
4. `sql/02_view.sql`-i icra et (Power BI üçün hazır görünüş `v_responses`).
5. Yoxlama: `SELECT * FROM activities;` 8 sətir göstərməlidir.

## ADDIM 2 – Lokalda işlətmək (kompüterdə)
Terminalda (VS Code → Terminal):
```
cd data-admiral
python -m venv venv
venv\Scripts\activate          (Windows)
pip install -r requirements.txt
copy .env.example .env
```
`.env` faylını aç, `DATABASE_URL`-i Neon ünvanı ilə, `ADMIN_KEY`-i özün uydurduğun uzun sözlə əvəz et. Sonra:
```
python app.py
```
Brauzerdə http://127.0.0.1:5000 aç, formanı doldur, göndər. Neon-da `SELECT * FROM v_responses;` ilə cavabı gör.

## ADDIM 3 – GitHub-a göndərmək (Git)
```
git init
git add .
git commit -m "Data Admiral ilk versiya"
git branch -M main
git remote add origin https://github.com/ISTIFADECI_ADIN/data-admiral.git
git push -u origin main
```
(Əvvəlcə github.com-da boş `data-admiral` repo yarat.) `.env` fayl getməməlidir, `.gitignore` bunu təmin edir. Yoxla: GitHub-da `.env` görünməsin.

## ADDIM 4 – Render-də yerləşdirmək (pulsuz hosting)
1. https://render.com → GitHub ilə daxil ol → **New → Web Service** → `data-admiral` repo-nu seç.
2. Ayarlar:
   - Runtime: **Python 3**
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Instance Type: **Free**
3. **Environment** bölməsində 3 dəyişən əlavə et:
   - `DATABASE_URL` = Neon ünvanı
   - `ADMIN_KEY` = gizli söz
   - `PYTHON_VERSION` = `3.12.3`
4. **Deploy**. 2–3 dəqiqədən sonra `https://adin.onrender.com` ünvanın hazırdır. Bu linki sinif yoldaşlarına göndər.

Qeyd: pulsuz Render 15 dəqiqə işlənməyəndə yatır, ilk açılış 30–60 san çəkir. Həll: https://uptimerobot.com-da pulsuz hesab aç, `https://adin.onrender.com/health` ünvanını 5 dəqiqədən bir yoxlat.

## ADDIM 5 – Cavab toplamaq (Həftə 2 hədəfi: ən azı 30)
Linki WhatsApp qruplarında, sinifdə paylaş. Əvvəl 2–3 nəfərlə sına.
Test üçün saxta məlumat yükləmək istəsən `sql/03_test_data.sql`. **Real toplamadan əvvəl mütləq təmizlə:** `TRUNCATE responses RESTART IDENTITY;`

Canlı nəticə: `https://adin.onrender.com/neticeler`

## ADDIM 6 – Excel (CSV + PivotTable)
Brauzerdə aç: `https://adin.onrender.com/export.csv?key=ADMIN_KEY_DEYERIN` → fayl yüklənir.
Excel-də aç → Insert → PivotTable → Sətir: `activity`, Dəyər: say. Bunu Power BI nəticəsi ilə müqayisə et.

## ADDIM 7 – Power BI (kompüterində, Windows)
1. Power BI Desktop → **Get data → PostgreSQL database**.
2. Server: Neon ünvanındakı host (`ep-...neon.tech`), Database: `neondb` (ünvanın sonundakı ad). **DirectQuery yox, Import** seç.
3. İstifadəçi adı/parol Neon ünvanından. Əgər SSL xətası olsa: Neon ünvanında `sslmode=require` var, Power BI-da şifrələmə açıq qalmalıdır.
4. `v_responses` görünüşünü seç → **Load**.

### DAX ölçüləri (Modeling → New measure)
```
Cavab sayı      = COUNTROWS(v_responses)
Orta saat       = AVERAGE(v_responses[hours_per_day])
Orta məmnunluq  = AVERAGE(v_responses[satisfaction])
Hobbi çeşidi    = DISTINCTCOUNT(v_responses[activity])
```
### Vizuallar (4–6 ədəd)
| Vizual | Sahə |
|---|---|
| Card ×4 | 4 ölçü yuxarıda |
| Bar chart (Top 5) | Ox: `activity`, Dəyər: `Cavab sayı`. Filter pane → activity → Top N → 5 |
| Slicer | `grade` (və ya yaş) |
| Donut (Plus) | Legend: `companion`, Dəyər: `Cavab sayı` |
| Line (Plus) | Ox: `created_date`, Dəyər: `Cavab sayı` |

Başlıq: "Məktəblilər boş vaxtlarını necə keçirir?" + Insert → Image ilə logo. Vizualları Format → Align ilə düzlə. PDF: File → Export → Export to PDF.
Yeni cavablar üçün: Home → **Refresh**.

## ADDIM 8 – Təqdimat (5 dəqiqə)
1. Problem: "Məktəblilər boş vaxtını necə keçirir?" (30 san)
2. Canlı demo: formanı telefonda doldur (1 dəq)
3. Bazanı göstər: `v_responses`, bir JOIN sorğusu (`sql/04_useful_queries.sql`) (1 dəq)
4. Dashboard: slicer-i dəyiş, rəqəmlər dəyişir (1,5 dəq)
5. Nəticə: 2–3 kəşf (məs. ən çox hansı hobbi, kiminlə, hansı sinifdə daha çox saat) (1 dəq)

## Tələblərin yoxlama siyahısı
- [x] Anonim cavab, ad/telefon yoxdur
- [x] Flask şablonları (Jinja2), telefona uyğun (responsive)
- [x] psycopg2-binary, INSERT-də `%s`
- [x] 3 cədvəl, PK, FK, CHECK, `created_at`
- [x] Card, Bar, Slicer, Line, Donut
- [x] Plus: təkrar cavab qorunması (cookie), ünvan env-də, PDF ixracı
- [x] Əlavə: server yoxlaması, bot tələsi, /neticeler, /export.csv, /health, VIEW, test data
