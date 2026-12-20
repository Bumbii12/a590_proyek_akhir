"""
Upload data ke Supabase (PostgreSQL) sebagai sumber data dashboard Metabase.

Cara pakai (PowerShell):
    $env:DATABASE_URL = "postgresql://postgres.xxxx:PASSWORD@aws-0-xxxx.pooler.supabase.com:5432/postgres"
    python load_to_supabase.py

Membuat dua tabel:
- students      : seluruh data mahasiswa + kolom bantu berlabel
- enrolled_risk : prediksi probabilitas dropout mahasiswa Enrolled
Nama kolom dibuat huruf kecil agar bisa di-query di PostgreSQL tanpa tanda kutip.
"""
import os

import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text

COURSE_MAP = {
    33: "Biofuel Production Tech", 171: "Animation & Multimedia", 8014: "Social Service (Evening)",
    9003: "Agronomy", 9070: "Communication Design", 9085: "Veterinary Nursing",
    9119: "Informatics Engineering", 9130: "Equinculture", 9147: "Management",
    9238: "Social Service", 9254: "Tourism", 9500: "Nursing", 9556: "Oral Hygiene",
    9670: "Advertising & Marketing", 9773: "Journalism & Comm.", 9853: "Basic Education",
    9991: "Management (Evening)",
}


def build_students():
    df = pd.read_csv("data_cleaned.csv")
    df["Gender_Label"] = df["Gender"].map({1: "Laki-laki", 0: "Perempuan"})
    df["Is_Dropout"] = (df["Status"] == "Dropout").astype(int)
    for s, a, e in [
        ("Sem1", "Curricular_units_1st_sem_approved", "Curricular_units_1st_sem_enrolled"),
        ("Sem2", "Curricular_units_2nd_sem_approved", "Curricular_units_2nd_sem_enrolled"),
    ]:
        df[f"{s}_Approved_Ratio"] = (df[a] / df[e].replace(0, np.nan)).round(3)
    df["Sem1_Grade_Zero"] = np.where(df["Curricular_units_1st_sem_grade"] == 0, "Nilai 0", "Ada nilai")
    df["Age_Group"] = df["Age_Group"].astype(str)
    df.insert(0, "Student_ID", range(1, len(df) + 1))
    return df


def build_enrolled_risk():
    r = pd.read_csv("mahasiswa_berisiko_dropout.csv")
    r["Course_Name"] = r["Course"].map(COURSE_MAP)
    r["Risk_Level"] = pd.cut(r["Prob_Dropout"], [-1, 0.4, 0.7, 1.01],
                             labels=["Rendah", "Sedang", "Tinggi"], right=False).astype(str)
    r.insert(0, "Student_Rank", range(1, len(r) + 1))
    return r


def main():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit('DATABASE_URL belum di-set. Jalankan: $env:DATABASE_URL = "postgresql://..."')

    engine = create_engine(url)
    for name, data in [("students", build_students()), ("enrolled_risk", build_enrolled_risk())]:
        data.columns = data.columns.str.lower()
        data.to_sql(name, engine, if_exists="replace", index=False, chunksize=500, method="multi")
        print(f"Tabel {name}: {len(data)} baris terunggah")

    with engine.connect() as con:
        print("Cek students    :", con.execute(text("SELECT COUNT(*) FROM students")).scalar(), "baris")
        print("Cek enrolled_risk:", con.execute(text("SELECT COUNT(*) FROM enrolled_risk")).scalar(), "baris")


if __name__ == "__main__":
    main()
