"""
Data Admiral – Boş vaxt sorğusu
Flask + PostgreSQL (Neon) | Render-də gunicorn ilə işləyir.
"""
import csv
import io
import os
from contextlib import contextmanager
from decimal import Decimal, InvalidOperation

import psycopg2
from dotenv import load_dotenv
from flask import (Flask, Response, abort, jsonify, make_response, redirect,
                   render_template, request, url_for)
from psycopg2.extras import RealDictCursor

load_dotenv()  

app = Flask(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL") 
ADMIN_KEY = os.environ.get("ADMIN_KEY")
COOKIE_NAME = "bv_done"                      
COOKIE_MAX_AGE = 60 * 60 * 24 * 365

DAYS = ["Bazar ertəsi", "Çərşənbə axşamı", "Çərşənbə", "Cümə axşamı",
        "Cümə", "Şənbə", "Bazar"]


@contextmanager
def get_conn():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL təyin edilməyib (.env və ya Render env).")
    conn = psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor,
                            connect_timeout=15)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def load_choices(cur):
    """Formadakı select siyahıları bazadan gəlir (siyahı dəyişsə kod dəyişmir)."""
    cur.execute("SELECT id, name, category FROM activities ORDER BY category, name")
    activities = cur.fetchall()
    cur.execute("SELECT id, name FROM companions ORDER BY id")
    companions = cur.fetchall()
    return activities, companions

def validate(form, activity_ids, companion_ids):
    errors, clean = [], {}

    def to_int(key, label):
        try:
            return int(form.get(key, "").strip())
        except ValueError:
            errors.append(f"{label} düzgün daxil edilməyib.")
            return None

    age = to_int("age", "Yaş")
    if age is not None:
        if 6 <= age <= 18:
            clean["age"] = age
        else:
            errors.append("Yaş 6 ilə 18 arasında olmalıdır.")

    grade = to_int("grade", "Sinif")
    if grade is not None:
        if 1 <= grade <= 11:
            clean["grade"] = grade
        else:
            errors.append("Sinif 1 ilə 11 arasında olmalıdır.")

    if "age" in clean and "grade" in clean:
        gap = clean["age"] - clean["grade"]
        if not 3 <= gap <= 10:
            errors.append("Yaş və sinif bir-birinə uyğun görünmür, yoxla.")

    day = form.get("free_day", "")
    if day in DAYS:
        clean["free_day"] = day
    else:
        errors.append("Boş günü siyahıdan seç.")

    activity_id = to_int("activity_id", "Hobbi")
    if activity_id in activity_ids:
        clean["activity_id"] = activity_id
    elif activity_id is not None:
        errors.append("Hobbini siyahıdan seç.")

    companion_id = to_int("companion_id", "Kiminlə")
    if companion_id in companion_ids:
        clean["companion_id"] = companion_id
    elif companion_id is not None:
        errors.append("Kiminlə olduğunu siyahıdan seç.")

    raw_hours = form.get("hours_per_day", "").strip().replace(",", ".")
    try:
        hours = Decimal(raw_hours).quantize(Decimal("0.1"))
        if Decimal("0") <= hours <= Decimal("12"):
            clean["hours_per_day"] = hours
        else:
            errors.append("Saat 0 ilə 12 arasında olmalıdır.")
    except (InvalidOperation, ValueError):
        errors.append("Saatı rəqəmlə yaz (məsələn 1.5).")

    sat = to_int("satisfaction", "Məmnunluq")
    if sat is not None:
        if 1 <= sat <= 5:
            clean["satisfaction"] = sat
        else:
            errors.append("Məmnunluq 1 ilə 5 arasında olmalıdır.")

    return clean, errors


@app.route("/", methods=["GET", "POST"])
def index():
    if request.cookies.get(COOKIE_NAME):
        return redirect(url_for("thanks", again=1))

    with get_conn() as conn, conn.cursor() as cur:
        activities, companions = load_choices(cur)

        if request.method == "GET":
            return render_template("index.html", activities=activities,
                                   companions=companions, days=DAYS,
                                   errors=[], values={})

        # Bot tələsi: gizli "website" sahəsini yalnız bot doldurur
        if request.form.get("website"):
            return redirect(url_for("thanks"))

        clean, errors = validate(
            request.form,
            {a["id"] for a in activities},
            {c["id"] for c in companions},
        )
        if errors:
            return render_template("index.html", activities=activities,
                                   companions=companions, days=DAYS,
                                   errors=errors, values=request.form), 400

        # %s – parametrli sorğu: SQL injection qarşısı (təhlükəsiz INSERT)
        cur.execute(
            """INSERT INTO responses
               (age, grade, free_day, activity_id, companion_id,
                hours_per_day, satisfaction)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (clean["age"], clean["grade"], clean["free_day"],
             clean["activity_id"], clean["companion_id"],
             clean["hours_per_day"], clean["satisfaction"]),
        )

    resp = make_response(redirect(url_for("thanks")))  # PRG: F5 təkrar yazmasın
    resp.set_cookie(COOKIE_NAME, "1", max_age=COOKIE_MAX_AGE,
                    httponly=True, samesite="Lax", secure=request.is_secure)
    return resp


@app.route("/tesekkur")
def thanks():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) AS n FROM responses")
        total = cur.fetchone()["n"]
    return render_template("thanks.html", total=total,
                           again=bool(request.args.get("again")))


@app.route("/neticeler")
def results():
    """Power BI-dan əvvəl SQL (SELECT, JOIN, GROUP BY) ilə mini nəticə."""
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("""SELECT COUNT(*) AS total,
                              COALESCE(ROUND(AVG(hours_per_day), 1), 0) AS avg_hours,
                              COALESCE(ROUND(AVG(satisfaction), 1), 0) AS avg_sat,
                              COUNT(DISTINCT activity_id) AS kinds
                       FROM responses""")
        kpi = cur.fetchone()

        cur.execute("""SELECT a.name, COUNT(*) AS n
                       FROM responses r JOIN activities a ON a.id = r.activity_id
                       GROUP BY a.name ORDER BY n DESC, a.name LIMIT 5""")
        top = cur.fetchall()

        cur.execute("""SELECT c.name, COUNT(*) AS n
                       FROM responses r JOIN companions c ON c.id = r.companion_id
                       GROUP BY c.name ORDER BY n DESC""")
        comp = cur.fetchall()

        cur.execute("""SELECT created_at::date AS d, COUNT(*) AS n
                       FROM responses GROUP BY d ORDER BY d""")
        daily = cur.fetchall()

    return render_template("results.html", kpi=kpi, top=top, comp=comp, daily=daily)


@app.route("/export.csv")
def export_csv():
    """Excel / PivotTable üçün CSV. Açar olmadan açılmır: /export.csv?key=..."""
    if not ADMIN_KEY or request.args.get("key") != ADMIN_KEY:
        abort(403)
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM v_responses ORDER BY id")
        rows = cur.fetchall()

    buf = io.StringIO()
    buf.write("\ufeff") 
    if rows:
        writer = csv.DictWriter(buf, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return Response(buf.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=cavablar.csv"})


@app.route("/health")
def health():
    """UptimeRobot buranı yoxlayır ki, Render pulsuz server yatmasın."""
    try:
        with get_conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1")
        return jsonify(status="ok")
    except Exception:
        return jsonify(status="db-error"), 503


@app.errorhandler(403)
def forbidden(_):
    return render_template("error.html", title="Giriş yoxdur",
                           text="Bu səhifə yalnız layihə sahibi üçündür."), 403


@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", title="Belə səhifə yoxdur",
                           text="Ünvanı yoxla və ya sorğu səhifəsinə qayıt."), 404


@app.errorhandler(500)
def server_error(_):
    return render_template("error.html", title="Nəsə alınmadı",
                           text="Bir az sonra yenidən yoxla. Cavabın itməyib."), 500


if __name__ == "__main__":
    app.run(debug=True)
    

