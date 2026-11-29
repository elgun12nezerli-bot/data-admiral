"""YALNIZ MƏŞQ ÜÇÜN: Power BI-ı real cavablar gəlməmiş öyrənmək üçün saxta CSV yaradır.
Təqdimatda real cavabları göstər, bu faylı yox. İşlət: python make_test_data.py"""
import csv, random
from datetime import date, timedelta
random.seed(1)
acts = [("Futbol","Aktiv"),("Velosiped sürmək","Aktiv"),("Şahmat","Sakit"),("Kitab oxumaq","Sakit"),
        ("Video oyunlar","Rəqəmsal"),("Proqramlaşdırma","Rəqəmsal"),("Musiqi","Yaradıcı"),("Rəsm çəkmək","Yaradıcı")]
comps = ["Özüm tək","Ailə üzvü","Sinif yoldaşım","Qonşuluqdakı dostlar","Digər"]
days = ["Bazar ertəsi","Çərşənbə axşamı","Çərşənbə","Cümə axşamı","Cümə","Şənbə","Bazar"]
with open("test_data.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["id","age","grade","free_day","activity","category","companion","hours_per_day","satisfaction","created_at","created_date"])
    for i in range(1, 49):
        grade = random.randint(5, 11); a = random.choice(acts); d = date(2026,11,10) + timedelta(days=random.randint(0,6))
        w.writerow([i, grade+6, grade, random.choice(days), a[0], a[1], random.choice(comps),
                    round(random.uniform(0.5,4),1), random.randint(3,5), f"{d} 12:00:00", d])
print("test_data.csv hazırdır")
