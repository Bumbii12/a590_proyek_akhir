"""
Prototype Sistem Deteksi Dini Dropout - Jaya Jaya Institut
Jalankan: streamlit run app.py
"""
import json
from pathlib import Path

import joblib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "model"

st.set_page_config(
    page_title="Deteksi Dini Dropout | Jaya Jaya Institut",
    page_icon="🎓",
    layout="wide",
)

COURSE_MAP = {
    33: "Biofuel Production Technologies",
    171: "Animation and Multimedia Design",
    8014: "Social Service (evening attendance)",
    9003: "Agronomy",
    9070: "Communication Design",
    9085: "Veterinary Nursing",
    9119: "Informatics Engineering",
    9130: "Equinculture",
    9147: "Management",
    9238: "Social Service",
    9254: "Tourism",
    9500: "Nursing",
    9556: "Oral Hygiene",
    9670: "Advertising and Marketing Management",
    9773: "Journalism and Communication",
    9853: "Basic Education",
    9991: "Management (evening attendance)",
}
MARITAL_MAP = {1: "Single", 2: "Married", 3: "Widower", 4: "Divorced", 5: "Facto union", 6: "Legally separated"}
STATUS_COLOR = {"Dropout": "#C0392B", "Graduate": "#2E7D32"}
LABELS = ["Graduate", "Dropout"]  # 0 = Graduate, 1 = Dropout


@st.cache_resource
def load_artifacts():
    model = joblib.load(MODEL_DIR / "best_model.joblib")
    features = joblib.load(MODEL_DIR / "feature_columns.joblib")
    defaults = json.loads((MODEL_DIR / "default_values.json").read_text())
    return model, features, defaults


model, FEATURES, DEFAULTS = load_artifacts()


def risk_level(p):
    if p >= 0.7:
        return "Tinggi", "#C0392B", "Segera jadwalkan konseling dengan dosen wali dan cek status pembayaran UKT."
    if p >= 0.4:
        return "Sedang", "#E67E22", "Masukkan ke daftar pemantauan dan tawarkan bimbingan akademik/tutor sebaya."
    return "Rendah", "#2E7D32", "Pemantauan rutin setiap akhir semester sudah cukup."


def predict(df_input: pd.DataFrame) -> pd.DataFrame:
    X = df_input[FEATURES]
    p_drop = model.predict_proba(X)[:, 1]
    out = pd.DataFrame({"Prob_Graduate": 1 - p_drop, "Prob_Dropout": p_drop}, index=df_input.index)
    out["Prediksi_Status"] = pd.Series(p_drop, index=df_input.index).ge(0.5).map({True: "Dropout", False: "Graduate"})
    return out


def gauge(p):
    level, color, _ = risk_level(p)
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=p * 100,
            number={"suffix": "%", "font": {"size": 40}},
            title={"text": f"Risiko Dropout: <b>{level}</b>"},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": color},
                "steps": [
                    {"range": [0, 40], "color": "#E8F5E9"},
                    {"range": [40, 70], "color": "#FFF3E0"},
                    {"range": [70, 100], "color": "#FDECEA"},
                ],
            },
        )
    )
    fig.update_layout(height=280, margin=dict(l=20, r=20, t=60, b=10))
    return fig


# ---------------- Sidebar ----------------
st.sidebar.title("🎓 Jaya Jaya Institut")
st.sidebar.caption("Sistem deteksi dini mahasiswa berisiko dropout")
page = st.sidebar.radio("Menu", ["Prediksi Individu", "Prediksi Batch (CSV)", "Tentang Model"])
st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Ambang risiko**\n\n"
    "🔴 Tinggi: ≥ 70%\n\n"
    "🟠 Sedang: 40–69%\n\n"
    "🟢 Rendah: < 40%"
)

# ---------------- Prediksi Individu ----------------
if page == "Prediksi Individu":
    st.title("Prediksi Risiko Dropout Mahasiswa")
    st.write(
        "Isi data mahasiswa di bawah ini. Fitur yang tidak ditampilkan otomatis diisi dengan nilai "
        "median/modus dari data historis."
    )

    with st.form("form_mahasiswa"):
        st.subheader("1. Profil Mahasiswa")
        c1, c2, c3 = st.columns(3)
        course = c1.selectbox("Program studi", list(COURSE_MAP), index=list(COURSE_MAP).index(9500),
                              format_func=lambda k: COURSE_MAP[k])
        age = c2.number_input("Usia saat mendaftar", 17, 70, 19)
        gender = c3.radio("Jenis kelamin", [0, 1], format_func=lambda v: "Perempuan" if v == 0 else "Laki-laki",
                          horizontal=True)
        c1, c2, c3 = st.columns(3)
        attendance = c1.radio("Waktu kuliah", [1, 0], format_func=lambda v: "Siang" if v == 1 else "Malam",
                              horizontal=True)
        marital = c2.selectbox("Status pernikahan", list(MARITAL_MAP), format_func=lambda k: MARITAL_MAP[k])
        admission = c3.number_input("Nilai masuk (0–200)", 0.0, 200.0, 126.0, step=0.1)
        c1, c2 = st.columns(2)
        displaced = c1.checkbox("Mahasiswa perantau (displaced)", value=True)
        international = c2.checkbox("Mahasiswa internasional", value=False)

        st.subheader("2. Kondisi Finansial")
        c1, c2, c3 = st.columns(3)
        tuition = c1.radio("UKT dibayar tepat waktu?", [1, 0], format_func=lambda v: "Ya" if v else "Tidak (menunggak)",
                           horizontal=True)
        scholarship = c2.radio("Penerima beasiswa?", [0, 1], format_func=lambda v: "Ya" if v else "Tidak",
                               horizontal=True)
        debtor = c3.radio("Memiliki utang?", [0, 1], format_func=lambda v: "Ya" if v else "Tidak", horizontal=True)

        st.subheader("3. Performa Akademik")
        s1, s2 = st.columns(2)
        with s1:
            st.markdown("**Semester 1**")
            s1_enr = st.number_input("SKS/mata kuliah diambil (sem 1)", 0, 30, 6)
            s1_eval = st.number_input("Jumlah evaluasi (sem 1)", 0, 50, 8)
            s1_app = st.number_input("Mata kuliah lulus (sem 1)", 0, 30, 5)
            s1_grade = st.number_input("Rata-rata nilai (sem 1, 0–20)", 0.0, 20.0, 12.0, step=0.1)
        with s2:
            st.markdown("**Semester 2**")
            s2_enr = st.number_input("SKS/mata kuliah diambil (sem 2)", 0, 30, 6)
            s2_eval = st.number_input("Jumlah evaluasi (sem 2)", 0, 50, 8)
            s2_app = st.number_input("Mata kuliah lulus (sem 2)", 0, 30, 5)
            s2_grade = st.number_input("Rata-rata nilai (sem 2, 0–20)", 0.0, 20.0, 12.0, step=0.1)

        submitted = st.form_submit_button("🔍 Prediksi", width="stretch", type="primary")

    if submitted:
        row = dict(DEFAULTS)
        row.update({
            "Course": course,
            "Age_at_enrollment": age,
            "Gender": gender,
            "Daytime_evening_attendance": attendance,
            "Marital_status": marital,
            "Admission_grade": admission,
            "Displaced": int(displaced),
            "International": int(international),
            "Tuition_fees_up_to_date": tuition,
            "Scholarship_holder": scholarship,
            "Debtor": debtor,
            "Curricular_units_1st_sem_enrolled": s1_enr,
            "Curricular_units_1st_sem_evaluations": s1_eval,
            "Curricular_units_1st_sem_approved": s1_app,
            "Curricular_units_1st_sem_grade": s1_grade,
            "Curricular_units_2nd_sem_enrolled": s2_enr,
            "Curricular_units_2nd_sem_evaluations": s2_eval,
            "Curricular_units_2nd_sem_approved": s2_app,
            "Curricular_units_2nd_sem_grade": s2_grade,
        })
        res = predict(pd.DataFrame([row])).iloc[0]
        p_drop = res["Prob_Dropout"]
        level, color, advice = risk_level(p_drop)

        st.markdown("---")
        st.subheader("Hasil Prediksi")
        g, info = st.columns([1, 1])
        g.plotly_chart(gauge(p_drop), width="stretch")
        with info:
            pred = res["Prediksi_Status"]
            st.markdown(
                f"<div style='padding:16px;border-radius:10px;background:{STATUS_COLOR[pred]}1A;"
                f"border-left:6px solid {STATUS_COLOR[pred]}'>"
                f"Prediksi status: <b style='font-size:1.4em;color:{STATUS_COLOR[pred]}'>{pred}</b></div>",
                unsafe_allow_html=True,
            )
            probs = pd.DataFrame({"Status": LABELS, "Probabilitas": [res[f"Prob_{c}"] for c in LABELS]})
            fig = go.Figure(go.Bar(
                x=probs["Probabilitas"] * 100, y=probs["Status"], orientation="h",
                marker_color=[STATUS_COLOR[c] for c in probs["Status"]],
                text=[f"{v*100:.1f}%" for v in probs["Probabilitas"]], textposition="auto",
            ))
            fig.update_layout(height=200, margin=dict(l=10, r=10, t=20, b=10), xaxis_title="Probabilitas (%)",
                              xaxis_range=[0, 100])
            st.plotly_chart(fig, width="stretch")

        st.markdown(f"**Rekomendasi tindakan:** {advice}")
        flags = []
        if tuition == 0:
            flags.append("UKT menunggak (historis: 86,6% dropout)")
        if debtor == 1:
            flags.append("Memiliki utang (historis: 62,0% dropout)")
        if s1_grade == 0 or s2_grade == 0:
            flags.append("Ada semester dengan nilai 0 (historis: ≥79% dropout)")
        if s2_enr > 0 and s2_app / s2_enr < 0.5:
            flags.append("Lulus kurang dari separuh mata kuliah semester 2")
        if age > 25:
            flags.append("Usia masuk di atas 25 tahun (historis: >50% dropout)")
        if flags:
            st.warning("**Faktor risiko yang terdeteksi:**\n\n" + "\n".join(f"- {f}" for f in flags))
        else:
            st.success("Tidak ada faktor risiko utama yang terdeteksi.")

# ---------------- Prediksi Batch ----------------
elif page == "Prediksi Batch (CSV)":
    st.title("Prediksi Batch dari File CSV")
    st.write(
        "Unggah file CSV dengan format kolom yang sama seperti dataset `students_performance` "
        "(separator `;` atau `,`). Kolom `Status` boleh ada atau tidak."
    )
    template = pd.DataFrame([DEFAULTS])[FEATURES]
    st.download_button("⬇️ Unduh template CSV", template.to_csv(index=False, sep=";"),
                       file_name="template_mahasiswa.csv", mime="text/csv")

    file = st.file_uploader("Unggah CSV", type="csv")
    if file is not None:
        raw = file.getvalue().decode("utf-8", errors="ignore")
        sep = ";" if raw.splitlines()[0].count(";") > raw.splitlines()[0].count(",") else ","
        file.seek(0)
        data = pd.read_csv(file, sep=sep)
        data.columns = data.columns.str.strip()
        missing = [c for c in FEATURES if c not in data.columns]
        if missing:
            st.error(f"Kolom berikut tidak ditemukan: {missing}")
        else:
            hasil = pd.concat([data, predict(data)], axis=1)
            hasil["Tingkat_Risiko"] = hasil["Prob_Dropout"].apply(lambda p: risk_level(p)[0])
            hasil = hasil.sort_values("Prob_Dropout", ascending=False)

            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Total mahasiswa", len(hasil))
            k2.metric("Prediksi Dropout", int((hasil["Prediksi_Status"] == "Dropout").sum()))
            k3.metric("Risiko tinggi (≥70%)", int((hasil["Tingkat_Risiko"] == "Tinggi").sum()))
            k4.metric("Rata-rata prob. dropout", f"{hasil['Prob_Dropout'].mean()*100:.1f}%")

            vc = hasil["Tingkat_Risiko"].value_counts().reindex(["Tinggi", "Sedang", "Rendah"]).fillna(0)
            fig = go.Figure(go.Bar(x=vc.index, y=vc.values, marker_color=["#C0392B", "#E67E22", "#2E7D32"],
                                   text=vc.values.astype(int), textposition="outside"))
            fig.update_layout(height=300, title="Jumlah mahasiswa per tingkat risiko", yaxis_title="Jumlah",
                              margin=dict(t=50, b=10))
            st.plotly_chart(fig, width="stretch")

            show_cols = ["Course", "Age_at_enrollment", "Tuition_fees_up_to_date", "Scholarship_holder",
                         "Curricular_units_1st_sem_approved", "Curricular_units_2nd_sem_approved",
                         "Prediksi_Status", "Prob_Dropout", "Tingkat_Risiko"]
            view = hasil[show_cols].copy()
            view["Course"] = view["Course"].map(COURSE_MAP).fillna(view["Course"])
            st.dataframe(view.style.format({"Prob_Dropout": "{:.1%}"}), width="stretch", height=400)
            st.download_button("⬇️ Unduh hasil prediksi", hasil.to_csv(index=False),
                               file_name="hasil_prediksi_dropout.csv", mime="text/csv")

# ---------------- Tentang Model ----------------
else:
    st.title("Tentang Model")
    st.markdown(
        """
Model yang digunakan adalah **Logistic Regression** (scikit-learn) untuk klasifikasi **biner**
(*Dropout* vs *Graduate*), dibungkus dalam satu `Pipeline` bersama preprocessing (*StandardScaler* untuk
fitur numerik dan *One-Hot Encoding* untuk fitur kategorikal). Model dilatih hanya dengan mahasiswa yang
hasil akhirnya sudah diketahui (3.630 mahasiswa), lalu dipakai untuk menilai risiko mahasiswa yang masih
aktif. Model dipilih dari tiga kandidat (Logistic Regression, Random Forest, Gradient Boosting) berdasarkan
skor F1 kelas Dropout hasil *cross-validation*.

| Metrik (data uji, 726 mahasiswa) | Nilai |
|---|---|
| Akurasi | 93,3% |
| Precision Dropout | 0,907 |
| Recall Dropout | 0,923 |
| F1 Dropout | 0,915 |
| ROC-AUC | 0,976 |

**Faktor paling berpengaruh:** jumlah mata kuliah yang lulus di semester 2 dan 1, status pembayaran UKT,
status utang, serta program studi.

**Keterbatasan:** model hanya mengenal pola mahasiswa yang lulus atau *dropout*, sehingga mahasiswa dengan
performa menengah cenderung mendapat probabilitas di tengah. Hasil prediksi sebaiknya dipakai sebagai alat
bantu prioritas konseling, bukan keputusan final.
"""
    )
