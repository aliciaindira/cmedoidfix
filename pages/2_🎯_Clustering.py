"""
🎯 Clustering Results
Visualisasi hasil clustering Fuzzy C-Medoids
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import (
    load_cluster_results,
    load_dtw_matrix,
    load_fcm_evaluation,
    get_merged_data,
    get_cluster_statistics,
    get_cluster_members
)
from utils.gemini_handler import get_gemini_handler

st.set_page_config(page_title="Clustering Results", page_icon="🎯", layout="wide")

st.title("🎯 Hasil Clustering Fuzzy C-Medoids")
st.markdown("Analisis hasil pengelompokan wilayah berdasarkan pola curah hujan")

# Load data
df_cluster = load_cluster_results()
df_merged = get_merged_data()
dtw_matrix = load_dtw_matrix()
fcm_eval = load_fcm_evaluation()

if df_cluster.empty:
    st.error("❌ Data clustering tidak ditemukan!")
    st.stop()

# Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎯 Hasil Cluster", "🗺️ Cluster Members", "📊 Statistik", "🔥 DTW Heatmap", "🤖 AI Insights"])

# ============================================================================
# TAB 1: HASIL CLUSTER
# ============================================================================
with tab1:
    st.markdown("### 🎯 Distribusi Cluster")
    
    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📍 Total Wilayah", len(df_cluster))
    with col2:
        st.metric("🎯 Jumlah Cluster", df_cluster['Cluster'].nunique())
    with col3:
        cluster_counts = df_cluster['Cluster'].value_counts()
        st.metric("📊 Cluster Terbesar", f"Cluster {cluster_counts.idxmax()} ({cluster_counts.max()} wilayah)")
    with col4:
        st.metric("📉 Cluster Terkecil", f"Cluster {cluster_counts.idxmin()} ({cluster_counts.min()} wilayah)")
    
    st.markdown("---")
    
    # Visualisasi distribusi
    col1, col2 = st.columns(2)
    
    with col1:
        # Pie chart
        cluster_dist = df_cluster['Cluster'].value_counts().sort_index()
        fig_pie = px.pie(
            values=cluster_dist.values,
            names=[f'Cluster {c}' for c in cluster_dist.index],
            title='Distribusi Wilayah per Cluster',
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label+value')
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        # Bar chart
        fig_bar = px.bar(
            x=[f'Cluster {c}' for c in cluster_dist.index],
            y=cluster_dist.values,
            title='Jumlah Wilayah per Cluster',
            labels={'x': 'Cluster', 'y': 'Jumlah Wilayah'},
            color=cluster_dist.values,
            color_continuous_scale='Viridis'
        )
        fig_bar.update_layout(showlegend=False)
        st.plotly_chart(fig_bar, use_container_width=True)
    
    # Tabel hasil clustering
    st.markdown("### 📋 Tabel Hasil Clustering")
    
    # Tambah kolom indeks untuk display
    df_display = df_cluster.copy()
    df_display = df_display.sort_values(['Cluster', 'Wilayah']).reset_index(drop=True)
    df_display.index = df_display.index + 1
    
    # Filter by cluster
    cluster_filter = st.multiselect(
        "Filter Cluster",
        options=sorted(df_cluster['Cluster'].unique()),
        default=sorted(df_cluster['Cluster'].unique())
    )
    
    df_filtered = df_display[df_display['Cluster'].isin(cluster_filter)]
    
    st.dataframe(
        df_filtered.style.applymap(
            lambda x: 'background-color: #d4edda' if x == 1 else 
                     'background-color: #fff3cd' if x == 2 else 
                     'background-color: #cfe2ff' if x == 3 else '',
            subset=['Cluster']
        ),
        use_container_width=True,
        height=400
    )
    
    # Download button
    csv = df_cluster.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Hasil Clustering (CSV)",
        data=csv,
        file_name="hasil_clustering.csv",
        mime="text/csv"
    )

# ============================================================================
# TAB 2: CLUSTER MEMBERS
# ============================================================================
with tab2:
    st.markdown("### 🗺️ Anggota Setiap Cluster")
    
    cluster_members = get_cluster_members()
    
    cols = st.columns(len(cluster_members))
    
    for idx, (cluster_id, members) in enumerate(sorted(cluster_members.items())):
        with cols[idx]:
            st.markdown(f"#### Cluster {cluster_id}")
            st.info(f"**{len(members)} wilayah**")
            
            for wilayah in members:
                st.markdown(f"- {wilayah}")
    
    st.markdown("---")
    
    # Karakteristik cluster
    if not df_merged.empty and 'Cluster' in df_merged.columns:
        st.markdown("### 📊 Karakteristik Curah Hujan per Cluster")
        
        cluster_stats = df_merged.groupby('Cluster')['PRECTOTCORR'].agg([
            ('rata_rata', 'mean'),
            ('median', 'median'),
            ('min', 'min'),
            ('max', 'max'),
            ('std', 'std')
        ]).round(2).reset_index()
        
        st.dataframe(
            cluster_stats.style.background_gradient(subset=['rata_rata'], cmap='YlOrRd'),
            use_container_width=True,
            hide_index=True
        )
        
        # Boxplot comparison
        fig_box = px.box(
            df_merged,
            x='Cluster',
            y='PRECTOTCORR',
            color='Cluster',
            title='Perbandingan Distribusi Curah Hujan Antar Cluster',
            labels={'PRECTOTCORR': 'Curah Hujan (mm/hari)', 'Cluster': 'Cluster'},
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig_box, use_container_width=True)

# ============================================================================
# TAB 3: STATISTIK CLUSTER
# ============================================================================
with tab3:
    st.markdown("### 📊 Statistik Detail per Cluster")
    
    cluster_stats = get_cluster_statistics()
    
    if not cluster_stats.empty:
        st.dataframe(
            cluster_stats.style.format({
                'mean': '{:.2f}',
                'median': '{:.2f}',
                'std': '{:.2f}',
                'min': '{:.2f}',
                'max': '{:.2f}',
                'q25': '{:.2f}',
                'q75': '{:.2f}'
            }).background_gradient(subset=['mean'], cmap='RdYlGn_r'),
            use_container_width=True,
            hide_index=True
        )
        
        # Radar chart untuk perbandingan
        st.markdown("### 🕸️ Radar Chart Perbandingan Cluster")
        
        categories = ['Rata-rata', 'Median', 'Std Dev', 'Range']
        
        fig_radar = go.Figure()
        
        for _, row in cluster_stats.iterrows():
            cluster_id = int(row['Cluster'])
            values = [
                row['mean'],
                row['median'],
                row['std'],
                row['max'] - row['min']
            ]
            
            fig_radar.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name=f'Cluster {cluster_id}'
            ))
        
        fig_radar.update_layout(
            polar=dict(radialaxis=dict(visible=True)),
            showlegend=True,
            title='Perbandingan Karakteristik Cluster'
        )
        
        st.plotly_chart(fig_radar, use_container_width=True)

# ============================================================================
# TAB 4: DTW HEATMAP
# ============================================================================
with tab4:
    st.markdown("### 🔥 DTW Distance Matrix Heatmap")
    st.info("Heatmap ini menunjukkan jarak (dissimilarity) antar wilayah berdasarkan pola time series curah hujan")
    
    if not dtw_matrix.empty:
        # Heatmap
        fig_heatmap = px.imshow(
            dtw_matrix,
            labels=dict(x="Wilayah", y="Wilayah", color="DTW Distance"),
            x=dtw_matrix.columns,
            y=dtw_matrix.index,
            color_continuous_scale='Viridis',
            aspect='auto'
        )
        
        fig_heatmap.update_xaxes(tickangle=90, tickfont=dict(size=8))
        fig_heatmap.update_yaxes(tickfont=dict(size=8))
        fig_heatmap.update_layout(height=700)
        
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
        # Interpretasi
        st.markdown("#### 📖 Interpretasi")
        st.markdown("""
        - **Warna Gelap (rendah)**: Wilayah dengan pola curah hujan yang **mirip**
        - **Warna Terang (tinggi)**: Wilayah dengan pola curah hujan yang **berbeda**
        - **Diagonal**: Jarak wilayah dengan dirinya sendiri (selalu 0)
        """)
    else:
        st.warning("⚠️ Data DTW matrix tidak ditemukan")

# ============================================================================
# TAB 5: AI INSIGHTS
# ============================================================================
with tab5:
    st.markdown("### 🤖 AI Analysis of Clustering Results")
    
    gemini = get_gemini_handler()
    
    if gemini.is_configured:
        if st.button("🔮 Explain Clustering Results", type="primary", use_container_width=True):
            with st.spinner("🤔 AI sedang menganalisis hasil clustering..."):
                # Prepare cluster info
                cluster_info = ""
                for cluster_id, members in sorted(get_cluster_members().items()):
                    cluster_info += f"\n**Cluster {cluster_id}** ({len(members)} wilayah):\n"
                    cluster_info += f"Wilayah: {', '.join(members[:5])}"
                    if len(members) > 5:
                        cluster_info += f" ... (+{len(members)-5} lainnya)"
                    cluster_info += "\n"
                
                # Get statistics
                if not df_merged.empty and 'Cluster' in df_merged.columns:
                    stats = df_merged.groupby('Cluster')['PRECTOTCORR'].agg(['mean', 'std']).round(2)
                    cluster_info += f"\n\nStatistik Curah Hujan:\n{stats.to_string()}"
                
                prompt = f"""
Jelaskan hasil clustering curah hujan Jawa Timur berikut:

{cluster_info}

Metodologi: Fuzzy C-Medoids dengan DTW Distance
Jumlah Cluster: {df_cluster['Cluster'].nunique()}

Berikan analisis yang mencakup:
1. **Interpretasi Cluster** - Apa karakteristik masing-masing cluster?
2. **Pola Geografis** - Ada pola lokasi geografis yang terlihat?
3. **Implikasi Praktis** - Apa artinya untuk manajemen air/pertanian?
4. **Rekomendasi** - Apa yang bisa dilakukan untuk setiap cluster?

Format markdown dengan emoji, Bahasa Indonesia.
"""
                
                insight = gemini.generate_insight(prompt)
                
                st.markdown("---")
                st.markdown(insight)
        
        st.markdown("---")
        st.markdown("#### ❓ Tanya tentang Clustering")
        
        question = st.text_input(
            "Pertanyaan",
            placeholder="Contoh: Mengapa Malang dan Batu satu cluster?"
        )
        
        if question:
            with st.spinner("🤔 AI sedang menjawab..."):
                cluster_context = f"Hasil clustering:\n{df_cluster.to_string()}"
                answer = gemini.answer_question(question, cluster_context)
                st.info(answer)
    else:
        st.warning("⚠️ Gemini AI belum dikonfigurasi")
    
    # Model evaluation metrics
    if not fcm_eval.empty:
        st.markdown("---")
        st.markdown("### 📈 Evaluasi Model")
        
        st.dataframe(fcm_eval, use_container_width=True, hide_index=True)
        
        st.markdown("""
        **Metrik Evaluasi:**
        - **c**: Jumlah cluster
        - **m**: Fuzzifier parameter
        - **J**: Objective function (semakin kecil semakin baik)
        - **XieBeni**: Xie-Beni Index (semakin kecil semakin baik)
        - **Converged**: Apakah algoritma konvergen
        """)

# Footer
st.markdown("---")
st.caption("🎯 Clustering Results | Fuzzy C-Medoids + DTW Distance")
