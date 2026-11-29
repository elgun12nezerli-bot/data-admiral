import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for
import psycopg2

load_dotenv()

app = Flask(__name__)

def connect():
    db_url = os.environ.get("DATABASE_URL")
    if db_url:
        return psycopg2.connect(db_url)
    return psycopg2.connect(
        dbname=os.environ.get("DB_NAME", "data_admiral"),
        user=os.environ.get("DB_USER", "postgres"),
        password=os.environ.get("DB_PASSWORD", "postgres"),
        host=os.environ.get("DB_HOST", "localhost"),
        port=os.environ.get("DB_PORT", "5432")
    )

@app.route("/", methods=["GET", "POST"])
def index():
    errors = []
    if request.method == "POST":
        age = request.form.get("age", "").strip()
        grade = request.form.get("grade", "").strip()
        hobby_name = request.form.get("hobby", "").strip()
        companion_name = request.form.get("companion", "").strip()
        hours = request.form.get("hours", "").strip()
        satisfaction = request.form.get("satisfaction", "").strip()

        if not age or not grade or not hobby_name or not companion_name or not hours or not satisfaction:
            errors.append("Zəhmət olmasa bütün xanaları doldurun.")
            return render_template("index.html", errors=errors)

        conn = connect()
        try:
            with conn.cursor() as cur:
                # 1. Hobbi ID-sini tapırıq və ya əlavə edirik
                cur.execute("SELECT id FROM activities WHERE name = %s", (hobby_name,))
                act_row = cur.fetchone()
                if act_row:
                    activity_id = act_row[0]
                else:
                    cur.execute("INSERT INTO activities (name, category) VALUES (%s, %s) RETURNING id", (hobby_name, "Hobbi"))
                    activity_id = cur.fetchone()[0]

                # 2. Kompaniyon ID-sini tapırıq və ya əlavə edirik (Xətanı yaradan əsas hissə budur)
                cur.execute("SELECT id FROM companions WHERE name = %s", (companion_name,))
                comp_row = cur.fetchone()
                if comp_row:
                    companion_id = comp_row[0]
                else:
                    cur.execute("INSERT INTO companions (name) VALUES (%s) RETURNING id", (companion_name,))
                    companion_id = cur.fetchone()[0]

                free_day_val = "Bazar"

                # 3. Məlumatı bütün sahələrlə birlikdə bazaya yazırıq
                cur.execute("""
                    INSERT INTO responses (grade, age, hours_per_day, satisfaction, activity_id, companion_id, free_day)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (int(grade), int(age), float(hours), int(satisfaction), activity_id, companion_id, free_day_val))
                conn.commit()

            # Uğurla yazıldıqdan sonra birbaşa Nəticələr səhifəsinə keçirik
            return redirect(url_for("results"))

        except Exception as e:
            conn.rollback()
            errors.append(f"Baza xətası: {e}")
            return render_template("index.html", errors=errors)
        finally:
            conn.close()

    return render_template("index.html", errors=errors)

@app.route("/results")
def results():
    selected_sinif = request.args.get("sinif", "all")
    conn = connect()
    try:
        with conn.cursor() as cur:
            where_clause = ""
            params = []
            if selected_sinif != "all":
                where_clause = "WHERE r.grade = %s"
                params.append(int(selected_sinif))

            # Ümumi KPI göstəriciləri
            cur.execute(f"""
                SELECT 
                    COUNT(*),
                    COALESCE(SUM(r.hours_per_day), 0),
                    COALESCE(ROUND(AVG(r.hours_per_day)::numeric, 2), 0),
                    COUNT(DISTINCT r.activity_id),
                    COALESCE(ROUND(AVG(r.satisfaction)::numeric, 2), 0)
                FROM responses r
                {where_clause}
            """, params)
            kpi_row = cur.fetchone()

            kpi = {
                "total": kpi_row[0] if kpi_row else 0,
                "sum_hours": float(kpi_row[1]) if kpi_row else 0.0,
                "avg_hours": float(kpi_row[2]) if kpi_row else 0.0,
                "kinds": kpi_row[3] if kpi_row else 0,
                "avg_sat": float(kpi_row[4]) if kpi_row else 0.0
            }

            # Top 5 Hobbi statistikası
            cur.execute(f"""
                SELECT 
                    a.name, 
                    COUNT(*) as cnt, 
                    COALESCE(SUM(r.hours_per_day), 0) as total_h,
                    COALESCE(ROUND(AVG(r.hours_per_day)::numeric, 2), 0) as avg_h
                FROM responses r
                JOIN activities a ON a.id = r.activity_id
                {where_clause}
                GROUP BY a.name
                ORDER BY cnt DESC
                LIMIT 5
            """, params)
            top_rows = cur.fetchall()
            top = [
                {
                    "name": row[0],
                    "n": row[1],
                    "total_h": float(row[2]),
                    "avg_h": float(row[3])
                }
                for row in top_rows
            ]

            return render_template("results.html", kpi=kpi, top=top, selected_sinif=selected_sinif)
    finally:
        conn.close()

if __name__ == "__main__":
    app.run(debug=True)