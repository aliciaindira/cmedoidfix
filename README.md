# 🌧️ Analisis Curah Hujan Jawa Timur dengan Fuzzy C-Medoids

Aplikasi Streamlit untuk analisis dan visualisasi pola curah hujan di 38 wilayah Jawa Timur (2022-2024) dengan integrasi **Gemini AI**.

## ✨ Fitur Utama

### 📊 Visualisasi Data
- **Statistik Deskriptif** - Overview lengkap dataset
- **Pola Temporal** - Analisis tren bulanan dan tahunan
- **Hasil Clustering** - Visualisasi 3 cluster wilayah
- **Heatmap DTW** - Distance matrix antar wilayah
- **Perbandingan Cluster** - Analisis komparatif

### 🤖 Gemini AI Integration
- **AI Chat Assistant** - Tanya jawab tentang data
- **Auto-generated Insights** - Insight otomatis per visualisasi
- **Smart Summary** - Ringkasan eksekutif berbasis AI
- **Explain Clustering** - Penjelasan hasil clustering
- **Natural Language Query** - Query data dengan bahasa natural

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Setup Gemini API Key
Dapatkan API key dari [Google AI Studio](https://makersuite.google.com/app/apikey)

Buat file `.env`:
```bash
cp .env.example .env
```

Edit `.env` dan isi API key Anda:
```
GEMINI_API_KEY=your_actual_api_key_here
```

### 3. Run Streamlit App
```bash
streamlit run streamlit_app.py
```

Aplikasi akan terbuka di browser: `http://localhost:8501`

## 📁 Struktur Proyek

```
cmedoidfix/
├── streamlit_app.py          # Main application
├── requirements.txt           # Dependencies
├── .env.example              # Template environment variables
├── .env                      # Your API keys (gitignored)
├── config/
│   └── prompts.py           # Prompt templates untuk Gemini
├── utils/
│   ├── data_loader.py       # Load & process data
│   ├── gemini_handler.py    # Gemini AI integration
│   └── visualizations.py    # Reusable plot functions
├── pages/
│   ├── 1_📊_Overview.py
│   ├── 2_🎯_Clustering.py
│   ├── 3_📅_Temporal.py
│   └── 4_🤖_AI_Assistant.py
├── data_curah_hujan/         # Raw data per wilayah
├── data_understanding/       # Statistik deskriptif
├── summary/                  # Hasil analisis & visualisasi
├── data_curah_hujan_clean.csv
├── hasil_cluster_final.csv
├── dtw_matrix.csv
└── ringkasan_evaluasi_fcm.csv
```

## 📊 Tentang Data

### Dataset
- **Sumber**: NASA POWER API
- **Wilayah**: 38 Kabupaten/Kota di Jawa Timur
- **Periode**: 1 Januari 2022 - 31 Desember 2024
- **Total Records**: 41,650 data points
- **Variabel**: PRECTOTCORR (curah hujan terkoreksi, mm/hari)

### Metodologi Clustering
1. **Distance Metric**: Dynamic Time Warping (DTW)
2. **Algorithm**: Fuzzy C-Medoids
3. **Number of Clusters**: 3
4. **Evaluation**: Xie-Beni Index

### Hasil Clustering
- **Cluster 1**: Wilayah dengan pola curah hujan SEDANG (15 wilayah)
- **Cluster 2**: Wilayah dengan pola curah hujan MODERAT-RENDAH (8 wilayah)
- **Cluster 3**: Wilayah dengan pola curah hujan TINGGI (15 wilayah)

## 🎯 Cara Menggunakan

### Navigasi
Gunakan sidebar untuk berpindah antar halaman:
1. **📊 Overview** - Statistik deskriptif dan overview data
2. **🎯 Clustering Results** - Visualisasi hasil clustering
3. **📅 Temporal Patterns** - Pola bulanan dan tahunan
4. **🤖 AI Assistant** - Chat dengan AI tentang data

### Menggunakan AI Features
1. **Masukkan API Key** di sidebar (jika belum di .env)
2. **Klik tombol "Generate Insights"** pada setiap visualisasi
3. **Gunakan Chat Assistant** untuk tanya jawab
4. **Export Report** untuk generate laporan lengkap

### Tips
- Filter data menggunakan sidebar controls
- Hover pada chart untuk detail
- Klik legend untuk hide/show data
- Download chart dengan tombol 📷 pada plot

## 🔧 Konfigurasi

### Gemini AI Settings
Edit `config/prompts.py` untuk customize:
- System context
- Insight generation prompts
- Chat behavior
- Report format

### Streamlit Settings
Buat `.streamlit/config.toml` (optional):
```toml
[theme]
primaryColor = "#1f77b4"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"

[server]
port = 8501
headless = true
```

## 📝 Dependencies

### Core
- `streamlit` - Web framework
- `pandas` - Data manipulation
- `numpy` - Numerical computing

### Visualization
- `plotly` - Interactive charts
- `matplotlib` - Static plots
- `seaborn` - Statistical visualization
- `folium` - Maps (optional)

### AI
- `google-generativeai` - Gemini AI SDK
- `python-dotenv` - Environment management

## 🐛 Troubleshooting

### Gemini API Error
```
⚠️ Gemini AI tidak dapat diinisialisasi
```
**Solusi**: 
- Cek API key di `.env`
- Pastikan API key valid
- Cek koneksi internet

### Data Not Found
```
❌ File 'xxx.csv' tidak ditemukan
```
**Solusi**:
- Pastikan semua file CSV ada di root folder
- Jalankan notebook `cmedoidsfix.ipynb` untuk generate data

### Module Not Found
```
ModuleNotFoundError: No module named 'xxx'
```
**Solusi**:
```bash
pip install -r requirements.txt
```

## 📚 Resources

- [Streamlit Documentation](https://docs.streamlit.io)
- [Gemini AI Guide](https://ai.google.dev/tutorials/python_quickstart)
- [Plotly Python](https://plotly.com/python/)
- [DTW Algorithm](https://en.wikipedia.org/wiki/Dynamic_time_warping)
- [Fuzzy C-Means](https://en.wikipedia.org/wiki/Fuzzy_clustering)

## 👥 Contributors

- **Your Name** - Initial work

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- NASA POWER API untuk data curah hujan
- Google Gemini AI untuk AI capabilities
- Streamlit untuk framework aplikasi

---

**Happy Analyzing! 🚀**

Jika ada pertanyaan atau issue, silakan buka GitHub Issues.
