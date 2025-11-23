# 🚀 Quick Start Guide

## Menjalankan Aplikasi

```bash
streamlit run streamlit_app.py
```

Aplikasi akan terbuka di: **http://localhost:8501**

---

## 📱 Navigasi Halaman

### 🏠 **Home**
- Overview dataset
- Key metrics
- Generate AI insights

### 📊 **1. Overview**
Statistik deskriptif lengkap:
- Statistik umum (mean, median, std, dll)
- Tabel per wilayah (sortable & filterable)
- Distribusi (histogram, violin, scatter)
- AI analysis & Q&A

**Fitur:**
- Filter wilayah untuk perbandingan
- Sort berdasarkan metrik
- Download data
- Generate AI insights
- Tanya AI tentang statistik

### 🎯 **2. Clustering**
Hasil clustering Fuzzy C-Medoids:
- Distribusi cluster (pie & bar chart)
- Tabel hasil clustering (color-coded)
- Anggota setiap cluster
- Statistik per cluster
- DTW distance heatmap
- Radar chart perbandingan
- Model evaluation metrics

**Fitur:**
- Filter cluster
- Boxplot comparison
- DTW similarity visualization
- AI explanation of results
- Download clustering results

### 📅 **3. Temporal**
Analisis pola waktu:
- Pola bulanan (overall & per cluster)
- Tren tahunan (2022-2024)
- Time series interaktif
- Heatmap bulanan per cluster

**Fitur:**
- Filter tahun, cluster
- Agregasi (harian, mingguan, bulanan)
- Identifikasi musim basah/kering
- AI analysis pola temporal
- Q&A tentang tren

### 🤖 **4. AI Assistant**
Chat interaktif dengan Gemini AI:
- Q&A tentang data
- Context-aware responses
- Quick question buttons
- Chat history export

**Cara Pakai:**
1. Klik "Load Data Context" untuk muat konteks
2. Gunakan quick questions atau ketik sendiri
3. AI akan menjawab berdasarkan data real

**Contoh Pertanyaan:**
- "Wilayah mana yang paling basah?"
- "Jelaskan perbedaan cluster 1 dan 3"
- "Kapan musim kemarau di Jawa Timur?"
- "Cluster mana cocok untuk padi?"

### 🗺️ **5. Map**
Peta interaktif Jawa Timur:
- Marker per wilayah (color-coded by cluster)
- Koordinat geografis
- Statistics on map
- Geographic pattern analysis

**Fitur:**
- Filter cluster di sidebar
- Ganti style peta
- Adjust marker size
- Click marker untuk detail
- Sort & download tabel
- AI geographic analysis

---

## 🎨 Pengaturan

### Sidebar Controls
Setiap halaman memiliki kontrol di sidebar:
- Filter data
- Pengaturan visualisasi
- Info & metadata

### Gemini AI
- API key auto-load dari `.env`
- Status ditampilkan di sidebar
- Bisa input manual jika belum di `.env`

---

## 💡 Tips & Tricks

### Visualisasi Interaktif
- **Hover** pada chart untuk detail
- **Click legend** untuk hide/show series
- **Zoom** dengan scroll atau drag
- **Pan** dengan drag di chart area
- **Download** chart dengan tombol kamera

### Filter Data
- Gunakan multiselect untuk pilih multiple items
- Filter di-apply real-time
- Kombinasikan multiple filter untuk insight spesifik

### AI Features
1. **Generate Insights**: Analisis otomatis per page
2. **Q&A**: Tanya spesifik tentang data
3. **Chat Assistant**: Conversational exploration
4. **Context Loading**: Muat semua data untuk AI

### Performance
- Data di-cache otomatis (faster reload)
- Refresh dengan `R` di browser
- Clear cache: Settings menu (⋮) > Clear cache

---

## 🐛 Troubleshooting

### Error: "Data tidak ditemukan"
**Solusi:**
- Pastikan semua file CSV ada di root folder
- Check nama file: `data_curah_hujan_clean.csv`, `hasil_cluster_final.csv`, dll

### AI tidak merespon
**Solusi:**
- Check API key di sidebar
- Pastikan internet tersambung
- Coba refresh browser (`R`)
- Check API key valid di Google AI Studio

### Chart tidak muncul
**Solusi:**
- Refresh halaman (`R`)
- Check console browser (F12) untuk error
- Reinstall: `pip install --upgrade plotly streamlit`

### Peta tidak muncul
**Solusi:**
- Check instalasi: `pip list | grep folium`
- Reinstall: `pip install --upgrade folium streamlit-folium`
- Clear browser cache

---

## 📊 Data Requirements

File yang harus ada di root folder:
- ✅ `data_curah_hujan_clean.csv` - Data lengkap
- ✅ `hasil_cluster_final.csv` - Hasil clustering
- ⚠️ `dtw_matrix.csv` - DTW distance (optional)
- ⚠️ `ringkasan_evaluasi_fcm.csv` - Evaluasi model (optional)
- ⚠️ `data_understanding/*.csv` - Statistik (optional)
- ⚠️ `summary/*.csv` - Summary files (optional)

---

## 🎯 Use Cases

### 1. Eksplorasi Data
Navigasi: **Home** → **Overview**
- Lihat distribusi data
- Identify outliers
- Compare wilayah

### 2. Analisis Clustering
Navigasi: **Clustering** → **Map**
- Lihat hasil pengelompokan
- Understand cluster characteristics
- Analyze geographic patterns

### 3. Analisis Temporal
Navigasi: **Temporal**
- Identify seasonal patterns
- Track yearly trends
- Plan based on patterns

### 4. Deep Dive dengan AI
Navigasi: **AI Assistant**
- Ask specific questions
- Get recommendations
- Generate reports

### 5. Presentasi
- Screenshot charts (📷 button)
- Download data tables
- Export chat for documentation

---

## 🔄 Update Data

Untuk update dengan data baru:

1. Replace file CSV di root folder
2. Restart Streamlit (Ctrl+C, lalu run lagi)
3. Atau: Clear cache di Settings → Rerun

---

## 📞 Support

**Issues atau pertanyaan?**
- Check README.md untuk detail teknis
- Lihat contoh di masing-masing halaman
- Chat dengan AI Assistant untuk bantuan

---

**Happy Analyzing! 🎉**
