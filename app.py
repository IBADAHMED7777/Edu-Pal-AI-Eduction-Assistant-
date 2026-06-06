"""
AI Education Pal - Main Application
Entry point for the Flask application with enhanced visual generation
"""

from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
import os
from pathlib import Path
import traceback
import time
from PIL import Image, ImageDraw, ImageFont
import textwrap

# Import custom modules
from modules.file_processor import FileProcessor
from modules.content_generator import ContentGenerator
from modules.tts_handler import TTSHandler
from modules.visual_generator import VisualGenerator
from modules.quiz_generator import QuizGenerator
from modules.flashcard_generator import FlashcardGenerator
from modules.game_generator import GameGenerator
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['GENERATED_FOLDER'] = 'generated'

# Create necessary directories
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)
Path(app.config['GENERATED_FOLDER']).mkdir(exist_ok=True)
Path(os.path.join(app.config['GENERATED_FOLDER'], 'audio')).mkdir(exist_ok=True)
Path(os.path.join(app.config['GENERATED_FOLDER'], 'visuals')).mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf', 'ppt', 'pptx', 'doc', 'docx', 'txt', 'jpg', 'jpeg', 'png'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# Initialize modules
print("Initializing modules...")
visual_generator = None
try:
    file_processor = FileProcessor()
    print("✓ FileProcessor initialized")
    
    content_generator = ContentGenerator()
    print("✓ ContentGenerator initialized")
    
    tts_handler = TTSHandler()
    print("✓ TTSHandler initialized")
    
    try:
        visual_generator = VisualGenerator()
        print("✓ VisualGenerator initialized")
    except Exception as vg_e:
        visual_generator = None
        print(f"WARNING: VisualGenerator failed to initialize: {vg_e}")
    
    quiz_generator = QuizGenerator()
    print("✓ QuizGenerator initialized")
    
    flashcard_generator = FlashcardGenerator()
    print("✓ FlashcardGenerator initialized")

    game_generator = GameGenerator()
    print("✓ GameGenerator initialized")

    print("All modules initialized successfully!")
except Exception as e:
    print(f"ERROR initializing modules: {e}")
    traceback.print_exc()

def create_attractive_illustration(visual_data, filepath):
    """Create eye-catching, professional illustration images"""
    try:
        width, height = 1400, 900
        
        # Modern gradient background
        img = Image.new('RGB', (width, height), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        
        # Create gradient background
        for y in range(height):
            r = int(102 + (118 - 102) * y / height)
            g = int(126 + (75 - 126) * y / height)
            b = int(234 + (162 - 234) * y / height)
            draw.rectangle([(0, y), (width, y+1)], fill=(r, g, b))
        
        # Semi-transparent white overlay for better text readability
        overlay = Image.new('RGBA', (width, height), (255, 255, 255, 200))
        img.paste(overlay, (0, 0), overlay)
        
        draw = ImageDraw.Draw(img)
        
        # Load fonts
        try:
            font_title = ImageFont.truetype("arial.ttf", 56)
            font_badge = ImageFont.truetype("arial.ttf", 28)
            font_heading = ImageFont.truetype("arial.ttf", 32)
            font_body = ImageFont.truetype("arial.ttf", 24)
        except:
            try:
                font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 56)
                font_badge = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
                font_heading = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 32)
                font_body = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
            except:
                font_title = ImageFont.load_default()
                font_badge = ImageFont.load_default()
                font_heading = ImageFont.load_default()
                font_body = ImageFont.load_default()
        
        # Draw type badge
        visual_type = visual_data.get('type', 'VISUAL').upper()
        badge_text = f"  {visual_type}  "
        try:
            bbox = draw.textbbox((0, 0), badge_text, font=font_badge)
            badge_width = bbox[2] - bbox[0]
            badge_height = bbox[3] - bbox[1]
        except:
            badge_width = len(badge_text) * 15
            badge_height = 35
        
        badge_x = 60
        badge_y = 60
        draw.rounded_rectangle(
            [(badge_x, badge_y), (badge_x + badge_width + 40, badge_y + badge_height + 20)],
            radius=20,
            fill=(102, 126, 234)
        )
        draw.text((badge_x + 20, badge_y + 10), badge_text, font=font_badge, fill=(255, 255, 255))
        
        # Draw title
        title = visual_data.get('title', 'Educational Illustration')
        title_y = badge_y + badge_height + 60
        draw.text((60, title_y), title, font=font_title, fill=(45, 45, 45))
        
        # Draw decorative line
        line_y = title_y + 80
        draw.rectangle([(60, line_y), (360, line_y + 5)], fill=(118, 75, 162))
        
        # Draw description
        desc_y = line_y + 40
        description = visual_data.get('description', '')
        if description:
            draw.text((60, desc_y), "Description:", font=font_heading, fill=(102, 126, 234))
            
            wrapped_desc = textwrap.wrap(description, width=70)
            y_offset = desc_y + 50
            for line in wrapped_desc[:3]:
                draw.text((60, y_offset), line, font=font_body, fill=(60, 60, 60))
                y_offset += 35
            
            desc_y = y_offset + 20
        
        # Draw key elements
        key_elements = visual_data.get('key_elements', '')
        if key_elements:
            draw.text((60, desc_y), "Key Elements:", font=font_heading, fill=(102, 126, 234))
            
            elements = [e.strip() for e in key_elements.split(',')][:5]
            y_offset = desc_y + 50
            
            for i, element in enumerate(elements):
                # Draw bullet point with gradient circle
                circle_x = 80
                circle_y = y_offset + 5
                draw.ellipse(
                    [(circle_x, circle_y), (circle_x + 15, circle_y + 15)],
                    fill=(118, 75, 162)
                )
                
                # Draw element text
                draw.text((circle_x + 30, y_offset), element[:60], font=font_body, fill=(60, 60, 60))
                y_offset += 45
            
            desc_y = y_offset + 20
        
        # Draw purpose
        purpose = visual_data.get('purpose', '')
        if purpose and desc_y < height - 150:
            draw.text((60, desc_y), "Learning Purpose:", font=font_heading, fill=(102, 126, 234))
            
            wrapped_purpose = textwrap.wrap(purpose, width=70)
            y_offset = desc_y + 50
            for line in wrapped_purpose[:3]:
                draw.text((60, y_offset), line, font=font_body, fill=(60, 60, 60))
                y_offset += 35
        
        # Draw decorative elements in corners
        # Top right corner
        for i in range(3):
            draw.arc(
                [(width - 200 + i*30, -100 + i*30), (width + 100 - i*30, 200 - i*30)],
                start=180,
                end=270,
                fill=(102, 126, 234, 100),
                width=3
            )
        
        # Bottom left corner  
        for i in range(3):
            draw.arc(
                [(-100 + i*30, height - 200 + i*30), (200 - i*30, height + 100 - i*30)],
                start=0,
                end=90,
                fill=(118, 75, 162, 100),
                width=3
            )
        
        # Add AI Education Pal watermark
        watermark = "AI Education Pal"
        try:
            bbox = draw.textbbox((0, 0), watermark, font=font_body)
            wm_width = bbox[2] - bbox[0]
        except:
            wm_width = len(watermark) * 12
        
        draw.text(
            (width - wm_width - 40, height - 50),
            watermark,
            font=font_body,
            fill=(150, 150, 150)
        )
        
        # Save image
        img.save(filepath, quality=95)
        print(f"✓ Created attractive illustration: {filepath}")
        return True
        
    except Exception as e:
        print(f"Error creating illustration: {e}")
        traceback.print_exc()
        return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and processing"""
    print("\n=== FILE UPLOAD REQUEST ===")
    
    if 'file' not in request.files:
        print("ERROR: No file in request")
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        print("ERROR: Empty filename")
        return jsonify({'error': 'No file selected'}), 400
    
    print(f"File received: {file.filename}")
    
    if file and allowed_file(file.filename):
        try:
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            print(f"Saving to: {filepath}")
            
            file.save(filepath)
            print("File saved successfully")
            
            # Process the file
            print("Starting file processing...")
            extracted_text = file_processor.process_file(filepath)
            
            if extracted_text and len(extracted_text.strip()) > 0:
                print(f"Text extracted successfully: {len(extracted_text)} characters")
                print(f"First 200 chars: {extracted_text[:200]}...")
                
                return jsonify({
                    'success': True,
                    'filename': filename,
                    'text': extracted_text[:500] + '...' if len(extracted_text) > 500 else extracted_text,
                    'full_text': extracted_text,
                    'length': len(extracted_text)
                })
            else:
                print("ERROR: No text extracted from file")
                return jsonify({
                    'error': 'Failed to extract text from file. The file might be empty or corrupted.'
                }), 500
                
        except Exception as e:
            print(f"ERROR in upload: {e}")
            traceback.print_exc()
            return jsonify({'error': f'Error processing file: {str(e)}'}), 500
    
    print("ERROR: Invalid file type")
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/generate-content', methods=['POST'])
def generate_content():
    """Generate summary and story from extracted text"""
    print("\n=== CONTENT GENERATION REQUEST ===")
    
    try:
        data = request.json
        text = data.get('text', '')
        
        print(f"Received text length: {len(text)}")
        
        if not text or len(text.strip()) < 10:
            print("ERROR: Text too short or empty")
            return jsonify({'error': 'No text provided or text too short'}), 400
        
        print(f"First 200 chars: {text[:200]}...")
        print("Calling content_generator...")
        
        result = content_generator.generate_summary_and_story(text)
        
        print("Content generation completed")
        print(f"Summary length: {len(result.get('summary', ''))}")
        print(f"Story length: {len(result.get('story', ''))}")
        
        return jsonify(result)
        
    except Exception as e:
        print(f"ERROR in generate_content: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'summary': 'Error generating summary. Please check your API key and try again.',
            'story': 'Error generating story. Please check your API key and try again.'
        }), 500

@app.route('/generate-audio', methods=['POST'])
def generate_audio():
    """Generate audio from text"""
    print("\n=== AUDIO GENERATION REQUEST ===")
    
    try:
        data = request.json
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        print(f"Generating audio for {len(text)} characters")
        audio_path = tts_handler.generate_audio(text, app.config['GENERATED_FOLDER'])
        
        if audio_path:
            print(f"Audio generated: {audio_path}")
            return jsonify({'success': True, 'audio_url': f'/audio/{os.path.basename(audio_path)}'})
        else:
            print("ERROR: Audio generation failed")
            return jsonify({'error': 'Failed to generate audio'}), 500
            
    except Exception as e:
        print(f"ERROR in generate_audio: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/audio/<filename>')
def serve_audio(filename):
    """Serve generated audio files"""
    return send_file(os.path.join(app.config['GENERATED_FOLDER'], 'audio', filename))

@app.route('/visuals/<filename>')
def serve_visual(filename):
    """Serve generated visual image files"""
    return send_file(os.path.join(app.config['GENERATED_FOLDER'], 'visuals', filename))

@app.route('/generate-visuals', methods=['POST'])
def generate_visuals():
    """Generate educational visuals based on uploaded content"""
    print("\n=== VISUALS GENERATION REQUEST ===")
    
    try:
        data = request.json
        text = data.get('text', '')
        visual_type = data.get('visual_type', 'everything')
        
        print(f"Visual type requested: {visual_type}")
        print(f"Text length: {len(text)} characters")
        
        if not text:
            print("ERROR: No text provided")
            return jsonify({'error': 'No text provided'}), 400
        
        visuals_folder = os.path.join(app.config['GENERATED_FOLDER'], 'visuals')
        
        # Use VisualGenerator if available, otherwise skip (no fallback)
        if visual_generator is None:
            print("ERROR: VisualGenerator not initialized")
            return jsonify({
                'success': False,
                'error': 'Visual generator not available. Please check your GOOGLE_API_KEY.',
                'visuals': []
            }), 500
        
        # Generate visuals using the VisualGenerator
        print("Calling visual_generator.generate_visuals()...")
        result = visual_generator.generate_visuals(text, visuals_folder, visual_type)
        
        if result.get('success'):
            print(f"✓ Visuals generated successfully: {result.get('total_diagrams', 0)} visuals")
            print(f"Validation: {result.get('validation', {})}")
            
            # Process each visual and create attractive images for illustrations
            for idx, visual in enumerate(result.get('visuals', [])):
                visual_type_str = visual.get('type', 'Unknown').upper()
                print(f"  Processing visual {idx + 1}: {visual_type_str} - {visual.get('title', 'No title')}")
                
                # Create attractive illustration images
                if 'ILLUSTRATION' in visual_type_str or 'IMAGE' in visual_type_str:
                    if visual.get('image_prompt') and not visual.get('image_url'):
                        try:
                            # Create filename
                            title = (visual.get('title') or f'visual_{idx}').strip()
                            safe_title = ''.join(c if c.isalnum() or c in ' -_' else '' for c in title).replace(' ', '_')[:50]
                            filename = f"{safe_title}_{int(time.time())}.png"
                            filepath = os.path.join(visuals_folder, filename)
                            
                            # Create the attractive illustration
                            if create_attractive_illustration(visual, filepath):
                                visual['image_url'] = f'/visuals/{filename}'
                                visual['saved_image'] = filepath
                                print(f"  ✓ Created illustration: {filename}")
                            else:
                                print(f"  ✗ Failed to create illustration for {title}")
                                
                        except Exception as e:
                            print(f"  ✗ Error creating illustration: {e}")
                            traceback.print_exc()
            
            print(f"\n✓ Visual generation complete: {len(result.get('visuals', []))} total visuals")
            return jsonify(result)
            
        else:
            error_msg = result.get('error', 'Unknown error')
            print(f"✗ Visual generation failed: {error_msg}")
            return jsonify(result), 500
        
    except Exception as e:
        print(f"ERROR in generate_visuals: {e}")
        traceback.print_exc()
        return jsonify({
            'success': False,
            'error': str(e),
            'visuals': []
        }), 500

@app.route('/generate-quiz', methods=['POST'])
def generate_quiz():
    """Generate quiz questions"""
    print("\n=== QUIZ GENERATION REQUEST ===")
    
    try:
        data = request.json
        text = data.get('text', '')
        num_questions = data.get('num_questions', 15)
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        print(f"Generating {num_questions} quiz questions")
        quiz = quiz_generator.generate_quiz(text, num_questions)
        
        return jsonify(quiz)
        
    except Exception as e:
        print(f"ERROR in generate_quiz: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/evaluate-quiz', methods=['POST'])
def evaluate_quiz():
    """Evaluate quiz answers and provide feedback"""
    print("\n=== QUIZ EVALUATION REQUEST ===")
    
    try:
        data = request.json
        questions = data.get('questions', [])
        user_answers = data.get('answers', [])
        
        print(f"Evaluating {len(questions)} questions")
        result = quiz_generator.evaluate_quiz(questions, user_answers)
        
        return jsonify(result)
        
    except Exception as e:
        print(f"ERROR in evaluate_quiz: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/generate-flashcards', methods=['POST'])
def generate_flashcards():
    """Generate flashcards"""
    print("\n=== FLASHCARDS GENERATION REQUEST ===")
    
    try:
        data = request.json
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        print(f"Generating flashcards for {len(text)} characters")
        flashcards = flashcard_generator.generate_flashcards(text)
        
        return jsonify(flashcards)
        
    except Exception as e:
        print(f"ERROR in generate_flashcards: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/test-api', methods=['GET'])
def test_api():
    """Test endpoint to verify API is working"""
    try:
        # Test Gemini API
        test_response = content_generator.model.generate_content("Say 'API is working!'")
        return jsonify({
            'status': 'success',
            'message': 'API is working correctly',
            'test_response': test_response.text
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@app.route('/generate-word-puzzle', methods=['POST'])
def generate_word_puzzle():
    """Generate word search puzzle"""
    print("\n=== WORD PUZZLE GENERATION REQUEST ===")
    
    try:
        data = request.json
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        print(f"Generating word puzzle for {len(text)} characters")
        puzzle = game_generator.generate_word_puzzle(text)
        
        return jsonify(puzzle)
        
    except Exception as e:
        print(f"ERROR in generate_word_puzzle: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/generate-nqueens', methods=['POST'])
def generate_nqueens():
    """Generate N-Queens learning challenge"""
    print("\n=== N-QUEENS CHALLENGE GENERATION REQUEST ===")
    
    try:
        data = request.json
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        print(f"Generating N-Queens challenge for {len(text)} characters")
        challenge = game_generator.generate_nqueens_challenge(text)
        
        return jsonify(challenge)
        
    except Exception as e:
        print(f"ERROR in generate_nqueens: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/verify-nqueens', methods=['POST'])
def verify_nqueens():
    """Verify N-Queens solution"""
    print("\n=== N-QUEENS VERIFICATION REQUEST ===")
    
    try:
        data = request.json
        board = data.get('board', [])
        
        if not board:
            return jsonify({'error': 'No board provided'}), 400
        
        is_valid = game_generator.verify_nqueens_solution(board)
        
        return jsonify({
            'success': True,
            'valid': is_valid,
            'message': 'Perfect! All concepts placed correctly!' if is_valid else 'Not quite right. Keep trying!'
        })
        
    except Exception as e:
        print(f"ERROR in verify_nqueens: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/generate-matching', methods=['POST'])
def generate_matching():
    """Generate concept matching game"""
    print("\n=== MATCHING GAME GENERATION REQUEST ===")
    
    try:
        data = request.json
        text = data.get('text', '')
        
        if not text:
            return jsonify({'error': 'No text provided'}), 400
        
        print(f"Generating matching game for {len(text)} characters")
        game = game_generator.generate_concept_matching(text)
        
        return jsonify(game)
        
    except Exception as e:
        print(f"ERROR in generate_matching: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🎓 AI EDUCATION PAL")
    print("="*50)
    print("Starting Flask application...")
    print("Server will be available at: http://localhost:5000")
    print("="*50 + "\n")
    
    app.run(debug=True, port=5000)