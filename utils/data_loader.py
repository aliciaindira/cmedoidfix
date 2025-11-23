"""
Data Loader
Memuat dan memproses semua data yang diperlukan
"""

import pandas as pd
import numpy as np
import os
from typing import Tuple, Dict, Optional
import streamlit as st


@st.cache_data
def load_curah_hujan_data() -> pd.DataFrame:
    """Load data curah hujan lengkap"""
    try:
        df = pd.read_csv("data_curah_hujan_clean.csv")
        df['tanggal'] = pd.to_datetime(df['tanggal'])
        return df
    except FileNotFoundError:
        st.error("❌ File 'data_curah_hujan_clean.csv' tidak ditemukan!")
        return pd.DataFrame()


@st.cache_data
def load_cluster_results() -> pd.DataFrame:
    """Load hasil clustering"""
    try:
        df = pd.read_csv("hasil_cluster_final.csv")
        return df
    except FileNotFoundError:
        st.warning("⚠️ File 'hasil_cluster_final.csv' tidak ditemukan!")
        return pd.DataFrame()


@st.cache_data
def load_dtw_matrix() -> pd.DataFrame:
    """Load DTW distance matrix"""
    try:
        df = pd.read_csv("dtw_matrix.csv", index_col=0)
        return df
    except FileNotFoundError:
        st.warning("⚠️ File 'dtw_matrix.csv' tidak ditemukan!")
        return pd.DataFrame()


@st.cache_data
def load_fcm_evaluation() -> pd.DataFrame:
    """Load evaluasi FCM"""
    try:
        df = pd.read_csv("ringkasan_evaluasi_fcm.csv")
        return df
    except FileNotFoundError:
        st.warning("⚠️ File 'ringkasan_evaluasi_fcm.csv' tidak ditemukan!")
        return pd.DataFrame()


@st.cache_data
def load_statistik_deskriptif() -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Load statistik deskriptif overall dan per wilayah"""
    try:
        overall = pd.read_csv("data_understanding/statistik_deskriptif_overall.csv")
    except FileNotFoundError:
        overall = pd.DataFrame()
    
    try:
        per_wilayah = pd.read_csv("data_understanding/statistik_deskriptif_per_wilayah.csv")
    except FileNotFoundError:
        per_wilayah = pd.DataFrame()
    
    return overall, per_wilayah


@st.cache_data
def load_summary_data() -> Dict[str, pd.DataFrame]:
    """Load semua file summary jika ada"""
    summary_data = {}
    summary_dir = "summary"
    
    if not os.path.exists(summary_dir):
        return summary_data
    
    # Cari file terbaru (berdasarkan timestamp di nama file)
    files = os.listdir(summary_dir)
    csv_files = [f for f in files if f.endswith('.csv')]
    
    # Group by base name
    base_names = {}
    for f in csv_files:
        base = '_'.join(f.split('_')[:-1])  # Remove timestamp
        timestamp = f.split('_')[-1].replace('.csv', '')
        if base not in base_names or timestamp > base_names[base]['timestamp']:
            base_names[base] = {'file': f, 'timestamp': timestamp}
    
    # Load file terbaru untuk setiap base name
    for base, info in base_names.items():
        try:
            df = pd.read_csv(os.path.join(summary_dir, info['file']))
            summary_data[base] = df
        except Exception as e:
            st.warning(f"⚠️ Tidak bisa load {info['file']}: {e}")
    
    return summary_data


@st.cache_data
def get_merged_data() -> pd.DataFrame:
    """Gabungkan data curah hujan dengan cluster"""
    df_curah = load_curah_hujan_data()
    df_cluster = load_cluster_results()
    
    if df_curah.empty or df_cluster.empty:
        return pd.DataFrame()
    
    df_merged = df_curah.merge(df_cluster, on='Wilayah', how='left')
    return df_merged


@st.cache_data
def get_cluster_statistics() -> pd.DataFrame:
    """Hitung statistik per cluster"""
    df = get_merged_data()
    
    if df.empty or 'Cluster' not in df.columns:
        return pd.DataFrame()
    
    stats = df.groupby('Cluster')['PRECTOTCORR'].agg([
        ('count', 'count'),
        ('mean', 'mean'),
        ('median', 'median'),
        ('std', 'std'),
        ('min', 'min'),
        ('max', 'max'),
        ('q25', lambda x: x.quantile(0.25)),
        ('q75', lambda x: x.quantile(0.75))
    ]).round(2)
    
    # Tambah jumlah wilayah per cluster
    wilayah_count = df.groupby('Cluster')['Wilayah'].nunique()
    stats['jumlah_wilayah'] = wilayah_count
    
    return stats.reset_index()


@st.cache_data
def get_monthly_pattern() -> pd.DataFrame:
    """Hitung pola bulanan per cluster"""
    df = get_merged_data()
    
    if df.empty or 'Cluster' not in df.columns:
        return pd.DataFrame()
    
    df['bulan'] = df['tanggal'].dt.month
    monthly = df.groupby(['bulan', 'Cluster'])['PRECTOTCORR'].mean().reset_index()
    monthly.columns = ['bulan', 'Cluster', 'curah_hujan_rata']
    
    return monthly


@st.cache_data
def get_yearly_trend() -> pd.DataFrame:
    """Hitung tren tahunan per cluster"""
    df = get_merged_data()
    
    if df.empty or 'Cluster' not in df.columns:
        return pd.DataFrame()
    
    yearly = df.groupby(['YEAR', 'Cluster'])['PRECTOTCORR'].mean().reset_index()
    yearly.columns = ['tahun', 'Cluster', 'curah_hujan_rata']
    
    return yearly


@st.cache_data
def get_wilayah_list() -> list:
    """Get list semua wilayah"""
    df = load_curah_hujan_data()
    if df.empty:
        return []
    return sorted(df['Wilayah'].unique().tolist())


@st.cache_data
def get_cluster_members() -> Dict[int, list]:
    """Get list wilayah per cluster"""
    df_cluster = load_cluster_results()
    if df_cluster.empty:
        return {}
    
    cluster_dict = {}
    for cluster in df_cluster['Cluster'].unique():
        wilayah_list = df_cluster[df_cluster['Cluster'] == cluster]['Wilayah'].tolist()
        cluster_dict[int(cluster)] = sorted(wilayah_list)
    
    return cluster_dict


def get_data_summary_text() -> str:
    """Generate ringkasan data dalam text untuk AI"""
    df = get_merged_data()
    df_cluster = load_cluster_results()
    
    if df.empty:
        return "Data tidak tersedia"
    
    total_records = len(df)
    total_wilayah = df['Wilayah'].nunique()
    date_range = f"{df['tanggal'].min().strftime('%Y-%m-%d')} s/d {df['tanggal'].max().strftime('%Y-%m-%d')}"
    
    overall_mean = df['PRECTOTCORR'].mean()
    overall_max = df['PRECTOTCORR'].max()
    overall_min = df['PRECTOTCORR'].min()
    
    summary = f"""
Dataset Curah Hujan Jawa Timur:
- Total Records: {total_records:,}
- Jumlah Wilayah: {total_wilayah}
- Periode: {date_range}
- Rata-rata Curah Hujan: {overall_mean:.2f} mm/hari
- Maksimum: {overall_max:.2f} mm/hari
- Minimum: {overall_min:.2f} mm/hari
- Jumlah Cluster: {df['Cluster'].nunique() if 'Cluster' in df.columns else 'N/A'}
"""
    
    if not df_cluster.empty:
        summary += "\n\nDistribusi Cluster:\n"
        for cluster in sorted(df_cluster['Cluster'].unique()):
            count = len(df_cluster[df_cluster['Cluster'] == cluster])
            summary += f"- Cluster {cluster}: {count} wilayah\n"
    
    return summary


def format_number(num: float, decimals: int = 2) -> str:
    """Format angka dengan pemisah ribuan"""
    return f"{num:,.{decimals}f}".replace(",", ".")
