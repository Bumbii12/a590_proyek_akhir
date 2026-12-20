-- Query untuk dashboard Metabase "Monitoring Dropout Mahasiswa - Jaya Jaya Institut"
-- Database: PostgreSQL (Supabase), tabel: students, enrolled_risk
-- Setiap blok = 1 question (New > SQL query). Judul kartu ditulis sebagai kalimat insight.
-- Alur cerita dashboard: Permulaan (konteks) -> Pertengahan (faktor pemicu) -> Akhir (siapa yang perlu dibantu)

-- ===================== PERMULAAN: KONTEKS =====================

-- [Q1] Dropout Rate (%)  (Number, suffix "%")
-- Judul: "Dropout Rate"
SELECT ROUND(AVG(is_dropout) * 100, 2) AS dropout_rate FROM students;

-- [Q2] Total Mahasiswa  (Number)
-- Judul: "Total Mahasiswa"
SELECT COUNT(*) AS total_mahasiswa FROM students;

-- [Q3] Graduate Rate (%)  (Number, suffix "%")
-- Judul: "Graduate Rate"
SELECT ROUND(AVG(CASE WHEN status = 'Graduate' THEN 1 ELSE 0 END) * 100, 2) AS graduate_rate FROM students;

-- [Q4] Mahasiswa Aktif Berisiko Tinggi  (Number)
-- Judul: "Mahasiswa Aktif Berisiko Tinggi (prob. >= 70%)"
SELECT COUNT(*) AS enrolled_risiko_tinggi FROM enrolled_risk WHERE risk_level = 'Tinggi';

-- [Q5] Distribusi Status Mahasiswa  (Pie, warna: Dropout merah, lainnya abu-abu)
-- Judul: "1 dari 3 Mahasiswa Dropout"
SELECT status, COUNT(*) AS jumlah FROM students GROUP BY status ORDER BY jumlah DESC;

-- ===================== PERTENGAHAN: APA PEMICUNYA? =====================

-- [Q6] Faktor Finansial  (Bar, X = kategori, Y = dropout_rate)
-- Judul: "Menunggak UKT: 86,6% Dropout"
-- Deskripsi: n = Menunggak 528, Lancar 3.896, Berutang 503, Tidak berutang 3.921, Beasiswa 1.099, Non-beasiswa 3.325
SELECT kategori, dropout_rate
FROM (
    SELECT CASE tuition_status WHEN 'Menunggak' THEN 'Menunggak UKT' ELSE 'UKT lancar' END AS kategori,
           ROUND(AVG(is_dropout) * 100, 1) AS dropout_rate
    FROM students GROUP BY tuition_status
    UNION ALL
    SELECT CASE debtor_label WHEN 'Memiliki Utang' THEN 'Berutang' ELSE 'Tidak berutang' END,
           ROUND(AVG(is_dropout) * 100, 1)
    FROM students GROUP BY debtor_label
    UNION ALL
    SELECT CASE scholarship WHEN 'Beasiswa' THEN 'Beasiswa' ELSE 'Non-beasiswa' END,
           ROUND(AVG(is_dropout) * 100, 1)
    FROM students GROUP BY scholarship
) t
ORDER BY dropout_rate DESC;

-- [Q7] Nilai Semester 1 = 0 vs Ada Nilai  (Bar, X = nilai_sem1, breakout = status, Y = jumlah, Stack 100%)
-- Judul: "Nilai 0 di Semester 1: 79% Dropout"
-- Deskripsi: n = Nilai 0: 718 mahasiswa, Ada nilai: 3.706 mahasiswa
SELECT sem1_grade_zero AS nilai_sem1, status, COUNT(*) AS jumlah
FROM students GROUP BY sem1_grade_zero, status ORDER BY sem1_grade_zero DESC, status;

-- [Q8] Rata-rata Mata Kuliah Lulus per Status  (Bar, 2 series)
-- Judul: "Dropout Paling Sedikit Lulus Matkul"
SELECT status,
       ROUND(AVG(curricular_units_1st_sem_approved), 2) AS "Semester 1",
       ROUND(AVG(curricular_units_2nd_sem_approved), 2) AS "Semester 2"
FROM students GROUP BY status
ORDER BY CASE status WHEN 'Dropout' THEN 1 WHEN 'Enrolled' THEN 2 ELSE 3 END;

-- [Q9] Dropout Rate per Kelompok Usia Masuk  (Bar)
-- Judul: "Usia Masuk >25 Tahun: Risiko Melonjak"
-- Deskripsi: n = 17-20: 2.551, 21-25: 828, 26-30: 383, 31-40: 437, 40+: 225
SELECT age_group AS kelompok_usia, ROUND(AVG(is_dropout) * 100, 1) AS dropout_rate
FROM students GROUP BY age_group ORDER BY age_group;

-- [Q10] Dropout Rate per Program Studi  (Row)
-- Judul: "Dropout Rate per Program Studi"
-- Deskripsi: Biofuel Production Tech hanya 12 mahasiswa, interpretasikan dengan hati-hati.
SELECT CONCAT(course_name, ' (n=', COUNT(*), ')') AS program_studi, ROUND(AVG(is_dropout) * 100, 1) AS dropout_rate
FROM students GROUP BY course_name ORDER BY dropout_rate DESC;

-- [Q11] Waktu Kuliah & Gender  (Bar)
-- Judul: "Kelas Malam & Laki-laki Lebih Rentan"
-- Deskripsi: n = Laki-laki 1.556, Perempuan 2.868, Kelas malam 483, Kelas siang 3.941
SELECT kategori, dropout_rate
FROM (
    SELECT CASE attendance WHEN 'Malam' THEN 'Kelas malam' ELSE 'Kelas siang' END AS kategori,
           ROUND(AVG(is_dropout) * 100, 1) AS dropout_rate
    FROM students GROUP BY attendance
    UNION ALL
    SELECT gender_label, ROUND(AVG(is_dropout) * 100, 1) FROM students GROUP BY gender_label
) t
ORDER BY dropout_rate DESC;

-- ===================== AKHIR: SIAPA YANG PERLU DIBANTU? =====================

-- [Q12] Sebaran Tingkat Risiko Mahasiswa Aktif  (Pie, warna: Tinggi merah, Sedang oranye, Rendah abu-abu)
-- Judul: "247 dari 794 Mahasiswa Aktif Berisiko Tinggi"
-- Deskripsi: Hasil prediksi model untuk mahasiswa Enrolled. Tinggi >= 70%, Sedang 40-69%, Rendah < 40%.
SELECT risk_level AS tingkat_risiko, COUNT(*) AS jumlah
FROM enrolled_risk
GROUP BY risk_level
ORDER BY CASE risk_level WHEN 'Tinggi' THEN 1 WHEN 'Sedang' THEN 2 ELSE 3 END;

-- [Q13] Daftar Prioritas Konseling  (Table)
-- Judul: "Prioritas Konseling: 20 Risiko Tertinggi"
SELECT student_rank AS peringkat,
       course_name AS program_studi,
       age_at_enrollment AS usia,
       CASE tuition_fees_up_to_date WHEN 1 THEN 'Lancar' ELSE 'Menunggak' END AS status_ukt,
       curricular_units_1st_sem_approved AS lulus_sem1,
       curricular_units_2nd_sem_approved AS lulus_sem2,
       ROUND((prob_dropout * 100)::numeric, 1) AS prob_dropout_pct,
       risk_level AS tingkat_risiko
FROM enrolled_risk
ORDER BY student_rank
LIMIT 20;
