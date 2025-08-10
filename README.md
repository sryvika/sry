# Deteksi Sederhana Cacar Air (Varisela)

Aplikasi Python sederhana untuk memperkirakan kemungkinan cacar air berdasarkan gejala yang diisi pengguna. Ini adalah alat edukasi, bukan alat diagnosis.

## Fitur
- Rule-based scoring sederhana berbasis gejala umum varisela
- Antarmuka CLI interaktif
- Aplikasi web sederhana dengan Streamlit

## Instalasi

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Menjalankan CLI

```bash
python cli.py
```

## Menjalankan Aplikasi Web (Streamlit)

```bash
streamlit run app.py
```

Kemudian buka URL yang ditampilkan (default `http://localhost:8501`).

## Catatan Penting
- Alat ini tidak menggantikan pemeriksaan medis. Konsultasikan dengan tenaga kesehatan untuk diagnosis dan penanganan.
- Skor dan kategori yang dihasilkan didasarkan pada aturan sederhana, bukan model machine learning.