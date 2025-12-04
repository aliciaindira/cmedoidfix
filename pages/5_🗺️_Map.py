"""
🗺️ Geographic Map
Peta interaktif Jawa Timur dengan marker clustering
"""

import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from utils.data_loader import (
    load_cluster_results,
    get_merged_data,
    get_cluster_members
)
from utils.gemini_handler import get_gemini_handler

st.set_page_config(page_title="Geographic Map", page_icon="🗺️", layout="wide")

st.title("🗺️ Peta Geografis Clustering")
st.markdown("Visualisasi lokasi wilayah dengan cluster berdasarkan pola curah hujan")

# Load data
df_cluster = load_cluster_results()
df_merged = get_merged_data()

if df_cluster.empty:
    st.error("❌ Data clustering tidak ditemukan!")
    st.stop()

# Koordinat geografis untuk setiap wilayah di Jawa Timur
# Format: [latitude, longitude]
coordinates = {
    # Kabupaten
    "Kabupaten Bangkalan": [-7.0484, 112.7488],
    "Kabupaten Banyuwangi": [-8.2193, 114.3691],
    "Kabupaten Blitar": [-8.0983, 112.1681],
    "Kabupaten Bojonegoro": [-7.1502, 111.8817],
    "Kabupaten Bondowoso": [-7.9136, 113.8212],
    "Kabupaten Gresik": [-7.1554, 112.6544],
    "Kabupaten Jember": [-8.1721, 113.6994],
    "Kabupaten Jombang": [-7.5459, 112.2333],
    "Kabupaten Kediri": [-7.8486, 112.0183],
    "Kabupaten Lamongan": [-7.1177, 112.4178],
    "Kabupaten Lumajang": [-8.1334, 113.2248],
    "Kabupaten Madiun": [-7.6298, 111.6739],
    "Kabupaten Magetan": [-7.6475, 111.3406],
    "Kabupaten Malang": [-8.1661, 112.7071],
    "Kabupaten Mojokerto": [-7.4732, 112.5994],
    "Kabupaten Nganjuk": [-7.6051, 111.9045],
    "Kabupaten Ngawi": [-7.4038, 111.4464],
    "Kabupaten Pacitan": [-8.2068, 111.0918],
    "Kabupaten Pamekasan": [-7.1568, 113.4746],
    "Kabupaten Pasuruan": [-7.6453, 112.9075],
    "Kabupaten Ponorogo": [-7.8674, 111.4618],
    "Kabupaten Probolinggo": [-7.7543, 113.2159],
    "Kabupaten Sampang": [-7.1867, 113.2391],
    "Kabupaten Sidoarjo": [-7.4509, 112.7186],
    "Kabupaten Situbondo": [-7.7063, 114.0096],
    "Kabupaten Sumenep": [-7.0174, 113.8554],
    "Kabupaten Trenggalek": [-8.0502, 111.7095],
    "Kabupaten Tuban": [-6.8978, 111.9550],
    "Kabupaten Tulungagung": [-8.0657, 111.9027],
    
    # Kota
    "Kota Batu": [-7.8705, 112.5276],
    "Kota Blitar": [-8.0983, 112.1681],
    "Kota Kediri": [-7.8164, 112.0121],
    "Kota Madiun": [-7.6298, 111.5239],
    "Kota Malang": [-7.9797, 112.6304],
    "Kota Mojokerto": [-7.4664, 112.4338],
    "Kota Pasuruan": [-7.6453, 112.9075],
    "Kota Probolinggo": [-7.7543, 113.2159],
    "Kota Surabaya": [-7.2575, 112.7521]
}

# Merge coordinates dengan cluster data
df_map = df_cluster.copy()
df_map['Latitude'] = df_map['Wilayah'].map(lambda x: coordinates.get(x, [None, None])[0])
df_map['Longitude'] = df_map['Wilayah'].map(lambda x: coordinates.get(x, [None, None])[1])

# Remove wilayah tanpa koordinat
df_map = df_map.dropna(subset=['Latitude', 'Longitude'])

# Cluster colors
cluster_colors = {
    1: '#2ecc71',  # Green
    2: '#e74c3c',  # Red
    3: '#3498db'   # Blue
}

cluster_names = {
    1: 'Cluster 1 - Sedang',
    2: 'Cluster 2 - Moderat-Rendah',
    3: 'Cluster 3 - Tinggi'
}

# Sidebar controls
with st.sidebar:
    st.markdown("### 🎨 Pengaturan Peta")
    
    # Cluster filter
    show_clusters = st.multiselect(
        "Tampilkan Cluster",
        options=sorted(df_map['Cluster'].unique()),
        default=sorted(df_map['Cluster'].unique())
    )
    
    # Map style
    map_style = st.selectbox(
        "Gaya Peta",
        ["OpenStreetMap", "CartoDB Positron", "CartoDB Dark Matter"],
        index=0
    )
    
    # Marker size
    marker_size = st.slider("Ukuran Marker", 5, 20, 10)
    
    st.markdown("---")
    
    # Legend
    st.markdown("### 🎯 Legenda Cluster")
    for cluster_id in sorted(df_map['Cluster'].unique()):
        color = cluster_colors[cluster_id]
        count = len(df_map[df_map['Cluster'] == cluster_id])
        st.markdown(
            f"<div style='padding: 5px; margin: 5px 0;'>"
            f"<span style='background-color: {color}; padding: 5px 10px; border-radius: 3px; color: white; font-weight: bold;'>"
            f"●</span> {cluster_names[cluster_id]} ({count} wilayah)"
            f"</div>",
            unsafe_allow_html=True
        )

# Filter data berdasarkan pilihan
df_filtered = df_map[df_map['Cluster'].isin(show_clusters)]

# Statistics
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("📍 Total Wilayah", len(df_filtered))
with col2:
    st.metric("🎯 Cluster Ditampilkan", len(show_clusters))
with col3:
    if not df_merged.empty:
        avg_rain = df_merged[df_merged['Wilayah'].isin(df_filtered['Wilayah'])]['PRECTOTCORR'].mean()
        st.metric("☔ Rata-rata Hujan", f"{avg_rain:.2f} mm/hari")
with col4:
    st.metric("🗺️ Koordinat Valid", len(df_filtered))

st.markdown("---")

# Create map
tabs = st.tabs(["🗺️ Peta Interaktif", "📊 Tabel Data", "🤖 AI Analysis"])

with tabs[0]:
    st.markdown("### 🗺️ Peta Clustering Wilayah Jawa Timur")
    
    # Map center (Jawa Timur center)
    center_lat = -7.5
    center_lon = 112.5
    
    # Tentukan tile berdasarkan pilihan
    tiles_map = {
        "OpenStreetMap": "OpenStreetMap",
        "CartoDB Positron": "CartoDB positron",
        "CartoDB Dark Matter": "CartoDB dark_matter"
    }
    
    # Create folium map
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=8,
        tiles=tiles_map[map_style]
    )
    
    # Add markers
    for idx, row in df_filtered.iterrows():
        # Get cluster info
        cluster_id = int(row['Cluster'])
        color = cluster_colors[cluster_id]
        
        # Get statistics jika ada
        popup_text = f"<b>{row['Wilayah']}</b><br>"
        popup_text += f"Cluster: {cluster_id}<br>"
        
        if not df_merged.empty:
            wilayah_data = df_merged[df_merged['Wilayah'] == row['Wilayah']]
            if not wilayah_data.empty:
                avg = wilayah_data['PRECTOTCORR'].mean()
                max_val = wilayah_data['PRECTOTCORR'].max()
                min_val = wilayah_data['PRECTOTCORR'].min()
                popup_text += f"Rata-rata: {avg:.2f} mm/hari<br>"
                popup_text += f"Max: {max_val:.2f} mm/hari<br>"
                popup_text += f"Min: {min_val:.2f} mm/hari"
        
        # Add marker
        folium.CircleMarker(
            location=[row['Latitude'], row['Longitude']],
            radius=marker_size,
            popup=folium.Popup(popup_text, max_width=250),
            tooltip=row['Wilayah'],
            color=color,
            fill=True,
            fillColor=color,
            fillOpacity=0.7,
            weight=2
        ).add_to(m)
    
    # Display map
    map_data = st_folium(m, width=None, height=600, returned_objects=[])
    
    # Download button using HTML export
    st.markdown("---")
    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        # Save map to HTML
        map_html = m._repr_html_()
        st.download_button(
            label="📥 Download Peta (HTML)",
            data=map_html,
            file_name="peta_clustering_jatim.html",
            mime="text/html",
            use_container_width=True,
            help="Download peta sebagai file HTML yang bisa dibuka di browser"
        )
    
    # Info
    st.info("""
    💡 **Tips:**
    - Klik marker untuk melihat detail wilayah
    - Zoom in/out dengan scroll mouse atau tombol +/-
    - Drag untuk menggeser peta
    - Filter cluster di sidebar untuk fokus pada cluster tertentu
    - Download peta sebagai HTML dan buka di browser untuk screenshot/print
    """)

with tabs[1]:
    st.markdown("### 📊 Data Wilayah & Koordinat")
    
    # Show sortable table
    df_display = df_filtered[['Wilayah', 'Cluster', 'Latitude', 'Longitude']].copy()
    
    # Add statistics if available
    if not df_merged.empty:
        stats_dict = {}
        for wilayah in df_display['Wilayah']:
            wilayah_data = df_merged[df_merged['Wilayah'] == wilayah]
            if not wilayah_data.empty:
                stats_dict[wilayah] = {
                    'Rata-rata': wilayah_data['PRECTOTCORR'].mean(),
                    'Maksimum': wilayah_data['PRECTOTCORR'].max(),
                    'Minimum': wilayah_data['PRECTOTCORR'].min()
                }
        
        if stats_dict:
            df_stats = pd.DataFrame(stats_dict).T
            df_display = df_display.merge(
                df_stats,
                left_on='Wilayah',
                right_index=True,
                how='left'
            )
    
    # Sort options
    sort_col = st.selectbox(
        "Urutkan berdasarkan",
        options=df_display.columns.tolist(),
        index=0
    )
    
    sort_order = st.radio("Urutan", ["Ascending", "Descending"], horizontal=True)
    
    df_sorted = df_display.sort_values(
        by=sort_col,
        ascending=(sort_order == "Ascending")
    )
    
    # Display table
    st.dataframe(
        df_sorted.style.format({
            'Latitude': '{:.4f}',
            'Longitude': '{:.4f}',
            'Rata-rata': '{:.2f}' if 'Rata-rata' in df_sorted.columns else None,
            'Maksimum': '{:.2f}' if 'Maksimum' in df_sorted.columns else None,
            'Minimum': '{:.2f}' if 'Minimum' in df_sorted.columns else None
        }).background_gradient(subset=['Cluster'], cmap='Set2'),
        use_container_width=True,
        height=400
    )
    
    # Download
    csv = df_sorted.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Data (CSV)",
        data=csv,
        file_name="data_geografis_cluster.csv",
        mime="text/csv"
    )

with tabs[2]:
    st.markdown("### 🤖 AI Geographic Analysis")
    
    gemini = get_gemini_handler()
    
    if gemini.is_configured:
        if st.button("🔮 Analyze Geographic Patterns", type="primary", use_container_width=True):
            with st.spinner("🤔 AI sedang menganalisis pola geografis..."):
                # Prepare geographic context
                geo_context = f"""
Distribusi Geografis Cluster di Jawa Timur:

{chr(10).join([f'{cluster_names[k]}: {len([w for w in get_cluster_members()[k]])} wilayah' for k in sorted(get_cluster_members().keys())])}

Wilayah per Cluster:
"""
                for cluster_id, members in sorted(get_cluster_members().items()):
                    geo_context += f"\n{cluster_names[cluster_id]}:\n"
                    geo_context += f"{', '.join(members)}\n"
                
                if not df_merged.empty:
                    cluster_stats = df_merged.groupby('Cluster')['PRECTOTCORR'].agg(['mean', 'std']).round(2)
                    geo_context += f"\n\nStatistik Curah Hujan:\n{cluster_stats.to_string()}"
                
                prompt = f"""
Analisis pola geografis clustering curah hujan Jawa Timur:

{geo_context}

Berikan analisis yang mencakup:
1. **Pola Geografis** - Ada pola lokasi yang terlihat? (Utara-Selatan, Timur-Barat, Pesisir-Pegunungan)
2. **Karakteristik Regional** - Apa yang membedakan setiap cluster secara geografis?
3. **Faktor Topografi** - Bagaimana topografi mempengaruhi pengelompokan?
4. **Implikasi Praktis** - Apa artinya untuk manajemen sumber daya air regional?
5. **Rekomendasi** - Saran untuk kebijakan berbasis lokasi geografis

Format markdown dengan emoji, Bahasa Indonesia.
"""
                
                insight = gemini.generate_insight(prompt)
                
                st.markdown("---")
                st.markdown(insight)
        
        st.markdown("---")
        st.markdown("#### ❓ Tanya tentang Pola Geografis")
        
        question = st.text_input(
            "Pertanyaan",
            placeholder="Contoh: Mengapa wilayah pesisir utara berbeda dengan selatan?"
        )
        
        if question:
            with st.spinner("🤔 AI sedang menjawab..."):
                geo_data = f"Data geografis:\n{df_display.to_string()}"
                answer = gemini.answer_question(question, geo_data)
                st.info(answer)
    else:
        st.warning("⚠️ Gemini AI belum dikonfigurasi")

# Footer
st.markdown("---")
st.caption("🗺️ Geographic Map | Clustering Curah Hujan Jawa Timur")
