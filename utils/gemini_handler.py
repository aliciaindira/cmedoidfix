"""
Gemini AI Handler
Menangani semua interaksi dengan Google Gemini API
"""

import os
import google.generativeai as genai
from typing import Optional, Dict, List
import streamlit as st
from config.prompts import SYSTEM_CONTEXT, CHAT_SYSTEM_PROMPT


class GeminiHandler:
    """Handler untuk Google Gemini AI"""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Gemini handler
        
        Args:
            api_key: Google Gemini API key. Jika None, akan coba dari environment
        """
        if api_key is None:
            api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key or api_key == "your_gemini_api_key_here":
            self.api_key = None
            self.model = None
            self.is_configured = False
        else:
            try:
                genai.configure(api_key=api_key)
                self.model = genai.GenerativeModel('gemini-2.5-flash')
                self.api_key = api_key
                self.is_configured = True
            except Exception as e:
                self.api_key = None
                self.model = None
                self.is_configured = False
                st.warning(f"⚠️ Gemini AI tidak dapat diinisialisasi: {str(e)}")
    
    def generate_insight(self, prompt: str, data_context: str = "") -> str:
        """
        Generate insight dari data
        
        Args:
            prompt: Template prompt
            data_context: Konteks data tambahan
            
        Returns:
            Generated text atau pesan error
        """
        if not self.is_configured:
            return "⚠️ Gemini AI belum dikonfigurasi. Silakan masukkan API key di sidebar."
        
        try:
            full_prompt = f"{SYSTEM_CONTEXT}\n\n{prompt}"
            if data_context:
                full_prompt += f"\n\nKonteks Data:\n{data_context}"
            
            response = self.model.generate_content(full_prompt)
            return response.text
        except Exception as e:
            return f"❌ Error generating insight: {str(e)}"
    
    def chat(self, message: str, chat_history: Optional[List[Dict]] = None) -> str:
        """
        Chat dengan AI
        
        Args:
            message: Pesan user
            chat_history: Riwayat chat sebelumnya
            
        Returns:
            Response dari AI
        """
        if not self.is_configured:
            return "⚠️ Gemini AI belum dikonfigurasi. Silakan masukkan API key di sidebar."
        
        try:
            # Build context dari history
            context = CHAT_SYSTEM_PROMPT + "\n\n"
            if chat_history:
                for msg in chat_history[-5:]:  # Ambil 5 pesan terakhir
                    context += f"{msg['role']}: {msg['content']}\n"
            
            context += f"User: {message}\nAssistant:"
            
            response = self.model.generate_content(context)
            return response.text
        except Exception as e:
            return f"❌ Error dalam chat: {str(e)}"
    
    def explain_visualization(self, viz_type: str, data_summary: str) -> str:
        """
        Jelaskan visualisasi dengan AI
        
        Args:
            viz_type: Tipe visualisasi (line, bar, heatmap, etc)
            data_summary: Ringkasan data yang divisualisasikan
            
        Returns:
            Penjelasan AI
        """
        prompt = f"""
        Jelaskan visualisasi {viz_type} berikut:
        
        {data_summary}
        
        Berikan penjelasan yang mencakup:
        1. Apa yang ditampilkan visualisasi ini
        2. Pola atau tren yang terlihat
        3. Insight penting untuk diperhatikan
        
        Jawab dalam Bahasa Indonesia, 2-3 paragraf.
        """
        
        return self.generate_insight(prompt)
    
    def generate_report_section(self, section_title: str, data: str) -> str:
        """
        Generate section untuk report
        
        Args:
            section_title: Judul section
            data: Data untuk section
            
        Returns:
            Generated report section
        """
        prompt = f"""
        Buat section laporan untuk: {section_title}
        
        Data:
        {data}
        
        Format:
        ## {section_title}
        
        [Penjelasan 2-3 paragraf]
        
        ### Temuan Kunci
        - [Poin 1]
        - [Poin 2]
        - [Poin 3]
        
        Gunakan Bahasa Indonesia formal.
        """
        
        return self.generate_insight(prompt)
    
    def answer_question(self, question: str, relevant_data: str) -> str:
        """
        Jawab pertanyaan tentang data
        
        Args:
            question: Pertanyaan user
            relevant_data: Data yang relevan untuk menjawab
            
        Returns:
            Jawaban AI
        """
        prompt = f"""
        Pertanyaan: {question}
        
        Data yang tersedia:
        {relevant_data}
        
        Jawab pertanyaan berdasarkan data di atas.
        Jika data tidak cukup untuk menjawab, katakan itu dengan jelas.
        
        Gunakan Bahasa Indonesia.
        """
        
        return self.generate_insight(prompt)


# Singleton instance
_gemini_handler = None

def get_gemini_handler(api_key: Optional[str] = None) -> GeminiHandler:
    """
    Get atau create Gemini handler instance
    
    Args:
        api_key: Optional API key
        
    Returns:
        GeminiHandler instance
    """
    global _gemini_handler
    if _gemini_handler is None or api_key is not None:
        _gemini_handler = GeminiHandler(api_key)
    return _gemini_handler
