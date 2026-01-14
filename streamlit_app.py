"""
🌧️ Analisis Curah Hujan Jawa Timur
Aplikasi Streamlit dengan Gemini AI Integration

Author: Your Name
Date: November 2025
"""

import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
import geopandas as gpd
import folium
from streamlit_folium import st_folium

# --- 1. SETUP & CONFIG ---
st.set_page_config(
    page_title="Analisis Curah Hujan Jawa Timur",
    page_icon="🌧️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load environment variables
load_dotenv()

# --- 2. IMPORT UTILS (Pastikan folder utils ada) ---
try:
    from utils.gemini_handler import get_gemini_handler
    from utils.data_loader import (
        load_curah_hujan_data,
        load_cluster_results,
        get_merged_data,
        get_data_summary_text
    )
except ImportError:
    st.error("❌ Modul 'utils' tidak ditemukan. Pastikan file utils/gemini_handler.py dan utils/data_loader.py tersedia.")
    st.stop()

# --- 3. CUSTOM CSS ---
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .insight-box {
        background-color: #e8f4f8;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #2ecc71;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ffc107;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# --- 4. DATA LOADING FUNCTIONS ---
@st.cache_data
def load_shapefile_jatim():
    # Pastikan path ini sesuai dengan struktur folder Anda
    shp_path = "data/gadm41_IDN_2.shp" 
    if not os.path.exists(shp_path):
        return None
        
    gdf = gpd.read_file(shp_path)
    # Filter Provinsi Jawa Timur
    gdf_jatim = gdf[gdf["NAME_1"] == "Jawa Timur"].copy()
    # Samakan nama kolom wilayah
    gdf_jatim["Wilayah"] = gdf_jatim["NAME_2"].str.strip().str.title()
    return gdf_jatim

@st.cache_data
def load_cluster_csv_local():
    # Menggunakan nama fungsi berbeda agar tidak bentrok dengan utils
    path = "hasil_cluster_final.csv"
    if not os.path.exists(path):
        return None
    df = pd.read_csv(path)
    if "Wilayah" in df.columns:
        df["Wilayah"] = df["Wilayah"].str.strip().str.title()
    return df

# --- 5. SIDEBAR ---
def setup_sidebar():
    """Setup sidebar dengan konfigurasi dan info"""
    with st.sidebar:
        st.markdown("### ⚙️ Konfigurasi")
        
        # Gemini API Key input
        st.markdown("#### 🤖 Gemini AI")
        api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key or api_key == "your_gemini_api_key_here":
            api_key_input = st.text_input(
                "API Key",
                type="password",
                help="Masukkan Gemini API key."
            )
            if api_key_input:
                api_key = api_key_input
                st.session_state['gemini_api_key'] = api_key
        else:
            st.success("✅ API Key terdeteksi dari .env")
            st.session_state['gemini_api_key'] = api_key
        
        # Initialize Gemini
        if 'gemini_api_key' in st.session_state:
            gemini = get_gemini_handler(st.session_state['gemini_api_key'])
            if gemini and gemini.is_configured:
                st.success("🤖 Gemini AI: Aktif")
            else:
                st.warning("⚠️ Gemini AI: Tidak aktif")
        else:
            st.info("💡 Masukkan API key untuk mengaktifkan AI features")
        
        st.markdown("---")
        
        # Data info
        st.markdown("### 📊 Info Dataset")
        try:
            df = load_curah_hujan_data()
            if not df.empty:
                st.metric("Total Records", f"{len(df):,}")
                st.metric("Jumlah Wilayah", df['Wilayah'].nunique())
                st.metric("Periode", f"{df['YEAR'].min()}-{df['YEAR'].max()}")
            else:
                st.error("Data kosong")
        except Exception as e:
            st.error(f"Gagal load data: {e}")
        
        st.markdown("---")
        
        # About
        st.markdown("### ℹ️ Tentang")
        st.markdown("""
        Aplikasi ini menganalisis pola curah hujan di 38 wilayah 
        Jawa Timur menggunakan **Fuzzy C-Medoids**.
        """)
        st.markdown("Made with ❤️ using Streamlit & Gemini AI")

# --- 6. MAIN PAGE CONTENT ---
def show_welcome():
    """Tampilkan halaman welcome"""
    st.markdown('<div class="main-header">🌧️ Analisis Curah Hujan Jawa Timur</div>', 
                unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Clustering dengan Fuzzy C-Medoids & DTW Distance</div>', 
                unsafe_allow_html=True)
    
    # Load Main Data
    df = get_merged_data()
    df_cluster = load_cluster_results()
    
    if df.empty:
        st.error("❌ Data utama tidak ditemukan. Pastikan file CSV ada di folder project.")
        return
    
    # Key Metrics Section
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("📅 Total Hari", f"{len(df):,}")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("🗺️ Wilayah", df['Wilayah'].nunique())
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.metric("🎯 Cluster", df['Cluster'].nunique() if 'Cluster' in df.columns else 0)
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        avg_rain = df['PRECTOTCORR'].mean()
        st.metric("☔ Rata-rata", f"{avg_rain:.2f} mm/hari")
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")

    # --- MAP SECTION (FIXED INDENTATION) ---
    st.markdown("## 🗺️ Peta Heatmap Klaster Curah Hujan Jawa Timur")

    # Load spatial data
    gdf_jatim = load_shapefile_jatim()
    df_cluster_map = load_cluster_csv_local()

    if gdf_jatim is None:
        st.warning("⚠️ File Shapefile (.shp) tidak ditemukan di folder 'data/'. Peta tidak dapat ditampilkan.")
    elif df_cluster_map is None:
        st.warning("⚠️ File 'hasil_cluster_final.csv' tidak ditemukan. Peta tidak dapat ditampilkan.")
    else:
        # JOIN SHP + CLUSTER
        try:
            gdf_map = gdf_jatim.merge(
                df_cluster_map,
                on="Wilayah",
                how="left"
            )

            # Buat peta
            m = folium.Map(
                location=[-7.7, 112.5], # Adjusted center roughly for East Java
                zoom_start=8,
                tiles="cartodbpositron"
            )

            # Choropleth
            folium.Choropleth(
                geo_data=gdf_map,
                data=gdf_map,
                columns=["Wilayah", "Cluster"],
                key_on="feature.properties.Wilayah",
                fill_color="YlOrRd",
                fill_opacity=0.7,
                line_opacity=0.8,
                legend_name="Cluster Pola Curah Hujan"
            ).add_to(m)

            # Tooltip
            folium.GeoJson(
                gdf_map,
                tooltip=folium.GeoJsonTooltip(
                    fields=["Wilayah", "Cluster"],
                    aliases=["Wilayah:", "Cluster:"]
                ),
                style_function=lambda x: {'color': 'transparent', 'fillColor': 'transparent'} # Invisible layer just for tooltip
            ).add_to(m)

            st_folium(m, width=1200, height=500)
            
        except Exception as e:
            st.error(f"Terjadi kesalahan saat merender peta: {e}")

    st.markdown("---")

    # --- OVERVIEW & AI INSIGHT SECTION ---
    # Kolom ini harus tetap berada di dalam fungsi show_welcome
    col_ov1, col_ov2 = st.columns([2, 1])
    
    with col_ov1:
        st.markdown("### 📊 Overview Dataset")
        
        # Statistik ringkas
        if 'tanggal' in df.columns:
            date_min = df['tanggal'].min()
            date_max = df['tanggal'].max()
            try:
                # Handle timestamp format if necessary
                date_range = f"{pd.to_datetime(date_min).strftime('%Y-%m-%d')} s/d {pd.to_datetime(date_max).strftime('%Y-%m-%d')}"
            except:
                date_range = "Format tanggal invalid"
        else:
            date_range = "N/A"

        stats_df = pd.DataFrame({
            'Metrik': ['Periode', 'Rata-rata Hujan', 'Maksimum', 'Minimum', 'Standar Deviasi'],
            'Nilai': [
                date_range,
                f"{df['PRECTOTCORR'].mean():.2f} mm/hari",
                f"{df['PRECTOTCORR'].max():.2f} mm/hari",
                f"{df['PRECTOTCORR'].min():.2f} mm/hari",
                f"{df['PRECTOTCORR'].std():.2f} mm/hari"
            ]
        })
        
        st.dataframe(stats_df, use_container_width=True, hide_index=True)
        
        # Distribusi cluster
        if not df_cluster.empty and 'Cluster' in df_cluster.columns:
            st.markdown("### 🎯 Distribusi Cluster")
            cluster_dist = df_cluster['Cluster'].value_counts().sort_index()
            
            cluster_df_viz = pd.DataFrame({
                'Cluster': [f"Cluster {c}" for c in cluster_dist.index],
                'Jumlah Wilayah': cluster_dist.values
            })
            
            st.dataframe(cluster_df_viz, use_container_width=True, hide_index=True)
    
    with col_ov2:
        st.markdown("### 🤖 AI Insight")
        
        # Generate AI insight
        if st.button("🔮 Generate Insight", type="primary", use_container_width=True):
            if 'gemini_api_key' in st.session_state:
                gemini = get_gemini_handler(st.session_state['gemini_api_key'])
            else:
                gemini = get_gemini_handler() # Try getting from default/env
            
            if gemini and gemini.is_configured:
                with st.spinner("🤔 AI sedang menganalisis..."):
                    data_summary = get_data_summary_text()
                    
                    prompt = f"""
                    Berikan insight ringkas (3-5 poin) tentang dataset curah hujan ini:
                    
                    {data_summary}
                    
                    Fokus pada:
                    - Karakteristik umum dataset
                    - Pola menarik yang terlihat
                    - Hal penting untuk diperhatikan
                    
                    Format: bullet points, Bahasa Indonesia.
                    """
                    
                    insight = gemini.generate_insight(prompt)
                    
                    st.markdown('<div class="insight-box">', unsafe_allow_html=True)
                    st.markdown(insight)
                    st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="warning-box">', unsafe_allow_html=True)
                st.warning("⚠️ Gemini AI belum dikonfigurasi. Masukkan API key di sidebar.")
                st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick navigation
    st.markdown("### 🧭 Navigasi Cepat")
    st.markdown("""
    Pilih halaman di sidebar untuk menjelajahi:
    
    - **📊 Overview** - Statistik deskriptif lengkap
    - **🎯 Clustering Results** - Visualisasi hasil clustering
    - **📅 Temporal Patterns** - Pola bulanan dan tahunan
    - **🤖 AI Assistant** - Chat dengan AI tentang data
    """)
    
    # Tips
    st.info("""
    💡 **Tips:**
    - Hover pada chart untuk melihat detail
    - Klik legend untuk hide/show data
    - Gunakan AI features untuk insight otomatis
    """)

# --- 7. ENTRY POINT ---
def main():
    """Main application"""
    setup_sidebar()
    show_welcome()
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 1rem;'>
        <p>🌧️ Analisis Curah Hujan Jawa Timur | Powered by Streamlit & Gemini AI</p>
        <p>Data: NASA POWER | Method: Fuzzy C-Medoids + DTW</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()