"""
📊 Data Overview & Understanding
Halaman untuk eksplorasi data dan statistik deskriptif
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import (
    load_curah_hujan_data,
    load_cluster_results,
    load_statistik_deskriptif,
    get_merged_data,
    get_wilayah_list
)
from utils.gemini_handler import get_gemini_handler

st.set_page_config(page_title="Data Overview", page_icon="📊", layout="wide")

st.title("📊 Data Overview & Understanding")
st.markdown("Eksplorasi dan analisis deskriptif dataset curah hujan Jawa Timur")

# Load data
df = get_merged_data()
overall_stats, per_wilayah_stats = load_statistik_deskriptif()

if df.empty:
    st.error("❌ Data tidak ditemukan!")
    st.stop()

# Tabs untuk organisasi konten
tab1, tab2, tab3, tab4 = st.tabs(["📈 Statistik Umum", "🗺️ Per Wilayah", "📊 Distribusi", "🤖 AI Analysis"])

# ============================================================================
# TAB 1: STATISTIK UMUM
# ============================================================================
with tab1:
    st.markdown("### 📊 Statistik Deskriptif Overall")
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("📅 Total Records", f"{len(df):,}")
    with col2:
        st.metric("🗺️ Wilayah", df['Wilayah'].nunique())
    with col3:
        st.metric("☔ Rata-rata", f"{df['PRECTOTCORR'].mean():.2f} mm")
    with col4:
        st.metric("📈 Maksimum", f"{df['PRECTOTCORR'].max():.2f} mm")
    with col5:
        st.metric("📉 Minimum", f"{df['PRECTOTCORR'].min():.2f} mm")
    
    st.markdown("---")
    
    # Statistik detail
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 📋 Ringkasan Statistik")
        
        stats_summary = pd.DataFrame({
            'Metrik': [
                'Jumlah Data',
                'Rata-rata',
                'Median',
                'Standar Deviasi',
                'Minimum',
                'Kuartil 1 (Q1)',
                'Kuartil 2 (Q2)',
                'Kuartil 3 (Q3)',
                'Maksimum',
                'Rentang (Range)',
                'Hari Hujan (>0mm)',
                'Hari Kering (0mm)'
            ],
            'Nilai': [
                f"{len(df):,}",
                f"{df['PRECTOTCORR'].mean():.2f} mm/hari",
                f"{df['PRECTOTCORR'].median():.2f} mm/hari",
                f"{df['PRECTOTCORR'].std():.2f} mm/hari",
                f"{df['PRECTOTCORR'].min():.2f} mm/hari",
                f"{df['PRECTOTCORR'].quantile(0.25):.2f} mm/hari",
                f"{df['PRECTOTCORR'].quantile(0.50):.2f} mm/hari",
                f"{df['PRECTOTCORR'].quantile(0.75):.2f} mm/hari",
                f"{df['PRECTOTCORR'].max():.2f} mm/hari",
                f"{df['PRECTOTCORR'].max() - df['PRECTOTCORR'].min():.2f} mm/hari",
                f"{(df['PRECTOTCORR'] > 0).sum():,}",
                f"{(df['PRECTOTCORR'] == 0).sum():,}"
            ]
        })
        
        st.dataframe(stats_summary, use_container_width=True, hide_index=True)
    
    with col2:
        st.markdown("#### 📅 Informasi Temporal")
        
        temp_info = pd.DataFrame({
            'Aspek': [
                'Periode Data',
                'Tanggal Mulai',
                'Tanggal Akhir',
                'Durasi (Hari)',
                'Jumlah Tahun',
                'Tahun Tersedia'
            ],
            'Detail': [
                f"{df['YEAR'].min()} - {df['YEAR'].max()}",
                df['tanggal'].min().strftime('%d %B %Y'),
                df['tanggal'].max().strftime('%d %B %Y'),
                f"{(df['tanggal'].max() - df['tanggal'].min()).days:,} hari",
                df['YEAR'].nunique(),
                ', '.join(map(str, sorted(df['YEAR'].unique())))
            ]
        })
        
        st.dataframe(temp_info, use_container_width=True, hide_index=True)
        
        # Boxplot keseluruhan
        st.markdown("#### 📦 Boxplot Distribusi")
        fig_box = go.Figure()
        fig_box.add_trace(go.Box(
            y=df['PRECTOTCORR'],
            name='Curah Hujan',
            marker_color='steelblue',
            boxmean='sd'
        ))
        fig_box.update_layout(
            yaxis_title="Curah Hujan (mm/hari)",
            height=300,
            showlegend=False
        )
        st.plotly_chart(fig_box, use_container_width=True)

# ============================================================================
# TAB 2: PER WILAYAH
# ============================================================================
with tab2:
    st.markdown("### 🗺️ Statistik Per Wilayah")
    
    # Filter wilayah
    col1, col2 = st.columns([2, 1])
    with col1:
        selected_wilayah = st.multiselect(
            "Pilih Wilayah untuk Perbandingan",
            options=get_wilayah_list(),
            default=get_wilayah_list()[:5]
        )
    with col2:
        sort_by = st.selectbox(
            "Urutkan berdasarkan",
            ["Nama Wilayah", "Rata-rata Tertinggi", "Rata-rata Terendah"]
        )
    
    if not per_wilayah_stats.empty:
        # Sorting
        if sort_by == "Rata-rata Tertinggi":
            per_wilayah_stats = per_wilayah_stats.sort_values('rata_rata', ascending=False)
        elif sort_by == "Rata-rata Terendah":
            per_wilayah_stats = per_wilayah_stats.sort_values('rata_rata', ascending=True)
        else:
            per_wilayah_stats = per_wilayah_stats.sort_values('Wilayah')
        
        st.dataframe(
            per_wilayah_stats.style.format({
                'rata_rata': '{:.2f}',
                'minimum': '{:.2f}',
                'maksimum': '{:.2f}',
                'std': '{:.2f}'
            }).background_gradient(subset=['rata_rata'], cmap='YlOrRd'),
            use_container_width=True,
            hide_index=True
        )
        
        # Bar chart perbandingan
        st.markdown("### 📊 Perbandingan Rata-rata Curah Hujan")
        
        if selected_wilayah:
            df_selected = per_wilayah_stats[per_wilayah_stats['Wilayah'].isin(selected_wilayah)]
            
            fig_bar = px.bar(
                df_selected.sort_values('rata_rata', ascending=True),
                y='Wilayah',
                x='rata_rata',
                orientation='h',
                title='Rata-rata Curah Hujan per Wilayah',
                labels={'rata_rata': 'Curah Hujan (mm/hari)', 'Wilayah': ''},
                color='rata_rata',
                color_continuous_scale='Blues'
            )
            fig_bar.update_layout(height=max(400, len(selected_wilayah) * 30))
            st.plotly_chart(fig_bar, use_container_width=True)

# ============================================================================
# TAB 3: DISTRIBUSI
# ============================================================================
with tab3:
    st.markdown("### 📊 Analisis Distribusi")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Histogram
        st.markdown("#### 📈 Histogram Curah Hujan")
        fig_hist = px.histogram(
            df,
            x='PRECTOTCORR',
            nbins=50,
            title='Distribusi Frekuensi Curah Hujan',
            labels={'PRECTOTCORR': 'Curah Hujan (mm/hari)', 'count': 'Frekuensi'},
            color_discrete_sequence=['steelblue']
        )
        fig_hist.update_layout(showlegend=False)
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with col2:
        # Violin plot per tahun
        st.markdown("#### 🎻 Violin Plot per Tahun")
        fig_violin = px.violin(
            df,
            y='PRECTOTCORR',
            x='YEAR',
            box=True,
            title='Distribusi Curah Hujan per Tahun',
            labels={'PRECTOTCORR': 'Curah Hujan (mm/hari)', 'YEAR': 'Tahun'},
            color='YEAR',
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig_violin, use_container_width=True)
    
    # Scatter plot bulan vs curah hujan
    st.markdown("### 🔵 Scatter Plot: Bulan vs Curah Hujan")
    df_temp = df.copy()
    df_temp['Bulan'] = df_temp['tanggal'].dt.month
    
    fig_scatter = px.scatter(
        df_temp.sample(min(5000, len(df_temp))),
        x='Bulan',
        y='PRECTOTCORR',
        color='YEAR',
        title='Pola Curah Hujan Sepanjang Tahun',
        labels={'Bulan': 'Bulan', 'PRECTOTCORR': 'Curah Hujan (mm/hari)', 'YEAR': 'Tahun'},
        opacity=0.5
    )
    fig_scatter.update_xaxes(tickvals=list(range(1, 13)))
    st.plotly_chart(fig_scatter, use_container_width=True)

# ============================================================================
# TAB 4: AI ANALYSIS
# ============================================================================
with tab4:
    st.markdown("### 🤖 AI-Powered Analysis")
    
    gemini = get_gemini_handler()
    
    if gemini.is_configured:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### 💡 Generate Insights")
            st.info("Klik tombol di bawah untuk mendapatkan analisis otomatis dari AI")
        
        with col2:
            if st.button("🔮 Analyze Data", type="primary", use_container_width=True):
                with st.spinner("🤔 AI sedang menganalisis data..."):
                    # Prepare data summary
                    data_summary = f"""
Dataset Curah Hujan Jawa Timur:
- Total records: {len(df):,}
- Jumlah wilayah: {df['Wilayah'].nunique()}
- Periode: {df['YEAR'].min()}-{df['YEAR'].max()}
- Rata-rata: {df['PRECTOTCORR'].mean():.2f} mm/hari
- Median: {df['PRECTOTCORR'].median():.2f} mm/hari
- Std: {df['PRECTOTCORR'].std():.2f} mm/hari
- Min: {df['PRECTOTCORR'].min():.2f} mm/hari
- Max: {df['PRECTOTCORR'].max():.2f} mm/hari
- Hari hujan (>0mm): {(df['PRECTOTCORR'] > 0).sum():,}
- Hari kering (0mm): {(df['PRECTOTCORR'] == 0).sum():,}

Top 5 wilayah dengan rata-rata tertinggi:
{per_wilayah_stats.nlargest(5, 'rata_rata')[['Wilayah', 'rata_rata']].to_string(index=False)}

Top 5 wilayah dengan rata-rata terendah:
{per_wilayah_stats.nsmallest(5, 'rata_rata')[['Wilayah', 'rata_rata']].to_string(index=False)}
"""
                    
                    prompt = f"""
Analisis dataset curah hujan berikut dan berikan insight mendalam:

{data_summary}

Berikan analisis yang mencakup:
1. **Karakteristik Umum** - Apa yang menonjol dari data ini?
2. **Pola Spasial** - Ada pola geografis yang menarik?
3. **Variabilitas** - Bagaimana variasi datanya?
4. **Implikasi Praktis** - Apa artinya untuk pertanian/mitigasi bencana?
5. **Rekomendasi** - Apa yang perlu diperhatikan?

Format dengan markdown, gunakan emoji, Bahasa Indonesia.
"""
                    
                    insight = gemini.generate_insight(prompt)
                    
                    st.markdown("---")
                    st.markdown("### 📊 Hasil Analisis AI")
                    st.markdown(insight)
        
        # Question answering
        st.markdown("---")
        st.markdown("#### ❓ Tanya AI Tentang Data")
        
        user_question = st.text_input(
            "Masukkan pertanyaan Anda",
            placeholder="Contoh: Wilayah mana yang paling basah?"
        )
        
        if user_question:
            with st.spinner("🤔 AI sedang menjawab..."):
                answer = gemini.answer_question(
                    user_question,
                    f"Data statistik:\n{per_wilayah_stats.to_string()}\n\nData keseluruhan: {len(df)} records, rata-rata {df['PRECTOTCORR'].mean():.2f} mm/hari"
                )
                st.markdown("**Jawaban:**")
                st.info(answer)
    else:
        st.warning("⚠️ Gemini AI belum dikonfigurasi. Masukkan API key di halaman utama (sidebar).")

# Footer
st.markdown("---")
st.caption("📊 Data Overview | Analisis Curah Hujan Jawa Timur 2022-2024")
