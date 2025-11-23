"""
🤖 AI Assistant
Chat interaktif dengan Gemini AI tentang data curah hujan
"""

import streamlit as st
import pandas as pd
from utils.data_loader import (
    get_merged_data,
    load_cluster_results,
    get_data_summary_text,
    get_cluster_members,
    get_cluster_statistics
)
from utils.gemini_handler import get_gemini_handler
from config.prompts import CHAT_SYSTEM_PROMPT

st.set_page_config(page_title="AI Assistant", page_icon="🤖", layout="wide")

st.title("🤖 AI Assistant")
st.markdown("Chat interaktif dengan Gemini AI untuk mengeksplorasi data curah hujan")

# Initialize Gemini
gemini = get_gemini_handler()

if not gemini.is_configured:
    st.error("❌ Gemini AI belum dikonfigurasi!")
    st.info("💡 Silakan masukkan API key di sidebar halaman utama, lalu refresh halaman ini.")
    st.stop()

# Initialize chat history
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'context_loaded' not in st.session_state:
    st.session_state.context_loaded = False

# Load data untuk context
df = get_merged_data()
df_cluster = load_cluster_results()

# Sidebar - Context & Tools
with st.sidebar:
    st.markdown("### 🛠️ Tools & Context")
    
    # Load context
    if st.button("📊 Load Data Context", use_container_width=True):
        with st.spinner("Loading context..."):
            context_message = f"""
Saya telah memuat konteks data curah hujan Jawa Timur:

{get_data_summary_text()}

Cluster members:
{chr(10).join([f'Cluster {k}: {len(v)} wilayah' for k, v in get_cluster_members().items()])}

Silakan tanya apa saja tentang data ini!
"""
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': context_message
            })
            st.session_state.context_loaded = True
            st.rerun()
    
    st.markdown("---")
    
    # Quick queries
    st.markdown("### ⚡ Pertanyaan Cepat")
    
    quick_questions = {
        "📊 Ringkasan data": "Berikan ringkasan eksekutif dari dataset curah hujan ini",
        "🗺️ Cluster terbanyak": "Cluster mana yang memiliki anggota paling banyak?",
        "🌧️ Wilayah terbasah": "Wilayah mana yang paling basah?",
        "☀️ Wilayah terkering": "Wilayah mana yang paling kering?",
        "📅 Pola musiman": "Jelaskan pola musiman curah hujan di Jawa Timur",
        "💡 Rekomendasi": "Apa rekomendasi untuk manajemen air di masing-masing cluster?"
    }
    
    for label, question in quick_questions.items():
        if st.button(label, use_container_width=True):
            st.session_state.pending_question = question
            st.rerun()
    
    st.markdown("---")
    
    # Clear chat
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.context_loaded = False
        st.rerun()
    
    # Export chat
    if st.session_state.chat_history:
        chat_text = "\n\n".join([
            f"**{msg['role'].upper()}**: {msg['content']}"
            for msg in st.session_state.chat_history
        ])
        
        st.download_button(
            label="📥 Export Chat",
            data=chat_text,
            file_name="chat_history.txt",
            mime="text/plain",
            use_container_width=True
        )

# Main chat interface
st.markdown("### 💬 Chat")

# Display chat history
chat_container = st.container()

with chat_container:
    for message in st.session_state.chat_history:
        if message['role'] == 'user':
            with st.chat_message("user", avatar="👤"):
                st.markdown(message['content'])
        else:
            with st.chat_message("assistant", avatar="🤖"):
                st.markdown(message['content'])

# Handle pending question from quick queries
if 'pending_question' in st.session_state:
    user_input = st.session_state.pending_question
    del st.session_state.pending_question
    
    # Add user message
    st.session_state.chat_history.append({
        'role': 'user',
        'content': user_input
    })
    
    # Generate response
    with st.spinner("🤔 AI sedang berpikir..."):
        # Prepare context dengan mapping lengkap
        data_context = get_data_summary_text()
        
        # ALWAYS include cluster membership
        if not df_cluster.empty:
            cluster_info = "\n\nMapping Wilayah ke Cluster:\n"
            for cluster_id, members in sorted(get_cluster_members().items()):
                cluster_info += f"\nCluster {cluster_id}: {', '.join(members)}\n"
            data_context += cluster_info
        
        response = gemini.answer_question(user_input, data_context)
        
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': response
        })
    
    st.rerun()

# Chat input
user_input = st.chat_input("Tanya sesuatu tentang data curah hujan...")

if user_input:
    # Add user message
    st.session_state.chat_history.append({
        'role': 'user',
        'content': user_input
    })
    
    # Generate response
    with st.spinner("🤔 AI sedang berpikir..."):
        # Prepare context based on question
        data_context = get_data_summary_text()
        
        # ALWAYS include cluster membership untuk semua pertanyaan
        if not df_cluster.empty:
            cluster_info = "\n\nPENTING - Mapping Wilayah ke Cluster:\n"
            for cluster_id, members in sorted(get_cluster_members().items()):
                cluster_info += f"\nCluster {cluster_id}:\n"
                cluster_info += ", ".join(members) + "\n"
            data_context += cluster_info
        
        # Add relevant context based on keywords
        if any(keyword in user_input.lower() for keyword in ['cluster', 'kelompok', 'grup']):
            stats = get_cluster_statistics()
            if not stats.empty:
                data_context += f"\n\nStatistik Detail per Cluster:\n{stats.to_string()}"
        
        # Detect wilayah spesifik yang disebutkan (Surabaya, Malang, dll)
        detected_wilayah = []
        for wilayah in df_cluster['Wilayah'].unique():
            # Ekstrak nama kota/kabupaten saja (tanpa prefix)
            wilayah_clean = wilayah.replace('Kota ', '').replace('Kabupaten ', '').lower()
            if wilayah_clean in user_input.lower():
                detected_wilayah.append(wilayah)
        
        # Jika ada wilayah spesifik disebutkan, load data detailnya
        if detected_wilayah:
            data_context += f"\n\nData Spesifik Wilayah yang Anda tanyakan:\n"
            for wilayah in detected_wilayah:
                # Cluster info
                cluster_row = df_cluster[df_cluster['Wilayah'] == wilayah]
                if not cluster_row.empty:
                    cluster_num = cluster_row.iloc[0]['Cluster']
                    data_context += f"\n{wilayah}:"
                    data_context += f"\n- Cluster: {cluster_num}"
                
                # Statistics
                if not df.empty:
                    wilayah_data = df[df['Wilayah'] == wilayah]['PRECTOTCORR']
                    if not wilayah_data.empty:
                        data_context += f"\n- Rata-rata: {wilayah_data.mean():.2f} mm/hari"
                        data_context += f"\n- Minimum: {wilayah_data.min():.2f} mm/hari"
                        data_context += f"\n- Maksimum: {wilayah_data.max():.2f} mm/hari"
                        data_context += f"\n- Std Dev: {wilayah_data.std():.2f} mm/hari"
                        
                        # Monthly pattern
                        monthly = df[df['Wilayah'] == wilayah].groupby(df['tanggal'].dt.month)['PRECTOTCORR'].mean()
                        data_context += f"\n- Bulan terbasah: {monthly.idxmax()} ({monthly.max():.2f} mm/hari)"
                        data_context += f"\n- Bulan terkering: {monthly.idxmin()} ({monthly.min():.2f} mm/hari)"
        
        if any(keyword in user_input.lower() for keyword in ['bulan', 'musim', 'seasonal']):
            if not df.empty:
                monthly_avg = df.groupby(df['tanggal'].dt.month)['PRECTOTCORR'].mean()
                data_context += f"\n\nPola Bulanan Overall:\n{monthly_avg.to_string()}"
        
        # Generate response
        response = gemini.answer_question(user_input, data_context)
        
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': response
        })
    
    st.rerun()

# Welcome message if no chat history
if not st.session_state.chat_history:
    st.info("""
    👋 **Selamat datang di AI Assistant!**
    
    Saya siap membantu Anda mengeksplorasi data curah hujan Jawa Timur. Anda bisa:
    
    - 🔍 Bertanya tentang pola dan tren curah hujan
    - 📊 Meminta analisis statistik
    - 🗺️ Menanyakan informasi tentang wilayah tertentu
    - 🎯 Bertanya tentang hasil clustering
    - 💡 Meminta rekomendasi dan insight
    
    **Tips:**
    1. Klik "📊 Load Data Context" di sidebar untuk memuat konteks data
    2. Gunakan "⚡ Pertanyaan Cepat" untuk contoh pertanyaan
    3. Atau langsung ketik pertanyaan Anda di bawah!
    
    Ayo mulai chat! 🚀
    """)

# Additional features
st.markdown("---")

with st.expander("📖 Contoh Pertanyaan"):
    st.markdown("""
    **Tentang Data:**
    - "Berikan ringkasan statistik dataset ini"
    - "Berapa total wilayah yang dianalisis?"
    - "Apa periode data yang tersedia?"
    
    **Tentang Clustering:**
    - "Jelaskan karakteristik masing-masing cluster"
    - "Mengapa Malang dan Batu ada di cluster yang sama?"
    - "Cluster mana yang cocok untuk pertanian padi?"
    - "Surabaya masuk cluster berapa?"
    
    **Perbandingan Wilayah:**
    - "Bandingkan pola hujan Surabaya dan Malang"
    - "Lebih basah mana, Banyuwangi atau Probolinggo?"
    - "Beda Kediri dan Blitar apa?"
    - "Wilayah pesisir vs pegunungan, mana lebih basah?"
    
    **Tentang Pola:**
    - "Kapan musim hujan di Jawa Timur?"
    - "Bulan apa yang paling kering?"
    - "Bagaimana tren curah hujan dari 2022 ke 2024?"
    
    **Analisis Lanjutan:**
    - "Apa implikasi pola hujan ini untuk pertanian?"
    - "Wilayah mana yang berisiko kekeringan?"
    - "Rekomendasi untuk Surabaya?"
    """)

with st.expander("ℹ️ Tentang AI Assistant"):
    st.markdown("""
    **AI Assistant** menggunakan **Google Gemini 2.5 Flash** untuk:
    
    - 🧠 Memahami pertanyaan dalam bahasa natural
    - 📊 Menganalisis data curah hujan secara real-time
    - 💡 Memberikan insight dan rekomendasi
    - 📝 Menjawab dengan penjelasan yang mudah dipahami
    
    **Catatan:**
    - Jawaban AI didasarkan pada data yang tersedia
    - AI dapat memberikan interpretasi dan insight tambahan
    - Untuk analisis statistik detail, gunakan halaman visualisasi
    
    **Model:** Gemini 2.5 Flash  
    **Provider:** Google AI
    """)

# Footer
st.markdown("---")
st.caption("🤖 AI Assistant | Powered by Google Gemini 2.5 Flash")
