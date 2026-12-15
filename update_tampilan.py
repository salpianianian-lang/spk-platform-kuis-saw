"""Jalankan sekali di folder spk_saw_lengkap: python update_tampilan.py"""
import re
from pathlib import Path


def baca(f):
    return Path(f).read_text(encoding="utf-8")


def tulis(f, s):
    Path(f).write_text(s, encoding="utf-8")


if not Path("app.py").exists():
    raise SystemExit("app.py tidak ada. Pindahkan update_tampilan.py ke folder spk_saw_lengkap.")

DATA = """data = [[3.9535, 4.0465, 3.9070, 4.0000, 3.9535, 4.1395],
            [4.1860, 4.1395, 3.8837, 3.9767, 4.0930, 4.2326],
            [3.9767, 3.8605, 3.7674, 3.9302, 3.8605, 3.9535],
            [4.0000, 3.9767, 3.7907, 3.8605, 3.9302, 4.0000],
            [3.9070, 3.9767, 3.7674, 3.8140, 3.7442, 3.7674]]"""

PLATFORM = """platform = [
        ("Kahoot!", "Kuis permainan dengan timer, podium, musik, dan kode PIN"),
        ("Quizizz", "Avatar, meme, power-up, mode mandiri atau PR"),
        ("Wordwall", "Aktivitas berbasis template, dapat dicetak"),
        ("Blooket", "Beragam mode permainan dan koleksi Blook"),
        ("Gimkit", "Uang dalam permainan, upgrade, dan power-up"),
    ]"""

BASE = r'''<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SPK Kuis - Metode SAW</title>
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box}body{margin:0;font:14px/1.55 "Plus Jakarta Sans","Segoe UI",sans-serif;background:#f3f5fc;color:#1e1b4b;display:flex;min-height:100vh}
a{text-decoration:none;color:inherit}small{color:#64748b}
aside{width:250px;flex:none;background:linear-gradient(180deg,#1e1b4b,#3730a3);color:#fff;padding:22px 14px;display:flex;flex-direction:column;gap:4px;position:sticky;top:0;height:100vh;overflow:auto}
aside small{color:#c7d2fe}.logo{display:flex;gap:11px;align-items:center;margin-bottom:22px;font-size:16px}.logo i{background:#facc15;border-radius:12px;padding:8px 10px;font-style:normal}
aside nav a{display:block;padding:11px 14px;border-radius:11px;margin-bottom:4px;color:#e0e7ff;transition:.15s}aside nav a:hover{background:rgba(255,255,255,.12)}
aside nav a.on{background:#fff;color:#312e81;font-weight:800;box-shadow:0 6px 16px rgba(0,0,0,.25)}
.profil{margin-top:auto;border-top:1px solid rgba(255,255,255,.18);padding-top:14px}.profil button{width:100%;margin-top:10px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25)}
.isi{flex:1;min-width:0}header{background:#fff;padding:18px 30px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;box-shadow:0 2px 12px rgba(30,27,75,.06)}header h1{font-size:22px;margin:0;font-weight:800}
main{padding:28px 30px;max-width:1200px;margin:auto}
.chip{display:inline-block;background:#e0e7ff;color:#3730a3;border-radius:20px;padding:4px 12px;font-size:12px;font-weight:700}.kuning{background:#fef08a!important;color:#713f12}
.kartu{background:#fff;border-radius:16px;padding:20px;margin-bottom:20px;overflow-x:auto;box-shadow:0 6px 22px rgba(49,46,129,.08);border:1px solid #e8eafd}.tabel{padding:0}
a.kartu:hover{transform:translateY(-2px);box-shadow:0 10px 26px rgba(49,46,129,.16)}a.kartu{transition:.15s}
table{width:100%;border-collapse:collapse}th{background:#eef0fe;color:#3730a3;font-size:12px;text-transform:uppercase;letter-spacing:.03em}th,td{padding:13px 16px;text-align:left;border-bottom:1px solid #eceefa}
tbody tr:hover{background:#f8f9ff}tr.sorot{background:#eef2ff;font-weight:700}tr.juara{background:#fef9c3}
input,select{font:inherit;padding:8px 10px;border:1px solid #cdd1ee;border-radius:9px;background:#fff;color:inherit;width:100%;min-width:74px}input:focus,select:focus{outline:3px solid #c7d2fe;border-color:#4f46e5}input.polos{border-color:transparent;background:transparent}
.btn,.profil button{font:inherit;font-weight:700;padding:10px 18px;border:1px solid transparent;border-radius:10px;background:linear-gradient(135deg,#4f46e5,#4338ca);color:#fff;cursor:pointer;display:inline-block}.btn:hover{filter:brightness(1.1)}
.btn.garis{background:#fff;color:#312e81;border-color:#cdd1ee}.ikon{border:0;background:#f1f3fe;border-radius:8px;cursor:pointer;font-size:15px;padding:6px 9px;margin-right:4px;display:inline-block}
.baris{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:16px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:18px;margin-bottom:20px}.grid .kartu{margin:0;border-top:4px solid #4f46e5}
.angka{font-size:30px;font-weight:800;display:block;line-height:1.3}
.pesan{background:#fef9c3;border:1px solid #eab308;border-radius:12px;padding:12px 16px}.sah{background:#dcfce7;border-color:#22c55e}
@media(max-width:800px){body{display:block}aside{width:auto;height:auto;position:static}main,header{padding:16px}}
@media print{aside,.noprint{display:none}body{background:#fff;display:block;-webkit-print-color-adjust:exact;print-color-adjust:exact}.kartu{box-shadow:none}}
</style></head><body>
<aside><div class="logo"><i>🎓</i><div><b>SPK Kuis</b><br><small>Metode SAW</small></div></div>
<nav>{% for ep,ik,label in [('dashboard','🏠','Dashboard'),('alternatif','🧩','Data Alternatif'),('kriteria','⚖️','Kriteria & Bobot'),('nilai','📝','Data Nilai'),('perhitungan','🧮','Proses Perhitungan'),('hasil','🏆','Hasil & Rekomendasi'),('verifikasi','✅','Verifikasi')] %}
<a href="{{url_for(ep)}}" class="{{'on' if request.endpoint==ep}}">{{ik}}&nbsp; {{label}}</a>{% endfor %}</nav>
<div class="profil"><b>{{session.user}}</b><br><small>Guru &amp; Admin</small>
<form method="post" action="{{url_for('logout')}}"><input type="hidden" name="csrf" value="{{session.csrf}}"><button>Keluar</button></form></div></aside>
<div class="isi"><header><div><h1>{% block judul %}{% endblock %}</h1><small>{% block sub %}{% endblock %}</small></div>
<div><span class="chip">Tahun Ajaran 2026/2027</span> <span class="chip kuning">43 Responden</span></div></header>
<main>{% for m in get_flashed_messages() %}<p class="pesan">{{m}}</p>{% endfor %}{% block isi %}{% endblock %}</main></div>
<script>
document.querySelectorAll('main form').forEach(f => {
  const bobot = f.querySelectorAll('input[name^=bobot_]');
  const nilai = f.querySelectorAll('input[name^=n_]');
  if (!bobot.length && !nilai.length) return;
  const angka = i => Number(i.value.trim().replace(',', '.'));
  const info = bobot.length ? f.querySelector('p.pesan') : f.appendChild(document.createElement('p'));
  const tombol = f.querySelectorAll('button.btn');
  f.addEventListener('input', () => {
    let salah = false, teks = '';
    if (bobot.length) {
      const total = [...bobot].reduce((t, i) => t + angka(i), 0);
      salah = !(Math.abs(total - 1) < 0.0001);
      teks = 'Total bobot: ' + total.toFixed(2).replace('.', ',') + (salah ? ' (harus 1,00)' : ' (valid)');
    } else {
      nilai.forEach(i => {
        const x = !(angka(i) >= 1 && angka(i) <= 5);
        i.style.borderColor = x ? '#dc2626' : '';
        i.style.background = x ? '#fee2e2' : '';
        salah = salah || x;
      });
      if (salah) teks = 'Nilai harus diisi dalam rentang 1 sampai 5.';
    }
    info.textContent = teks;
    info.style.cssText = salah ? 'background:#fee2e2;border:1px solid #dc2626;padding:11px;border-radius:9px' : '';
    tombol.forEach(b => { b.disabled = salah; b.style.opacity = salah ? .5 : 1; });
  });
});
</script>
</body></html>
'''

LOGIN = r'''<!doctype html>
<html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Masuk - SPK Kuis</title>
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:grid;place-items:center;padding:16px;font:14px/1.6 "Segoe UI",sans-serif;background:linear-gradient(135deg,#1e1b4b,#4338ca 60%,#0ea5e9);color:#1e1b4b}
.box{display:flex;flex-wrap:wrap;max-width:780px;width:100%;background:#fff;border-radius:22px;overflow:hidden;box-shadow:0 24px 60px rgba(0,0,0,.35)}
.info{flex:1 1 320px;padding:40px;background:linear-gradient(160deg,#312e81,#4f46e5);color:#fff}.info h1{font-size:26px;line-height:1.3}.info i{font-style:normal;font-size:44px}
form{flex:1 1 320px;padding:44px 40px}label{display:block;font-weight:600;margin-top:14px}
input{width:100%;padding:12px;border:1px solid #cdd1ee;border-radius:10px;font:inherit;margin-top:5px}input:focus{outline:3px solid #c7d2fe}
button{width:100%;margin-top:24px;padding:13px;border:0;border-radius:10px;background:#4f46e5;color:#fff;font:inherit;font-weight:700;cursor:pointer}
.pesan{background:#fee2e2;border:1px solid #dc2626;border-radius:10px;padding:10px}
</style></head><body><div class="box">
<div class="info"><i>🎓</i><h1>SPK Pemilihan Platform Kuis Interaktif</h1><p>Metode Simple Additive Weighting (SAW) untuk membantu guru memilih platform evaluasi pembelajaran.</p></div>
<form method="post"><h2>Selamat datang</h2>{% for m in get_flashed_messages() %}<p class="pesan">{{m}}</p>{% endfor %}
<input type="hidden" name="csrf" value="{{session.csrf}}">
<label>Username<input name="username" required autofocus></label><label>Password<input type="password" name="password" required></label>
<button>Masuk</button></form></div></body></html>
'''

AUTH = r'''# --- LOGIN ---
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


'''

s = baca("app.py")
for pola, baru in [
    (r'NAMA_DB = "[^"]*"', 'NAMA_DB = "spk_saw_final"'),
    (r"RESPONDEN = \d+", "RESPONDEN = 43"),
    (r"MANUAL = \{[^}]*\}", 'MANUAL = {"A1": 0.9760, "A2": 0.9982, "A3": 0.9501, "A4": 0.9601, "A5": 0.9407}'),
    (r"data = \[\[.*?\]\]", DATA),
]:
    s, n = re.subn(pola, lambda m: baru, s, count=1, flags=re.S)
    if not n:
        raise SystemExit(f"Gagal: bagian '{pola}' tidak ditemukan. Belum ada file yang diubah.")

# nama platform, keterangan, dan kriteria sesuai laporan
s = re.sub(r"platform = \[\n.*?\n    \]", lambda m: PLATFORM, s, count=1, flags=re.S)
s = s.replace("Kompatibilitas & Aksesibilitas", "Kompatibilitas dan Aksesibilitas").replace("Analitik & Laporan Hasil", "Analitik dan Laporan Hasil")
if "def login" not in s:
    s = s.replace("from flask import", "from werkzeug.security import check_password_hash, generate_password_hash\nfrom flask import", 1)
    s = s.replace('@app.route("/")\n', AUTH + '@app.route("/")\n', 1)
tulis("app.py", s)

Path("templates/base.html").rename("templates/base_lama.html") if not Path("templates/base_lama.html").exists() else None
tulis("templates/base.html", BASE)
tulis("templates/login.html", LOGIN)
tulis("templates/nilai.html", baca("templates/nilai.html").replace("18 responden", "43 responden"))
tulis("templates/dashboard.html", baca("templates/dashboard.html").replace("Guru penilai aktif", "Mahasiswa penilai"))
print("Selesai. Jalankan: venv\\Scripts\\python.exe app.py")
