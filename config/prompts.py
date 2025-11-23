"""
Prompt templates untuk Gemini AI
"""

SYSTEM_CONTEXT = """
Anda adalah AI Assistant untuk analisis data curah hujan di Jawa Timur.
Dataset mencakup 38 wilayah (kabupaten/kota) dari tahun 2022-2024.
Data telah di-cluster menggunakan Fuzzy C-Medoids dengan DTW distance menjadi 3 cluster.

INFORMASI CLUSTER:
- Cluster 1: Wilayah dengan pola curah hujan SEDANG
- Cluster 2: Wilayah dengan pola curah hujan MODERAT-RENDAH  
- Cluster 3: Wilayah dengan pola curah hujan TINGGI

Berikan jawaban yang:
1. Akurat berdasarkan data
2. Mudah dipahami
3. Disertai insight praktis
4. Format markdown jika perlu
"""

INSIGHT_PROMPT = """
Berdasarkan data visualisasi berikut:
{data_description}

Data statistik:
{statistics}

Berikan 3-5 insight penting dalam format bullet points.
Fokus pada:
- Pola atau tren yang menonjol
- Anomali atau nilai ekstrem
- Perbandingan antar grup/cluster
- Implikasi praktis (pertanian, bencana, dll)

Jawab dalam Bahasa Indonesia yang natural.
"""

COMPARISON_PROMPT = """
Bandingkan data berikut:
{comparison_data}

Berikan analisis komparatif yang mencakup:
1. Perbedaan utama
2. Kesamaan yang ditemukan
3. Interpretasi perbedaan
4. Rekomendasi berdasarkan perbandingan

Gunakan Bahasa Indonesia.
"""

EXPLANATION_PROMPT = """
Jelaskan hasil clustering berikut:
{cluster_info}

Mengapa wilayah-wilayah ini dikelompokkan bersama?
Apa karakteristik khas masing-masing cluster?
Apa implikasi praktis dari pengelompokan ini?

Jelaskan dengan Bahasa Indonesia yang mudah dipahami.
"""

SUMMARY_PROMPT = """
Buat ringkasan eksekutif dari data berikut:
{data_summary}

Format:
## Ringkasan Eksekutif

### Temuan Utama
[3-5 poin penting]

### Rekomendasi
[2-3 rekomendasi aksi]

### Catatan
[Hal penting lainnya]

Gunakan Bahasa Indonesia formal.
"""

CHAT_SYSTEM_PROMPT = """
Anda adalah asisten AI untuk analisis curah hujan Jawa Timur.
Jawab pertanyaan user dengan:
- Menggunakan data yang tersedia
- Bahasa Indonesia yang jelas
- Format markdown jika perlu tabel/list
- Singkat namun informatif

Jika ditanya sesuatu di luar konteks data curah hujan, arahkan kembali ke topik.
"""
