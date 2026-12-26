"""
Aplikasi Streamlit - Audit SI PMB Universitas Muria Kudus (COBIT 5)
Jalankan:  streamlit run app.py
"""
import io
import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

FOLDER = Path(__file__).parent
sys.path.insert(0, str(FOLDER))
import core_iim as cc

st.set_page_config(page_title="Audit SI PMB - COBIT 5", page_icon="📊", layout="wide")
st.title("📊 Audit Sistem Informasi PMB — COBIT 5")
st.caption("Universitas Muria Kudus · Domain EDM, APO, BAI, DSS, MEA")

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("Data & Pengaturan")
    up = st.file_uploader("Unggah hasil kuesioner (CSV / XLSX)", type=["csv", "xlsx"])
    use_sample = st.checkbox("Pakai data simulasi (demo)", value=up is None)
    target = st.slider("Level target (to-be)", 1.0, 5.0, 4.0, 0.5)
    threshold = st.slider("Ambang temuan prioritas (rata-rata <)", 1.0, 5.0, 3.0, 0.5)
    st.info("Jawaban 'Tidak Mengetahui/Tidak Dapat Menilai' otomatis dikeluarkan dari perhitungan.")

if up is not None and not use_sample:
    raw = pd.read_excel(up) if up.name.endswith("xlsx") else pd.read_csv(up)
    sumber = f"File: {up.name}"
else:
    raw = cc.make_sample_data()
    sumber = "⚠️ DATA SIMULASI — bukan hasil kuesioner asli"

try:
    resp = cc.load_responses(raw)
except Exception as e:
    st.error(f"Gagal membaca data: {e}")
    st.stop()

stats = cc.question_stats(resp)
dom = cc.domain_scores(resp, target)
overall = cc.overall_score(resp)
alpha = cc.cronbach_alpha(resp)

if "SIMULASI" in sumber:
    st.warning(sumber)
else:
    st.success(sumber)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Responden", len(resp))
c2.metric("Skor keseluruhan", overall)
c3.metric("Level keseluruhan", cc.LEVEL_LABEL[int(round(overall))])
c4.metric("Cronbach's α", alpha)

tab1, tab2, tab3, tab4 = st.tabs(["Ringkasan Domain", "Detail Per Butir", "Temuan & Rekomendasi", "Data"])

with tab1:
    left, right = st.columns(2)
    fig = px.bar(dom, x="domain", y="skor", text="skor", range_y=[0, 5],
                 color="skor", color_continuous_scale="RdYlGn", range_color=[1, 5],
                 title="Skor Rata-rata per Domain")
    fig.add_hline(y=target, line_dash="dash", annotation_text=f"Target {target}")
    left.plotly_chart(fig, width="stretch")

    radar = go.Figure()
    radar.add_trace(go.Scatterpolar(r=dom["skor"].tolist() + [dom["skor"].iloc[0]],
                                    theta=dom["domain"].tolist() + [dom["domain"].iloc[0]],
                                    fill="toself", name="As-is"))
    radar.add_trace(go.Scatterpolar(r=[target] * 6, theta=dom["domain"].tolist() + [dom["domain"].iloc[0]],
                                    name="To-be", line=dict(dash="dash")))
    radar.update_layout(polar=dict(radialaxis=dict(range=[0, 5])), title="Radar As-is vs To-be")
    right.plotly_chart(radar, width="stretch")

    st.dataframe(dom[["domain", "nama", "jumlah_butir", "jawaban_valid", "skor", "kategori", "target", "gap"]],
                 width="stretch", hide_index=True)

with tab2:
    pilih = st.multiselect("Filter domain", list(cc.DOMAINS), default=list(cc.DOMAINS))
    d = stats[stats.domain.isin(pilih)].merge(cc.QDF[["kode", "pertanyaan"]], on="kode")
    fig2 = px.bar(d, x="kode", y="rata_rata", color="domain", range_y=[0, 5], text="rata_rata",
                  title="Rata-rata per Butir Pertanyaan")
    fig2.add_hline(y=target, line_dash="dash")
    st.plotly_chart(fig2, width="stretch")
    st.dataframe(d, width="stretch", hide_index=True)

with tab3:
    st.subheader("Butir prioritas perbaikan")
    pf = cc.priority_findings(stats, threshold)
    if pf.empty:
        st.success("Tidak ada butir di bawah ambang.")
    else:
        st.dataframe(pf, width="stretch", hide_index=True)
    st.subheader("Rekomendasi per domain")
    for _, r in dom.iterrows():
        st.markdown(f"**{r['domain']} — {r['nama']}** (skor {r['skor']}, gap {r['gap']})  \n"
                    f"{cc.recommendation(r['domain'], r['skor'], target)}")

with tab4:
    st.dataframe(resp, width="stretch")
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        resp.to_excel(xw, sheet_name="Data", index=False)
        stats.to_excel(xw, sheet_name="Per Butir", index=False)
        dom.to_excel(xw, sheet_name="Per Domain", index=False)
    st.download_button("⬇️ Unduh hasil (Excel)", buf.getvalue(), "hasil_audit_cobit.xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
