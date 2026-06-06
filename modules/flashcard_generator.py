"""
Flashcard Generator Module
Generates flashcards for key concepts
"""

import google.generativeai as genai
import os
import re
from dotenv import load_dotenv

load_dotenv()

class FlashcardGenerator:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-3-flash')
    
    def generate_flashcards(self, text):
        """Generate flashcards from text"""
        
        prompt = f"""
        Create 10-15 flashcards to help students remember the key concepts from the following content.
        
        Each flashcard should have:
        - A front side with a question, term, or concept
        - A back side with the answer, definition, or explanation
        - Keep both sides concise and clear
        - Mix different types: definitions, questions, fill-in-the-blanks, etc.
        
        Content:
        {text}
        
        Format each flashcard EXACTLY like this:
        
        Flashcard 1:
        Front: [Question or term]
        Back: [Answer or explanation]
        
        Flashcard 2:
        Front: [Question or term]
        Back: [Answer or explanation]
        
        Generate flashcards:
        """
        
        try:
            response = self.model.generate_content(prompt)
            flashcards = self._parse_flashcard_response(response.text)
            
            return {
                'success': True,
                'flashcards': flashcards,
                'total': len(flashcards)
            }
        
        except Exception as e:
            print(f"Error generating flashcards: {e}")
            return {
                'success': False,
                'error': str(e),
                'flashcards': []
            }
    
    def _parse_flashcard_response(self, response_text):
        """Parse flashcard response into structured format"""
        flashcards = []
        current_flashcard = {}
        lines = response_text.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Match flashcard number
            if re.match(r'Flashcard \d+:', line):
                if current_flashcard:
                    flashcards.append(current_flashcard)
                current_flashcard = {
                    'front': '',
                    'back': ''
                }
            
            # Match front
            elif line.startswith('Front:'):
                if current_flashcard is not None:
                    current_flashcard['front'] = line.replace('Front:', '').strip()
            
            # Match back
            elif line.startswith('Back:'):
                if current_flashcard is not None:
                    current_flashcard['back'] = line.replace('Back:', '').strip()
            
            # Continue multi-line content
            elif current_flashcard:
                if current_flashcard.get('front') and not current_flashcard.get('back') and line and not line.startswith('Flashcard'):
                    current_flashcard['front'] += ' ' + line
                elif current_flashcard.get('back') and line and not line.startswith('Flashcard'):
                    current_flashcard['back'] += ' ' + line
        
        # Add last flashcard
        if current_flashcard and current_flashcard.get('front') and current_flashcard.get('back'):
            flashcards.append(current_flashcard)
        
        return flashcards
    
    def generate_spaced_repetition_schedule(self, num_flashcards):
        """Generate a spaced repetition study schedule"""
        schedule = {
            'day_1': list(range(1, num_flashcards + 1)),
            'day_3': list(range(1, num_flashcards + 1)),
            'day_7': list(range(1, num_flashcards + 1)),
            'day_14': list(range(1, num_flashcards + 1)),
            'day_30': list(range(1, num_flashcards + 1))
        }
        
        return {
            'success': True,
            'schedule': schedule,
            'tips': [
                "Review flashcards daily for best retention",
                "Say answers out loud to reinforce memory",
                "Shuffle flashcards to avoid memorizing order",
                "Focus more on cards you find difficult",
                "Take breaks between study sessions"
            ]
        }