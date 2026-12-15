"""SPK Pemilihan Platform Kuis Interaktif (SAW) - Flask + MySQL (Laragon), tanpa login."""
import secrets

import pymysql
from werkzeug.security import check_password_hash, generate_password_hash
from flask import Flask, Response, abort, flash, redirect, render_template, request, session, url_for

DB = dict(host="127.0.0.1", port=3306, user="root", password="", charset="utf8mb4")
NAMA_DB = "spk_saw_final"
RESPONDEN = 43  # jumlah responden sesuai laporan

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

SKEMA = [
    "CREATE TABLE IF NOT EXISTS alternatif (id_alternatif INT AUTO_INCREMENT PRIMARY KEY, kode VARCHAR(10) UNIQUE, nama_platform VARCHAR(100), deskripsi VARCHAR(255))",
    "CREATE TABLE IF NOT EXISTS kriteria (id_kriteria INT AUTO_INCREMENT PRIMARY KEY, kode VARCHAR(10) UNIQUE, nama_kriteria VARCHAR(100), jenis VARCHAR(10), bobot DECIMAL(6,4))",
    "CREATE TABLE IF NOT EXISTS nilai (id_alternatif INT, id_kriteria INT, nilai DECIMAL(6,4), PRIMARY KEY(id_alternatif,id_kriteria), FOREIGN KEY(id_alternatif) REFERENCES alternatif(id_alternatif) ON DELETE CASCADE, FOREIGN KEY(id_kriteria) REFERENCES kriteria(id_kriteria) ON DELETE CASCADE)",
    "CREATE TABLE IF NOT EXISTS hasil (id_hasil INT AUTO_INCREMENT PRIMARY KEY, id_alternatif INT, nilai_preferensi DECIMAL(8,6), peringkat INT, FOREIGN KEY(id_alternatif) REFERENCES alternatif(id_alternatif) ON DELETE CASCADE)",
]
# Hitungan manual pada laporan (subbab 5.3)
MANUAL = {"A1": 0.9760, "A2": 0.9982, "A3": 0.9501, "A4": 0.9601, "A5": 0.9407}


def q(sql, args=(), db=NAMA_DB):
    con = pymysql.connect(**DB, database=db, autocommit=True, cursorclass=pymysql.cursors.DictCursor)
    try:
        with con.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()
    finally:
        con.close()


def ambil(tabel):
    return q(f"SELECT * FROM {tabel} ORDER BY LENGTH(kode), kode")


def siapkan_db():
    q(f"CREATE DATABASE IF NOT EXISTS {NAMA_DB}", db=None)
    for s in SKEMA:
        q(s)
    if q("SELECT 1 FROM alternatif LIMIT 1"):
        return
    platform = [
        ("Kahoot!", "Kuis permainan dengan timer, podium, musik, dan kode PIN"),
        ("Quizizz", "Avatar, meme, power-up, mode mandiri atau PR"),
        ("Wordwall", "Aktivitas berbasis template, dapat dicetak"),
        ("Blooket", "Beragam mode permainan dan koleksi Blook"),
        ("Gimkit", "Uang dalam permainan, upgrade, dan power-up"),
    ]
    for i, (n, d) in enumerate(platform, 1):
        q("INSERT INTO alternatif (kode,nama_platform,deskripsi) VALUES (%s,%s,%s)", (f"A{i}", n, d))
    kriteria = [("Fitur Gamifikasi", .20), ("Kemudahan Penggunaan", .25), ("Biaya (Keterjangkauan)", .15),
                ("Kompatibilitas dan Aksesibilitas", .15), ("Analitik dan Laporan Hasil", .15), ("Variasi Tipe Soal", .10)]
    for i, (n, b) in enumerate(kriteria, 1):
        q("INSERT INTO kriteria (kode,nama_kriteria,jenis,bobot) VALUES (%s,%s,'benefit',%s)", (f"C{i}", n, b))
    data = [[3.9535, 4.0465, 3.9070, 4.0000, 3.9535, 4.1395],
            [4.1860, 4.1395, 3.8837, 3.9767, 4.0930, 4.2326],
            [3.9767, 3.8605, 3.7674, 3.9302, 3.8605, 3.9535],
            [4.0000, 3.9767, 3.7907, 3.8605, 3.9302, 4.0000],
            [3.9070, 3.9767, 3.7674, 3.8140, 3.7442, 3.7674]]
    for a, baris in zip(ambil("alternatif"), data):
        for k, v in zip(ambil("kriteria"), baris):
            q("INSERT INTO nilai VALUES (%s,%s,%s)", (a["id_alternatif"], k["id_kriteria"], v))


def matriks():
    return {(n["id_alternatif"], n["id_kriteria"]): float(n["nilai"]) for n in q("SELECT * FROM nilai")}


def saw():
    alt, kri, x = ambil("alternatif"), ambil("kriteria"), matriks()
    if not alt or not kri:
        return None, "Isi dulu alternatif dan kriteria."
    total = sum(float(k["bobot"]) for k in kri)
    if abs(total - 1) > 0.0001:
        return None, f"Total bobot {total:.2f}, harus 1,00. Perbaiki di Kriteria & Bobot."
    if any((a["id_alternatif"], k["id_kriteria"]) not in x for a in alt for k in kri):
        return None, "Masih ada nilai kosong. Lengkapi di Data Nilai."
    r, acuan = {}, {}
    for k in kri:
        j = k["id_kriteria"]
        kolom = [x[a["id_alternatif"], j] for a in alt]
        benefit = k["jenis"] == "benefit"
        acuan[j] = max(kolom) if benefit else min(kolom)
        for a in alt:
            i = a["id_alternatif"]
            r[i, j] = x[i, j] / acuan[j] if benefit else acuan[j] / x[i, j]
    v = {a["id_alternatif"]: sum(float(k["bobot"]) * r[a["id_alternatif"], k["id_kriteria"]] for k in kri) for a in alt}
    ranking = sorted(alt, key=lambda a: v[a["id_alternatif"]], reverse=True)
    juara = ranking[0]["id_alternatif"]
    unggul = [k["nama_kriteria"] for k in kri if r[juara, k["id_kriteria"]] > 0.99999]
    return dict(alt=alt, kri=kri, x=x, r=r, v=v, acuan=acuan, ranking=ranking, unggul=unggul), None


def angka(teks, minimal, maksimal):
    try:
        n = float(teks.strip().replace(",", "."))
    except ValueError:
        return None
    return n if minimal <= n <= maksimal else None


app.add_template_filter(lambda n: f"{float(n):.4f}".replace(".", ","), "d4")
app.add_template_filter(lambda n: f"{float(n):.2f}".replace(".", ","), "d2")


@app.before_request
def cek_csrf():
    session.setdefault("csrf", secrets.token_hex(16))
    if request.method == "POST" and request.form.get("csrf") != session["csrf"]:
        abort(400)


# --- LOGIN ---
def siapkan_pengguna():
    q("CREATE TABLE IF NOT EXISTS pengguna (id_pengguna INT AUTO_INCREMENT PRIMARY KEY, username VARCHAR(50) UNIQUE, password VARCHAR(255), peran VARCHAR(20))")
    if not q("SELECT * FROM pengguna LIMIT 1"):
        q("INSERT INTO pengguna (username,password,peran) VALUES (%s,%s,'admin')", ("admin", generate_password_hash("admin123")))


@app.before_request
def wajib_login():
    if "user" not in session and request.endpoint not in ("login", "static"):
        return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    siapkan_pengguna()
    if request.method == "POST":
        u = q("SELECT * FROM pengguna WHERE username=%s", (request.form.get("username", ""),))
        if u and check_password_hash(u[0]["password"], request.form.get("password", "")):
            session["user"] = u[0]["username"]
            return redirect(url_for("dashboard"))
        flash("Username atau password salah.")
    return render_template("login.html")


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/")
def dashboard():
    d, err = saw()
    return render_template("dashboard.html", d=d, err=err, responden=RESPONDEN,
                           n_alt=len(ambil("alternatif")), kri=ambil("kriteria"))


@app.route("/alternatif", methods=["GET", "POST"])
def alternatif():
    if request.method == "POST":
        f = request.form
        if "hapus" in f:
            q("DELETE FROM alternatif WHERE id_alternatif=%s", (f["hapus"],))
            flash("Alternatif dihapus.")
        else:
            data = (f.get("kode", "").strip(), f.get("nama", "").strip(), f.get("deskripsi", "").strip())
            try:
                if not data[0] or not data[1]:
                    flash("Kode dan nama wajib diisi.")
                elif f.get("id"):
                    q("UPDATE alternatif SET kode=%s,nama_platform=%s,deskripsi=%s WHERE id_alternatif=%s", data + (f["id"],))
                    flash("Perubahan tersimpan.")
                else:
                    q("INSERT INTO alternatif (kode,nama_platform,deskripsi) VALUES (%s,%s,%s)", data)
                    flash("Alternatif ditambahkan. Isi nilainya di Data Nilai.")
            except pymysql.IntegrityError:
                flash("Kode sudah dipakai.")
        return redirect(url_for("alternatif"))
    alt, form = ambil("alternatif"), request.args.get("form")
    pilih = next((a for a in alt if str(a["id_alternatif"]) == form), None)
    return render_template("alternatif.html", alt=alt, form=form, pilih=pilih)


@app.route("/kriteria", methods=["GET", "POST"])
def kriteria():
    if request.method == "POST":
        f = request.form
        if "hapus" in f:
            q("DELETE FROM kriteria WHERE id_kriteria=%s", (f["hapus"],))
            flash("Kriteria dihapus. Sesuaikan bobot lalu simpan.")
            return redirect(url_for("kriteria"))
        baris = []
        for i in [str(k["id_kriteria"]) for k in ambil("kriteria")] + ["baru"]:
            kode, nama = f.get(f"kode_{i}", "").strip(), f.get(f"nama_{i}", "").strip()
            if i == "baru" and not (kode or nama):
                continue
            b, jenis = angka(f.get(f"bobot_{i}", ""), 0, 1), f.get(f"jenis_{i}")
            if not kode or not nama or b is None or jenis not in ("benefit", "cost"):
                flash("Lengkapi kode, nama, jenis, dan bobot (0 sampai 1).")
                return redirect(url_for("kriteria"))
            baris.append((i, kode, nama, jenis, b))
        total = sum(x[4] for x in baris)
        if abs(total - 1) > 0.0001 or len({x[1].lower() for x in baris}) != len(baris):
            flash(f"Belum disimpan: total bobot harus 1,00 (sekarang {total:.2f}) dan kode tidak boleh sama.")
        else:
            for i, *isi in baris:
                if i == "baru":
                    q("INSERT INTO kriteria (kode,nama_kriteria,jenis,bobot) VALUES (%s,%s,%s,%s)", isi)
                else:
                    q("UPDATE kriteria SET kode=%s,nama_kriteria=%s,jenis=%s,bobot=%s WHERE id_kriteria=%s", (*isi, i))
            flash("Kriteria dan bobot tersimpan.")
        return redirect(url_for("kriteria"))
    kri = ambil("kriteria")
    return render_template("kriteria.html", kri=kri, total=sum(float(k["bobot"]) for k in kri),
                           tambah=request.args.get("tambah"))


@app.route("/nilai", methods=["GET", "POST"])
def nilai():
    alt, kri = ambil("alternatif"), ambil("kriteria")
    if request.method == "POST":
        data = [(a["id_alternatif"], k["id_kriteria"],
                 angka(request.form.get(f"n_{a['id_alternatif']}_{k['id_kriteria']}", ""), 1, 5))
                for a in alt for k in kri]
        if any(n is None for *_, n in data):
            flash("Belum disimpan: semua nilai wajib diisi dalam rentang 1 sampai 5.")
            return redirect(url_for("nilai"))
        for isi in data:
            q("REPLACE INTO nilai VALUES (%s,%s,%s)", isi)
        flash("Nilai tersimpan.")
        return redirect(url_for("perhitungan" if "hitung" in request.form else "nilai"))
    return render_template("nilai.html", alt=alt, kri=kri, x=matriks())


@app.route("/perhitungan")
def perhitungan():
    d, err = saw()
    langkah = min(max(request.args.get("langkah", 1, type=int), 1), 3)
    return render_template("perhitungan.html", d=d, err=err, langkah=langkah)


@app.route("/hasil")
def hasil():
    d, err = saw()
    if d:
        q("DELETE FROM hasil")
        for p, a in enumerate(d["ranking"], 1):
            q("INSERT INTO hasil (id_alternatif,nilai_preferensi,peringkat) VALUES (%s,%s,%s)",
              (a["id_alternatif"], d["v"][a["id_alternatif"]], p))
    return render_template("hasil.html", d=d, err=err)


@app.route("/hasil.csv")
def hasil_csv():
    d, err = saw()
    if err:
        return redirect(url_for("hasil"))
    baris = ["Peringkat;Kode;Platform;Vi"]
    for p, a in enumerate(d["ranking"], 1):
        nama = a["nama_platform"].replace(";", ",")
        if nama.startswith(("=", "+", "-", "@")):
            nama = "'" + nama
        vi = f"{d['v'][a['id_alternatif']]:.4f}".replace(".", ",")
        baris.append(f"{p};{a['kode']};{nama};{vi}")
    return Response("\ufeff" + "\n".join(baris), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=hasil_saw.csv"})


@app.route("/verifikasi")
def verifikasi():
    d, err = saw()
    return render_template("verifikasi.html", d=d, err=err, manual=MANUAL)


if __name__ == "__main__":
    siapkan_db()
    app.run(debug=False)
