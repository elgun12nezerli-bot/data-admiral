# Data Admiral: addım-addım təlimat

## 0. Müəllim nə istəyir? (sadə dillə)
Məktəblilərin boş vaxtını öyrənən **sorğu saytı** qurursan. Zəncir belədir:

1. İnsan linkə girir və **formu** doldurur (HTML + CSS).
2. **Flask** (Python) cavabı yoxlayır və **PostgreSQL** bazasına yazır.
3. **Power BI** bazadakı cavablardan **dashboard** (qrafiklər səhifəsi) çəkir.

Slaydda 3 həftə var:
- **Həftə 1:** plan, baza sxemi, Flask öz kompüterində işləyir.
- **Həftə 2:** sayt internetdə (Render), ən azı **30 real cavab** toplanır.
- **Həftə 3:** Power BI dashboard və **5 dəqiqəlik təqdimat**.

Bu qovluqdakı hər şey slaydlardakı hər "Qayda", "Tələb" və "Plus" bəndini əhatə edir.

## 1. Proqramları quraşdır (bir dəfə)
Python 3.11+ (python.org, quraşdırarkən **"Add Python to PATH"** işarələ), VS Code, Git, Power BI Desktop (Microsoft Store-dan pulsuz).

## 2. Baza (Neon, pulsuz)
1. neon.tech-də qeydiyyatdan keç, yeni **Project** yarat.
2. **SQL Editor**-u aç, `schema.sql` faylının bütün məzmununu yapışdır və **Run** bas. 3 cədvəl və `responses_full` görünüşü yaranır.
3. **Connection string**-i kopyala (`postgresql://...sslmode=require`). Bu parol kimi gizlidir, heç yerə paylaşma.

## 3. Öz kompüterində işlət (Həftə 1)
Qovluqda PowerShell aç:
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
$env:DATABASE_URL="BURAYA_NEON_STRING"
$env:ALLOW_REPEAT="1"
python app.py
```
Brauzerdə `http://127.0.0.1:5000` aç, formu doldur. Neon-da `SELECT * FROM responses_full;` yazıb cavabın düşdüyünü gör. `ALLOW_REPEAT=1` təkrar sınaq verməyə imkan verir, internetdə **qoyma**.

## 4. İnternetə çıxar (Həftə 2)
1. GitHub-da yeni repo aç, bu qovluğu yüklə (`git init`, `git add .`, `git commit -m "ilk"`, `git push`).
2. render.com: **New → Web Service** → GitHub reponu seç.
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
   - Environment: `DATABASE_URL` = Neon string (`ALLOW_REPEAT` əlavə etmə).
   - Ad: `boshvaxt` (məşğuldursa başqa ad seç).
3. Link hazır olanda telefonda yoxla, sonra sinif yoldaşlarına göndər. **30+ cavab** topla.
4. Render pulsuz planda 15 dəqiqə istifadə olunmayanda yatır. İlk açılış 30-60 saniyə çəkir, təqdimatdan əvvəl linki bir dəfə aç.

## 5. Power BI dashboard (Həftə 3)
**Qoşulma:** Get Data → PostgreSQL database → Server: Neon host (string-də `@` ilə `/` arası), Database: `neondb` (və ya öz adın) → Import → istifadəçi/parol (string-dən) → `responses_full` seç. Qoşulma işləmirsə ehtiyat yol: Neon-da `responses_full` sorğusunu işlət, nəticəni CSV yüklə, Power BI-da Get Data → Text/CSV.

**Məşq:** real cavab azdırsa `python make_test_data.py` ilə `test_data.csv` yarat və onunla dashboardı qur. Təqdimatda yalnız real data göstər.

**4 Card (DAX ölçüləri):** Modeling → New measure
```
Cavab sayı    = COUNTROWS(responses_full)
Orta saat     = AVERAGE(responses_full[hours_per_day])
Orta məmnunluq = AVERAGE(responses_full[satisfaction])
Hobbi çeşidi  = DISTINCTCOUNT(responses_full[activity])
```
**Qrafiklər:**
- Slicer: `grade` (sinif).
- Bar: Y = `activity`, X = Cavab sayı. Filters-də `activity` → Top N → Top 5 → By value: Cavab sayı.
- Donut: Legend = `companion`, Values = Cavab sayı.
- Line: X = `created_date`, Y = Cavab sayı.

**Düzən:** başlıq ("Məktəblilər boş vaxtını necə keçirir?"), 4 card yuxarıda, qrafiklər altda, hamısı düzülmüş (Format → Align). **PDF:** File → Export → Export to PDF.

## 6. Təqdimat (5 dəqiqə) üçün plan
1. 30 san: problem ("Məktəblilər boş vaxtını necə keçirir?").
2. 1 dəq: canlı saytı telefonda göstər, formanı doldur.
3. 1 dəq: Neon-da cavabın cədvəldə göründüyünü göstər.
4. 1.5 dəq: dashboard, 2-3 tapıntı (məsələn: ən populyar hobbi, orta məmnunluq).
5. 1 dəq: nə öyrəndin (slayd 5-dəki cədvəl) və çətinliklər.

## 7. Terminlər
- **Flask:** Python ilə sayt yazmaq üçün kitabxana. **Jinja2:** HTML-ə Python dəyəri yerləşdirən şablon dili.
- **PRIMARY KEY (PK):** hər sətrin unikal nömrəsi. **FOREIGN KEY (FK):** başqa cədvələ istinad. **CHECK:** bazada yoxlama qaydası.
- **`%s` ilə INSERT:** istifadəçi mətnini birbaşa SQL-ə yapışdırmırıq, bununla SQL injection hücumundan qorunuruq.
- **Mühit dəyişəni (`DATABASE_URL`):** parolu kodda yazmamaq üçün.

## 8. Tez-tez xətalar
- `DATABASE_URL` boşdur / `connection failed`: PowerShell-i bağlayıb açmısan, 3-cü addımdakı `$env:` əmrlərini təkrarla.
- `python` tapılmadı: Python-u PATH ilə yenidən quraş.
- Render-da "Application failed": Start Command `gunicorn app:app` olmalıdır, `requirements.txt` repoda olmalıdır.
- Formada Çərşənbə günü xəta: `schema.sql` dəyişikliksiz işlədilməlidir, gün adları `app.py` ilə eyni olmalıdır.
