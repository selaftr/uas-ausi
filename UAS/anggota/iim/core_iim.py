"""
cobit_core.py
Inti perhitungan Audit SI PMB Universitas Muria Kudus (COBIT 5).
Dipakai bersama oleh notebook Jupyter dan aplikasi Streamlit.
"""
import numpy as np
import pandas as pd

DOMAINS = {
    "EDM": "Evaluate, Direct and Monitor",
    "APO": "Align, Plan and Organize",
    "BAI": "Build, Acquire and Implement",
    "DSS": "Deliver, Service and Support",
    "MEA": "Monitor, Evaluate and Assess",
}

# (kode, domain, proses COBIT 5 terkait*, pertanyaan)
# *Pemetaan proses adalah usulan; sesuaikan dengan pemetaan di proposal/laporan Anda.
QUESTIONS = [
    ("Q01", "EDM", "EDM01", "Arah kebijakan dan tujuan pengelolaan SI PMB disampaikan jelas serta selaras dengan tujuan layanan penerimaan mahasiswa baru."),
    ("Q02", "EDM", "EDM02", "Investasi dan anggaran TI untuk pengembangan serta pemeliharaan SI PMB direncanakan dan dimanfaatkan secara efektif."),
    ("Q03", "EDM", "EDM03", "Pengawasan manajemen terhadap risiko operasional dan keamanan data pribadi calon mahasiswa dilakukan memadai."),
    ("Q04", "EDM", "EDM04", "Sumber daya TI (server, jaringan, perangkat lunak, SDM) pendukung PMB tersedia sesuai kebutuhan operasional."),
    ("Q05", "EDM", "EDM05", "Hasil pelaksanaan PMB, termasuk seleksi dan pelaporannya, disampaikan transparan dan dapat dipertanggungjawabkan."),
    ("Q06", "APO", "APO01", "Struktur organisasi dan pembagian tugas pengelola sistem, panitia PMB, dan petugas pendukung ditetapkan jelas."),
    ("Q07", "APO", "APO02", "Rencana pengembangan SI PMB disusun terarah untuk kebutuhan saat ini dan periode berikutnya."),
    ("Q08", "APO", "APO07", "Panitia PMB dan petugas helpdesk memperoleh pembekalan memadai untuk mengoperasikan sistem dan menangani kendala."),
    ("Q09", "APO", "APO12", "Risiko lonjakan pendaftar, gangguan layanan, dan ketidaksesuaian dokumen diidentifikasi dan diantisipasi dengan prosedur jelas."),
    ("Q10", "APO", "APO13", "Kebijakan keamanan informasi dan pengaturan hak akses data calon mahasiswa diterapkan konsisten."),
    ("Q11", "BAI", "BAI03", "Pengembangan/pembaruan fitur SI PMB berdasarkan kebutuhan pengguna dan tahapan terencana."),
    ("Q12", "BAI", "BAI08", "Dokumentasi teknis sistem dan panduan pendaftaran tersedia lengkap serta mudah dipahami."),
    ("Q13", "BAI", "BAI04", "Pengujian kapasitas sistem, server, dan jaringan dilakukan sebelum periode pendaftaran."),
    ("Q14", "BAI", "BAI06", "Perubahan fitur, alur pendaftaran, atau jalur seleksi dikelola lewat prosedur permintaan, persetujuan, dan pengujian."),
    ("Q15", "BAI", "BAI07", "UAT dan pengujian keamanan dilakukan sebelum sistem/fitur baru diterapkan."),
    ("Q16", "DSS", "DSS01", "Operasional pendaftaran, unggah berkas, verifikasi data, dan pembayaran berjalan lancar."),
    ("Q17", "DSS", "DSS02", "Helpdesk/kanal pengaduan PMB mudah diakses dan responsif."),
    ("Q18", "DSS", "DSS03", "Gangguan ditangani dengan mencari akar penyebab agar tidak berulang."),
    ("Q19", "DSS", "DSS04", "Pencadangan data pendaftar rutin dan ada prosedur pemulihan."),
    ("Q20", "DSS", "DSS05", "Kontrol keamanan operasional (koneksi aman, perlindungan server, kontrol akses) diterapkan."),
    ("Q21", "MEA", "MEA01", "Kinerja dan ketersediaan SI PMB dipantau berkala."),
    ("Q22", "MEA", "MEA02", "Pengendalian SI PMB dievaluasi berkala terhadap kesesuaian prosedur."),
    ("Q23", "MEA", "MEA03", "Pengelolaan SI PMB dievaluasi untuk kepatuhan terhadap ketentuan PMB dan perlindungan data pribadi."),
    ("Q24", "MEA", "MEA01", "Aktivitas penting sistem (login, perubahan data, verifikasi, hasil seleksi) tercatat dan dapat ditelusuri."),
    ("Q25", "MEA", "MEA02", "Temuan evaluasi, keluhan pengguna, dan rekomendasi perbaikan ditindaklanjuti dan dipantau."),
]

QDF = pd.DataFrame(QUESTIONS, columns=["kode", "domain", "proses", "pertanyaan"])
QCODES = QDF["kode"].tolist()

LEVEL_LABEL = {
    1: "1 - Sangat Buruk (Initial)",
    2: "2 - Buruk (Repeatable)",
    3: "3 - Cukup (Defined)",
    4: "4 - Baik (Managed)",
    5: "5 - Sangat Baik (Optimized)",
}
NA_TEXT = "tidak mengetahui"


def load_responses(df_raw: pd.DataFrame) -> pd.DataFrame:
    """Ubah ekspor Google Forms (CSV/Excel) menjadi tabel numerik Q01..Q25.
    'Tidak Mengetahui/Tidak Dapat Menilai' -> NaN (tidak dihitung)."""
    df = df_raw.copy()
    if all(c in df.columns for c in QCODES):
        out = df[QCODES]
    else:
        # ekspor Google Forms: kolom pertanyaan = 25 kolom terakhir (urut sesuai formulir)
        if df.shape[1] < 25:
            raise ValueError("Data harus punya minimal 25 kolom jawaban.")
        out = df.iloc[:, -25:].copy()
        out.columns = QCODES

    def conv(v):
        if pd.isna(v):
            return np.nan
        s = str(v).strip().lower()
        if s.startswith(NA_TEXT) or s in ("", "nan", "tm", "tidak mengetahui/tidak dapat menilai"):
            return np.nan
        try:
            x = float(s)
        except ValueError:
            return np.nan
        return x if 1 <= x <= 5 else np.nan

    return out.apply(lambda col: col.map(conv)).reset_index(drop=True)


def question_stats(resp: pd.DataFrame) -> pd.DataFrame:
    s = pd.DataFrame({
        "kode": QCODES,
        "domain": QDF["domain"],
        "proses": QDF["proses"],
        "n_valid": resp.count().values,
        "n_tidak_tahu": resp.isna().sum().values,
        "rata_rata": resp.mean().round(2).values,
        "std": resp.std().round(2).values,
    })
    s["level"] = s["rata_rata"].round().clip(1, 5).astype("Int64")
    return s


def domain_scores(resp: pd.DataFrame, target: float = 4.0) -> pd.DataFrame:
    """Skor domain = rata-rata seluruh jawaban valid pada domain tersebut."""
    rows = []
    for d, name in DOMAINS.items():
        cols = QDF.loc[QDF.domain == d, "kode"].tolist()
        vals = resp[cols].to_numpy().ravel()
        vals = vals[~np.isnan(vals)]
        score = float(vals.mean()) if vals.size else np.nan
        rows.append({
            "domain": d, "nama": name, "jumlah_butir": len(cols),
            "jawaban_valid": int(vals.size),
            "skor": round(score, 2),
            "level": int(np.clip(round(score), 1, 5)) if vals.size else None,
            "target": target,
            "gap": round(target - score, 2),
        })
    out = pd.DataFrame(rows)
    out["kategori"] = out["level"].map(LEVEL_LABEL)
    return out


def overall_score(resp: pd.DataFrame) -> float:
    v = resp.to_numpy().ravel()
    v = v[~np.isnan(v)]
    return round(float(v.mean()), 2)


def cronbach_alpha(resp: pd.DataFrame) -> float:
    """Alpha Cronbach pada responden yang menjawab lengkap (listwise)."""
    x = resp.dropna()
    k = x.shape[1]
    if len(x) < 2:
        return float("nan")
    var_items = x.var(axis=0, ddof=1).sum()
    var_total = x.sum(axis=1).var(ddof=1)
    return round(float(k / (k - 1) * (1 - var_items / var_total)), 3) if var_total else float("nan")


def priority_findings(stats: pd.DataFrame, threshold: float = 3.0) -> pd.DataFrame:
    """Butir di bawah ambang -> prioritas perbaikan (urut terendah)."""
    f = stats.merge(QDF[["kode", "pertanyaan"]], on="kode")
    return f[f["rata_rata"] < threshold].sort_values("rata_rata")[
        ["kode", "domain", "proses", "rata_rata", "pertanyaan"]]


def recommendation(domain: str, score: float, target: float) -> str:
    if score >= target:
        return "Pertahankan; lakukan evaluasi berkala agar level tidak turun."
    gap = target - score
    base = {
        "EDM": "Perkuat tata kelola: tetapkan kebijakan/arah SI PMB tertulis, alokasi anggaran, dan pelaporan hasil PMB ke pimpinan.",
        "APO": "Lengkapi perencanaan: struktur & uraian tugas, rencana pengembangan, manajemen risiko, dan kebijakan keamanan informasi.",
        "BAI": "Standarkan siklus pengembangan: dokumentasi, uji kapasitas, manajemen perubahan, serta UAT dan uji keamanan sebelum rilis.",
        "DSS": "Tingkatkan layanan operasional: helpdesk/SLA, analisis akar masalah, backup & DRP teruji, serta kontrol keamanan operasional.",
        "MEA": "Bangun pemantauan: monitoring ketersediaan, audit log, evaluasi kendali berkala, dan pelacakan tindak lanjut temuan.",
    }[domain]
    urgency = "Prioritas tinggi. " if gap >= 1 else "Prioritas sedang. "
    return urgency + base


def make_sample_data(n: int = 30, seed: int = 42) -> pd.DataFrame:
    """DATA SIMULASI untuk uji coba aplikasi — BUKAN hasil kuesioner asli."""
    rng = np.random.default_rng(seed)
    base = {"EDM": 3.3, "APO": 3.1, "BAI": 2.9, "DSS": 3.6, "MEA": 2.7}
    rows = []
    for _ in range(n):
        r = {}
        bias = rng.normal(0, 0.4)
        for kode, dom, *_ in QUESTIONS:
            v = int(np.clip(round(rng.normal(base[dom] + bias, 0.8)), 1, 5))
            r[kode] = "Tidak Mengetahui/Tidak Dapat Menilai" if rng.random() < 0.04 else v
        rows.append(r)
    return pd.DataFrame(rows)
