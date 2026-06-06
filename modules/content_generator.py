

import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

class ContentGenerator:
    def __init__(self):
        # Configure Gemini API
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-3-flash')
    
    def generate_summary_and_story(self, text):
        """Generate both summary and educational story"""
        
        # Generate summary
        summary_prompt = f"""
You are an educational AI assistant.

Task: Write a clear and concise summary of the text below.

Rules:
- Write EXACTLY 1-2 paragraphs only
- Each paragraph must be 3-5 sentences
- Do NOT use bullet points, headings, or lists
- Use simple language suitable for ages 10-30
- Focus only on key ideas, no extra details
- Separate paragraphs with ONE blank line

Text:
{text}

Provide your summary now (just the paragraphs, nothing else):
"""
        
        try:
            summary_response = self.model.generate_content(summary_prompt)
            summary = summary_response.text.strip()
            # Clean up any extra whitespace
            summary = '\n\n'.join([p.strip() for p in summary.split('\n\n') if p.strip()])
        except Exception as e:
            print(f"Error generating summary: {e}")
            summary = "Unable to generate summary at this time."
        
        # Generate story
        story_prompt = f"""
        You are an educational storyteller.

        Task: Write an engaging educational story that explains the concepts in the text below.

        Strict rules:
        - Length: 300-500 words
        - Write EXACTLY 5-7 paragraphs
        - Each paragraph must be 4-6 sentences
        - Separate each paragraph with ONE blank line
        - Do NOT use bullet points, headings, numbered lists, or special formatting
        - Use relatable characters and real-world scenarios
        - Keep the tone engaging and easy to understand for ages 10-30
        - Make it flow like a natural story, not a lesson

Text:
{text}

Write your story now (just the story paragraphs, nothing else):
"""
        
        try:
            story_response = self.model.generate_content(story_prompt)
            story = story_response.text.strip()
            # Clean up formatting - ensure consistent paragraph spacing
            story = '\n\n'.join([p.strip() for p in story.split('\n\n') if p.strip()])
        except Exception as e:
            print(f"Error generating story: {e}")
            story = "Unable to generate story at this time."
        
        return {
            'success': True,
            'summary': summary,
            'story': story
        }
    
    def generate_simple_explanation(self, text):
        """Generate a simple explanation for younger students"""
        prompt = f"""
        Explain the following concept in very simple terms that a 10-year-old can understand.
        Use analogies and examples from everyday life.
        
        Text:
        {text}
        
        Simple explanation:
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error generating explanation: {e}")
            return "Unable to generate explanation at this time."