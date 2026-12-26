"""Membuat dataset simulasi hasil kuesioner penilaian COBIT 2019 (PT Nusantara Logistik Prima)."""
import numpy as np, pandas as pd
rng = np.random.default_rng(2026)

L1 = {
 "EDM05": ["Pemangku kepentingan utama TI diidentifikasi",
           "Kebutuhan pelaporan kepada pemangku kepentingan dikomunikasikan",
           "Laporan kinerja TI disampaikan ke manajemen secara berkala"],
 "APO13": ["Kebijakan keamanan informasi ditetapkan",
           "Risiko keamanan informasi diidentifikasi",
           "Rencana penanganan risiko keamanan disusun"],
 "BAI09": ["Inventaris aset TI (perangkat keras & lunak) dicatat",
           "Pemilik/penanggung jawab aset ditetapkan",
           "Lisensi perangkat lunak dilacak dan dipantau"],
 "DSS05": ["Perlindungan endpoint (antivirus & patching) diterapkan",
           "Hak akses pengguna dikelola dan ditinjau",
           "Insiden keamanan dipantau dan dicatat"],
 "MEA03": ["Persyaratan hukum/regulasi terkait TI diidentifikasi",
           "Kepatuhan terhadap regulasi dievaluasi secara berkala",
           "Temuan ketidakpatuhan dilaporkan ke manajemen"],
}
GEN = {
 2: ["Proses {p} direncanakan dan kinerjanya dipantau",
     "Peran dan tanggung jawab proses {p} ditetapkan dan didokumentasikan",
     "Hasil kerja (work product) proses {p} dikelola dan ditinjau kualitasnya"],
 3: ["Proses {p} mengikuti standar proses organisasi yang terdokumentasi",
     "Sumber daya dan kompetensi untuk proses {p} didefinisikan dan disediakan",
     "Proses {p} disesuaikan (tailoring) dari standar organisasi"],
 4: ["Proses {p} diukur dengan metrik kuantitatif",
     "Hasil pengukuran proses {p} dianalisis untuk mengendalikan kinerja",
     "Batas kinerja/target proses {p} ditetapkan dan dipantau"],
 5: ["Perbaikan berkelanjutan proses {p} direncanakan",
     "Inovasi proses {p} dievaluasi dan diadopsi",
     "Analisis akar masalah proses {p} dilakukan secara rutin"],
}
# profil rating per level (simulasi kondisi eksisting)
PROFILE = {
 "EDM05": {1:"F",2:"L",3:"P",4:"N",5:"N"},
 "APO13": {1:"F",2:"L",3:"P",4:"N",5:"N"},
 "BAI09": {1:"F",2:"F",3:"L",4:"P",5:"N"},
 "DSS05": {1:"F",2:"F",3:"P",4:"N",5:"N"},
 "MEA03": {1:"L",2:"P",3:"N",4:"N",5:"N"},
}
MEAN = {"N":8,"P":33,"L":68,"F":92}
rows=[]
for p, prof in PROFILE.items():
    for lvl in range(1,6):
        acts = L1[p] if lvl==1 else [a.format(p=p) for a in GEN[lvl]]
        for i,a in enumerate(acts,1):
            s = np.clip(rng.normal(MEAN[prof[lvl]], 4), 0, 100)
            rows.append({"process":p,"level":lvl,"activity_id":f"{p}-L{lvl}-{i}","activity":a,"score":round(float(s),1)})
pd.DataFrame(rows).to_csv("data_assessment.csv", index=False)
print(len(rows),"baris")
