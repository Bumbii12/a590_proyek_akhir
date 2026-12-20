# Proyek Akhir: Menyelesaikan Permasalahan Institusi Pendidikan (Jaya Jaya Institut)

- **Nama:** Ulfa Stevi Juliana
- **Email:** steviulpa@gmail.com
- **Username Dicoding:** ulfasj

## Business Understanding

Jaya Jaya Institut adalah institusi pendidikan tinggi yang berdiri sejak tahun 2000 dan telah menghasilkan banyak lulusan dengan reputasi baik. Namun, cukup banyak mahasiswanya yang tidak menyelesaikan pendidikan (*dropout*). Dari 4.424 data mahasiswa, **1.421 mahasiswa (32,12%) berstatus Dropout**, artinya sekitar 1 dari 3 mahasiswa berhenti sebelum lulus.

Tingkat *dropout* yang tinggi merugikan institusi dari sisi reputasi, akreditasi, dan pendapatan, sekaligus merugikan mahasiswa itu sendiri. Karena itu, Jaya Jaya Institut ingin mendeteksi sedini mungkin mahasiswa yang berpotensi *dropout* agar bisa diberi bimbingan khusus.

### Permasalahan Bisnis

1. Faktor apa saja yang paling berpengaruh terhadap keputusan mahasiswa untuk *dropout*?
2. Bagaimana cara mendeteksi lebih awal mahasiswa aktif (*Enrolled*) yang berisiko *dropout*?
3. Bagaimana pihak institusi dapat memantau performa dan risiko *dropout* mahasiswa secara berkala dan mudah dipahami?

### Cakupan Proyek

1. **Data understanding & EDA** terhadap dataset *students' performance* untuk menemukan faktor-faktor yang berkaitan dengan *dropout* (finansial, akademik, usia, program studi, dan lainnya).
2. **Pembuatan model *machine learning*** klasifikasi biner (Dropout vs Graduate) dengan membandingkan Logistic Regression, Random Forest, dan Gradient Boosting. Model dilatih pada mahasiswa yang hasil akhirnya sudah diketahui, lalu dipakai untuk memprediksi risiko mahasiswa yang masih aktif (Enrolled).
3. **Business dashboard** menggunakan Metabase untuk memonitor tingkat *dropout* dan faktor-faktor utamanya.
4. **Prototype sistem *machine learning*** berbasis Streamlit untuk memprediksi risiko *dropout* per mahasiswa maupun secara *batch* (CSV), yang di-*deploy* ke Streamlit Community Cloud.
5. **Kesimpulan dan rekomendasi *action items*** bagi Jaya Jaya Institut.

### Persiapan

Sumber data: [Students' Performance - Dicoding Dataset](https://github.com/dicodingacademy/dicoding_dataset/tree/main/students_performance) (`data.csv`, separator `;`, 4.424 baris × 37 kolom).

Setup environment (Python 3.12 direkomendasikan):

```bash
# 1. Buat dan aktifkan virtual environment
python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Opsional) Jalankan ulang notebook
pip install jupyter
jupyter notebook notebook.ipynb
```

Struktur berkas:

```
submission
├── model/
│   ├── best_model.joblib          # Pipeline (preprocessing + Logistic Regression)
│   ├── feature_columns.joblib     # urutan kolom fitur
│   └── default_values.json        # nilai default fitur untuk form Streamlit
├── notebook.ipynb                 # analisis & modeling lengkap
├── app.py                         # prototype Streamlit
├── data.csv                       # dataset asli
├── data_cleaned.csv               # data berlabel untuk dashboard
├── mahasiswa_berisiko_dropout.csv # prediksi risiko mahasiswa Enrolled
├── load_to_supabase.py            # memuat data ke Supabase (PostgreSQL) untuk Metabase
├── metabase_queries.sql           # query seluruh chart dashboard
├── metabase.db.mv.db              # ekspor dashboard Metabase
├── ulfasj-dashboard1.jpg          # screenshot dashboard (bagian atas)
├── ulfasj-dashboard2.jpg          # screenshot dashboard (bagian bawah)
├── requirements.txt
└── README.md
```

## Business Dashboard

Dashboard **"Monitoring Dropout Mahasiswa - Jaya Jaya Institut"** dibuat dengan **Metabase** dan sumber data **Supabase (PostgreSQL)** berisi tabel `students` (4.424 baris) dan `enrolled_risk` (794 baris hasil prediksi model). Data dimuat ke Supabase dengan script `load_to_supabase.py`, dan seluruh query chart tersedia di `metabase_queries.sql`. Screenshot dashboard: `ulfasj-dashboard1.jpg` dan `ulfasj-dashboard2.jpg`.

Dashboard disusun mengikuti alur *data storytelling* (permulaan, pertengahan, akhir). Judul setiap chart ditulis sebagai kalimat insight, warna merah hanya dipakai untuk menyorot *dropout* atau risiko tinggi, dan jumlah sampel (n) dicantumkan di deskripsi kartu.

1. **Permulaan: seberapa besar masalahnya?**
   - KPI: *dropout rate* (32,12%), total mahasiswa (4.424), *graduate rate* (49,93%), dan mahasiswa aktif berisiko tinggi (247).
   - Distribusi status mahasiswa: 1 dari 3 mahasiswa berakhir *dropout*.
2. **Pertengahan: apa pemicunya?**
   - Faktor finansial: mahasiswa yang menunggak UKT *dropout* 86,6%, berutang 62,0%, sedangkan penerima beasiswa hanya 12,2%.
   - Akademik: 79% mahasiswa dengan nilai 0 di semester 1 berakhir *dropout*; mahasiswa *dropout* rata-rata hanya lulus ±2 mata kuliah per semester.
   - Usia masuk: *dropout rate* naik dari 21,2% (17–20 tahun) menjadi 59,8% (26–30 tahun).
   - Program studi: *dropout rate* seluruh 17 jurusan, tertinggi Equinculture, Informatics Engineering, dan Management (Evening).
   - Faktor pendukung: kelas malam (42,9%) dan mahasiswa laki-laki (45,1%) lebih rentan.
3. **Akhir: siapa yang perlu dibantu sekarang?**
   - Sebaran tingkat risiko 794 mahasiswa aktif hasil model (247 tinggi, 183 sedang, 364 rendah).
   - Daftar 20 mahasiswa aktif dengan probabilitas *dropout* tertinggi sebagai prioritas konseling.
   - Kartu rekomendasi tindakan.

Menjalankan dashboard (dari folder submission):

```bash
docker run -d -p 3000:3000 --name metabase metabase/metabase:latest
docker stop metabase
docker cp metabase.db.mv.db metabase:/metabase.db/metabase.db.mv.db
docker start metabase
```

Buka `http://localhost:3000` lalu login dengan:

- **Email:** root@mail.com
- **Password:** Bosbesar12

Koneksi ke database Supabase sudah tersimpan di dalam `metabase.db.mv.db`, sehingga dashboard dapat langsung ditampilkan tanpa menyiapkan database lokal.

Jika ingin memuat ulang data ke project Supabase lain, isi `DATABASE_URL` dengan connection string *Session pooler* dari Supabase lalu jalankan script:

```bash
pip install -r requirements.txt
# PowerShell
$env:DATABASE_URL = "postgresql://postgres.<project-ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres"
python load_to_supabase.py
```

## Menjalankan Sistem Machine Learning

Prototype berupa aplikasi Streamlit dengan tiga menu:

1. **Prediksi Individu:** mengisi form profil, kondisi finansial, dan performa akademik semester 1–2 seorang mahasiswa, lalu menampilkan prediksi (Dropout atau Graduate), probabilitas *dropout*, *gauge* risiko *dropout* (Rendah < 40%, Sedang 40–69%, Tinggi ≥ 70%), faktor risiko yang terdeteksi, dan rekomendasi tindakan.
2. **Prediksi Batch (CSV):** mengunggah file CSV berformat sama dengan dataset (template dapat diunduh di aplikasi), lalu menampilkan ringkasan, grafik tingkat risiko, tabel mahasiswa terurut dari risiko tertinggi, dan tombol unduh hasil.
3. **Tentang Model:** ringkasan performa dan keterbatasan model.

Menjalankan secara lokal:

```bash
pip install -r requirements.txt
streamlit run app.py
```

Aplikasi akan terbuka di `http://localhost:8501`.

Link prototype (Streamlit Community Cloud): **[https://jaya2-institut-dropout.streamlit.app/](https://jaya2-institut-dropout.streamlit.app/)**

## Conclusion

Tingkat *dropout* Jaya Jaya Institut mencapai **32,12%**. Berdasarkan EDA dan model *machine learning*, *dropout* terutama dipengaruhi oleh dua kelompok faktor:

1. **Performa akademik semester awal.** Jumlah mata kuliah yang lulus dan nilai pada semester 1–2 adalah prediktor terkuat (korelasi hingga −0,57 terhadap *dropout*; koefisien model terbesar ada pada `Curricular_units_2nd_sem_approved` dan `Curricular_units_1st_sem_approved`). Mahasiswa dengan nilai semester 1 = 0 *dropout* 79,4%, dan dengan nilai semester 2 = 0 sebesar 83,6%. Sebaliknya, nilai masuk (`Admission_grade`) hanya berkorelasi −0,10, sehingga seleksi masuk saja tidak cukup untuk mencegah *dropout*.
2. **Kondisi finansial.** Status pembayaran UKT adalah fitur terpenting kedua dalam model. Mahasiswa yang menunggak UKT *dropout* **86,6%** (vs 24,7%), mahasiswa berutang 62,0% (vs 28,3%), sedangkan penerima beasiswa hanya 12,2% (vs 38,7%).

Faktor profil yang memperbesar risiko adalah **usia masuk di atas 25 tahun** (*dropout* > 50%), **kelas malam** (42,9% vs 30,8%), dan **program studi tertentu**, yaitu Equinculture (55,3%), Informatics Engineering (54,1%), dan Management (Evening) (50,7%).

Model klasifikasi biner **Logistic Regression** terpilih dari tiga algoritma berdasarkan F1 kelas Dropout hasil *cross-validation* (0,873). Model dilatih hanya pada mahasiswa yang hasil akhirnya sudah diketahui (*Dropout* vs *Graduate*, 3.630 mahasiswa), karena status mahasiswa *Enrolled* belum final. Pada data uji model mencapai **akurasi 93,3%**, *recall* Dropout **0,923**, *precision* 0,907, dan ROC-AUC 0,976, artinya 9 dari 10 mahasiswa yang akan *dropout* dapat terdeteksi lebih awal. Saat diterapkan pada **794 mahasiswa aktif (Enrolled)**, model menandai **364 mahasiswa** dengan probabilitas *dropout* ≥ 50%, termasuk **247 berisiko tinggi (≥ 70%)**. Kelompok risiko tinggi rata-rata hanya lulus 2,5 mata kuliah di semester 2 (vs 4,1 pada seluruh mahasiswa aktif) dan 11,7% menunggak UKT (vs 5,3%).

### Rekomendasi Action Items

- **Sistem peringatan dini finansial.** Pantau status UKT setiap bulan, kirim pengingat otomatis, dan tawarkan skema cicilan atau beasiswa darurat segera setelah mahasiswa mulai menunggak, karena kelompok ini memiliki tingkat *dropout* 86,6%.
- **Evaluasi akademik wajib di akhir semester 1.** Mahasiswa yang lulus kurang dari separuh mata kuliah yang diambil atau memiliki nilai 0 wajib mengikuti bimbingan dengan dosen wali sebelum memasuki semester 2.
- **Program pendampingan untuk mahasiswa usia dewasa dan kelas malam.** Sediakan jadwal yang lebih fleksibel, materi kuliah rekaman/daring, dan konseling bagi mahasiswa berusia di atas 25 tahun yang kemungkinan kuliah sambil bekerja.
- **Intervensi per program studi.** Lakukan evaluasi kurikulum serta program tutor sebaya di Equinculture, Informatics Engineering, dan Management (Evening).
- **Gunakan model sebagai alat prioritas konseling.** Jalankan prediksi setiap akhir semester melalui aplikasi Streamlit, mulai konseling dari mahasiswa dengan probabilitas *dropout* tertinggi, dan pantau perkembangan *dropout rate* melalui dashboard Metabase.
- **Perluas cakupan beasiswa berbasis kebutuhan.** Penerima beasiswa memiliki tingkat *dropout* paling rendah (12,2%), sehingga alokasi beasiswa yang menyasar mahasiswa berisiko secara finansial berpotensi menekan *dropout* secara signifikan.
