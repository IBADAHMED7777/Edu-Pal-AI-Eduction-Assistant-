# Edu Pal - AI Educational Assistant

Edu Pal is an AI-powered educational application built with Flask and the Gemini API. It transforms uploaded documents (PDF, PPTX, DOCX, TXT, Images) into interactive learning materials such as summaries, stories, audio, visuals, flashcards, and quizzes.

## Features
- **Document Processing**: Extracts text from various formats using OCR and text parsing.
- **Content Generation**: Generates educational summaries and engaging stories.
- **Text-to-Speech**: Converts learning material into audio files.
- **Visuals**: Generates mind maps, flowcharts, and diagrams using Mermaid.js.
- **Assessments**: Generates flashcards, word puzzles, N-Queens educational challenges, and adaptive quizzes (using K-Means clustering to tailor difficulty).

## Setup Instructions

1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd "Edu Pal"
   ```

2. Create a virtual environment and activate it:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. Install the dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: If you plan to extract text from images or PDFs using OCR, ensure Tesseract OCR is installed on your system.*

4. Configure Environment Variables:
   Copy `.env.example` to `.env` and add your Gemini API key:
   ```bash
   cp .env.example .env
   ```

5. Run the application:
   ```bash
   python app.py
   ```
   The application will be available at `http://localhost:5000`.

## License
This project is licensed under the MIT License.
