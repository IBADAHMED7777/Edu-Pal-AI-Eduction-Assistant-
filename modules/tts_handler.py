"""
Text-to-Speech Handler Module
Handles audio generation from text using gTTS
"""

from gtts import gTTS
import os
import hashlib
from datetime import datetime

class TTSHandler:
    def __init__(self):
        self.audio_folder = None
    
    def generate_audio(self, text, output_folder):
        """Generate audio file from text"""
        try:
            # Create audio subfolder
            audio_folder = os.path.join(output_folder, 'audio')
            os.makedirs(audio_folder, exist_ok=True)
            
            # Generate unique filename based on content hash and timestamp
            text_hash = hashlib.md5(text.encode()).hexdigest()[:8]
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"audio_{timestamp}_{text_hash}.mp3"
            filepath = os.path.join(audio_folder, filename)
            
            # Generate audio using gTTS with natural-sounding voice
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save(filepath)
            
            return filepath
        
        except Exception as e:
            print(f"Error generating audio: {e}")
            return None
    
    def generate_chunked_audio(self, text, output_folder, chunk_size=500):
        """Generate audio in chunks for longer texts"""
        try:
            # Split text into chunks
            words = text.split()
            chunks = []
            current_chunk = []
            current_length = 0
            
            for word in words:
                current_chunk.append(word)
                current_length += len(word) + 1
                
                if current_length >= chunk_size:
                    chunks.append(' '.join(current_chunk))
                    current_chunk = []
                    current_length = 0
            
            if current_chunk:
                chunks.append(' '.join(current_chunk))
            
            # Generate audio for each chunk
            audio_files = []
            for i, chunk in enumerate(chunks):
                audio_file = self.generate_audio(chunk, output_folder)
                if audio_file:
                    audio_files.append(audio_file)
            
            return audio_files
        
        except Exception as e:
            print(f"Error generating chunked audio: {e}")
            return []