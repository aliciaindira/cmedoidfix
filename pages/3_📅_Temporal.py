"""
📅 Temporal Patterns
Analisis pola temporal curah hujan (bulanan, tahunan)
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import (
    get_merged_data,
    get_monthly_pattern,
    get_yearly_trend,
    load_summary_data,
    get_cluster_members
)
from utils.gemini_handler import get_gemini_handler

st.set_page_config(page_title="Temporal Patterns", page_icon="📅", layout="wide")

st.title("📅 Pola Temporal Curah Hujan")
st.markdown("Analisis tren dan pola musiman curah hujan Jawa Timur")

# Load data
df = get_merged_data()
monthly_pattern = get_monthly_pattern()
yearly_trend = get_yearly_trend()
summary_data = load_summary_data()

if df.empty:
    st.error("❌ Data tidak ditemukan!")
    st.stop()

# Tabs
tab1, tab2, tab3, tab4 = st.tabs(["📊 Pola Bulanan", "📈 Tren Tahunan", "🗓️ Time Series", "🤖 AI Analysis"])

# ============================================================================
# TAB 1: POLA BULANAN
# ============================================================================
with tab1:
    st.markdown("### 📊 Pola Curah Hujan Bulanan")
    
    # Overall monthly pattern
    df_temp = df.copy()
    df_temp['Bulan'] = df_temp['tanggal'].dt.month
    monthly_avg = df_temp.groupby('Bulan')['PRECTOTCORR'].mean().reset_index()
    
    bulan_names = {
        1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'Mei', 6: 'Jun',
        7: 'Jul', 8: 'Agu', 9: 'Sep', 10: 'Okt', 11: 'Nov', 12: 'Des'
    }
    monthly_avg['Nama_Bulan'] = monthly_avg['Bulan'].map(bulan_names)
    
    # Line chart overall
    fig_line = px.line(
        monthly_avg,
        x='Nama_Bulan',
        y='PRECTOTCORR',
        title='Rata-rata Curah Hujan per Bulan (Overall)',
        labels={'PRECTOTCORR': 'Curah Hujan (mm/hari)', 'Nama_Bulan': 'Bulan'},
        markers=True
    )
    fig_line.update_traces(line_color='steelblue', line_width=3)
    fig_line.update_layout(hovermode='x unified')
    st.plotly_chart(fig_line, use_container_width=True)
    
    # Insights
    max_month = monthly_avg.loc[monthly_avg['PRECTOTCORR'].idxmax()]
    min_month = monthly_avg.loc[monthly_avg['PRECTOTCORR'].idxmin()]
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🌧️ Bulan Terbasah", max_month['Nama_Bulan'], f"{max_month['PRECTOTCORR']:.2f} mm/hari")
    with col2:
        st.metric("☀️ Bulan Terkering", min_month['Nama_Bulan'], f"{min_month['PRECTOTCORR']:.2f} mm/hari")
    with col3:
        range_val = max_month['PRECTOTCORR'] - min_month['PRECTOTCORR']
        st.metric("📊 Rentang", f"{range_val:.2f} mm/hari")
    
    st.markdown("---")
    
    # Per cluster monthly pattern
    if 'Cluster' in df.columns and not monthly_pattern.empty:
        st.markdown("### 📊 Pola Bulanan per Cluster")
        
        # Map bulan ke nama
        monthly_pattern_display = monthly_pattern.copy()
        monthly_pattern_display['Nama_Bulan'] = monthly_pattern_display['bulan'].map(bulan_names)
        monthly_pattern_display['Cluster'] = monthly_pattern_display['Cluster'].astype(str)
        
        fig_cluster = px.line(
            monthly_pattern_display,
            x='Nama_Bulan',
            y='curah_hujan_rata',
            color='Cluster',
            title='Perbandingan Pola Bulanan Antar Cluster',
            labels={'curah_hujan_rata': 'Curah Hujan (mm/hari)', 'Nama_Bulan': 'Bulan'},
            markers=True,
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig_cluster.update_layout(hovermode='x unified')
        st.plotly_chart(fig_cluster, use_container_width=True)
        
        # Heatmap bulanan per cluster
        st.markdown("### 🔥 Heatmap Pola Bulanan")
        
        pivot_monthly = monthly_pattern_display.pivot(
            index='Cluster',
            columns='Nama_Bulan',
            values='curah_hujan_rata'
        )
        
        # Reorder columns
        ordered_cols = [bulan_names[i] for i in range(1, 13)]
        pivot_monthly = pivot_monthly[ordered_cols]
        
        fig_heatmap = px.imshow(
            pivot_monthly,
            labels=dict(x="Bulan", y="Cluster", color="mm/hari"),
            color_continuous_scale='YlGnBu',
            aspect='auto'
        )
        fig_heatmap.update_layout(height=300)
        st.plotly_chart(fig_heatmap, use_container_width=True)

# ============================================================================
# TAB 2: TREN TAHUNAN
# ============================================================================
with tab2:
    st.markdown("### 📈 Tren Curah Hujan Tahunan")
    
    # Overall yearly trend
    yearly_avg = df.groupby('YEAR')['PRECTOTCORR'].mean().reset_index()
    
    fig_yearly = px.bar(
        yearly_avg,
        x='YEAR',
        y='PRECTOTCORR',
        title='Rata-rata Curah Hujan per Tahun (Overall)',
        labels={'PRECTOTCORR': 'Curah Hujan (mm/hari)', 'YEAR': 'Tahun'},
        color='PRECTOTCORR',
        color_continuous_scale='Blues',
        text='PRECTOTCORR'
    )
    fig_yearly.update_traces(texttemplate='%{text:.2f}', textposition='outside')
    st.plotly_chart(fig_yearly, use_container_width=True)
    
    # Year comparison
    col1, col2, col3 = st.columns(3)
    for idx, year in enumerate(sorted(df['YEAR'].unique())):
        with [col1, col2, col3][idx]:
            year_avg = df[df['YEAR'] == year]['PRECTOTCORR'].mean()
            st.metric(f"📅 {year}", f"{year_avg:.2f} mm/hari")
    
    st.markdown("---")
    
    # Yearly trend per cluster
    if 'Cluster' in df.columns and not yearly_trend.empty:
        st.markdown("### 📊 Tren Tahunan per Cluster")
        
        yearly_trend_display = yearly_trend.copy()
        yearly_trend_display['Cluster'] = yearly_trend_display['Cluster'].astype(str)
        
        fig_yearly_cluster = px.line(
            yearly_trend_display,
            x='tahun',
            y='curah_hujan_rata',
            color='Cluster',
            title='Perbandingan Tren Tahunan Antar Cluster',
            labels={'curah_hujan_rata': 'Curah Hujan (mm/hari)', 'tahun': 'Tahun'},
            markers=True,
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig_yearly_cluster, use_container_width=True)
        
        # Table comparison
        pivot_yearly = yearly_trend_display.pivot(
            index='Cluster',
            columns='tahun',
            values='curah_hujan_rata'
        ).round(2)
        
        st.dataframe(
            pivot_yearly.style.background_gradient(axis=1, cmap='YlOrRd'),
            use_container_width=True
        )

# ============================================================================
# TAB 3: TIME SERIES
# ============================================================================
with tab3:
    st.markdown("### 🗓️ Time Series Analysis")
    
    # Filter options
    col1, col2, col3 = st.columns(3)
    
    with col1:
        selected_year = st.selectbox(
            "Pilih Tahun",
            options=['Semua'] + sorted(df['YEAR'].unique().tolist()),
            index=0
        )
    
    with col2:
        if 'Cluster' in df.columns:
            selected_cluster = st.selectbox(
                "Pilih Cluster",
                options=['Semua'] + sorted(df['Cluster'].dropna().unique().tolist()),
                index=0
            )
        else:
            selected_cluster = 'Semua'
    
    with col3:
        aggregation = st.selectbox(
            "Agregasi",
            options=['Harian', 'Mingguan', 'Bulanan']
        )
    
    # Filter data
    df_filtered = df.copy()
    
    if selected_year != 'Semua':
        df_filtered = df_filtered[df_filtered['YEAR'] == selected_year]
    
    if selected_cluster != 'Semua' and 'Cluster' in df_filtered.columns:
        df_filtered = df_filtered[df_filtered['Cluster'] == selected_cluster]
    
    # Aggregate
    if aggregation == 'Mingguan':
        df_filtered['period'] = df_filtered['tanggal'].dt.to_period('W').dt.start_time
        df_agg = df_filtered.groupby('period')['PRECTOTCORR'].mean().reset_index()
    elif aggregation == 'Bulanan':
        df_filtered['period'] = df_filtered['tanggal'].dt.to_period('M').dt.start_time
        df_agg = df_filtered.groupby('period')['PRECTOTCORR'].mean().reset_index()
    else:
        df_agg = df_filtered.copy()
        df_agg['period'] = df_agg['tanggal']
    
    # Plot
    fig_ts = px.line(
        df_agg,
        x='period',
        y='PRECTOTCORR',
        title=f'Time Series Curah Hujan ({aggregation})',
        labels={'PRECTOTCORR': 'Curah Hujan (mm/hari)', 'period': 'Tanggal'}
    )
    fig_ts.update_traces(line_color='steelblue')
    fig_ts.update_layout(hovermode='x unified', height=500)
    st.plotly_chart(fig_ts, use_container_width=True)
    
    # Statistics
    st.markdown("#### 📊 Statistik Period Terpilih")
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Rata-rata", f"{df_filtered['PRECTOTCORR'].mean():.2f} mm")
    with col2:
        st.metric("Median", f"{df_filtered['PRECTOTCORR'].median():.2f} mm")
    with col3:
        st.metric("Maksimum", f"{df_filtered['PRECTOTCORR'].max():.2f} mm")
    with col4:
        st.metric("Minimum", f"{df_filtered['PRECTOTCORR'].min():.2f} mm")
    with col5:
        st.metric("Std Dev", f"{df_filtered['PRECTOTCORR'].std():.2f} mm")

# ============================================================================
# TAB 4: AI ANALYSIS
# ============================================================================
with tab4:
    st.markdown("### 🤖 AI Analysis of Temporal Patterns")
    
    gemini = get_gemini_handler()
    
    if gemini.is_configured:
        if st.button("🔮 Analyze Temporal Patterns", type="primary", use_container_width=True):
            with st.spinner("🤔 AI sedang menganalisis pola temporal..."):
                # Prepare data summary
                monthly_summary = monthly_avg.to_string(index=False)
                yearly_summary = yearly_avg.to_string(index=False)
                
                temporal_context = f"""
Pola Bulanan (Rata-rata):
{monthly_summary}

Pola Tahunan (Rata-rata):
{yearly_summary}

Bulan terbasah: {max_month['Nama_Bulan']} ({max_month['PRECTOTCORR']:.2f} mm/hari)
Bulan terkering: {min_month['Nama_Bulan']} ({min_month['PRECTOTCORR']:.2f} mm/hari)
"""
                
                prompt = f"""
Analisis pola temporal curah hujan Jawa Timur berikut:

{temporal_context}

Berikan analisis mendalam yang mencakup:
1. **Pola Musiman** - Bagaimana pola musim kering dan basah?
2. **Tren Antar Tahun** - Ada tren peningkatan atau penurunan?
3. **Variabilitas** - Seberapa konsisten polanya?
4. **Implikasi Pertanian** - Kapan waktu terbaik untuk tanam/panen?
5. **Rekomendasi** - Apa yang perlu diperhatikan stakeholder?

Format markdown dengan emoji, Bahasa Indonesia.
"""
                
                insight = gemini.generate_insight(prompt)
                
                st.markdown("---")
                st.markdown(insight)
        
        st.markdown("---")
        st.markdown("#### ❓ Tanya tentang Pola Temporal")
        
        question = st.text_input(
            "Pertanyaan",
            placeholder="Contoh: Kapan musim kemarau di Jawa Timur?"
        )
        
        if question:
            with st.spinner("🤔 AI sedang menjawab..."):
                answer = gemini.answer_question(
                    question,
                    f"Data bulanan:\n{monthly_avg.to_string()}\n\nData tahunan:\n{yearly_avg.to_string()}"
                )
                st.info(answer)
    else:
        st.warning("⚠️ Gemini AI belum dikonfigurasi")

# Footer
st.markdown("---")
st.caption("📅 Temporal Patterns | Analisis Curah Hujan Jawa Timur 2022-2024")
