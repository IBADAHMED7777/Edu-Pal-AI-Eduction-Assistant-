"""
Game Generator Module
Generates educational puzzle games and N-Queens challenges based on content
"""

import google.generativeai as genai
import os
import json
import random
from dotenv import load_dotenv

load_dotenv()

class GameGenerator:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-3-flash')
    
    def generate_word_puzzle(self, text):
        """Generate a word search puzzle based on key terms from content"""
        
        # Validate input
        if not text or len(text.strip()) < 50:
            return {
                'success': False,
                'error': 'Content too short to generate meaningful puzzle. Please provide more educational content.'
            }
        
        prompt = f"""
        Based on the following educational content, create a word search puzzle.
        
        Extract 12-15 key terms or concepts that are important for learning this material.
        These should be the most important concepts, theories, names, or terminology.
        
        Content:
        {text[:3000]}
        
        Return ONLY a valid JSON object in this exact format (no additional text):
        {{
            "words": ["term1", "term2", "term3"],
            "hints": {{
                "term1": "brief definition or hint",
                "term2": "brief definition or hint"
            }},
            "title": "Puzzle title related to topic"
        }}
        
        Rules:
        - Words should be 4-12 letters long
        - All lowercase, single words only
        - No spaces, hyphens, or special characters
        - Include the most important concepts from the content
        - Must provide at least 10 words
        """
        
        try:
            response = self.model.generate_content(prompt)
            text_response = response.text.strip()
            
            # Clean up response
            text_response = self._extract_json(text_response)
            data = json.loads(text_response)
            
            # Validate data
            if 'words' not in data or len(data['words']) < 8:
                raise ValueError("Insufficient words generated from content")
            
            # Clean and validate words
            clean_words = []
            for word in data['words'][:15]:
                word = word.lower().strip()
                # Remove any non-alphabetic characters
                word = ''.join(c for c in word if c.isalpha())
                if 4 <= len(word) <= 12:
                    clean_words.append(word)
            
            if len(clean_words) < 8:
                raise ValueError("Not enough valid words after filtering")
            
            # Generate the grid
            grid_size = 15
            grid, placed_words = self._create_word_search_grid(clean_words, grid_size)
            
            return {
                'success': True,
                'game_type': 'word_puzzle',
                'title': data.get('title', 'Word Search Puzzle'),
                'words': placed_words,
                'hints': data.get('hints', {}),
                'grid': grid,
                'grid_size': grid_size
            }
        
        except Exception as e:
            print(f"Error generating word puzzle: {e}")
            return {
                'success': False,
                'error': f'Failed to generate puzzle: {str(e)}'
            }
    
    def _extract_json(self, text):
        """Extract JSON from markdown code blocks or plain text"""
        if '```json' in text:
            text = text.split('```json')[1].split('```')[0].strip()
        elif '```' in text:
            text = text.split('```')[1].split('```')[0].strip()
        
        # Find JSON object boundaries
        start = text.find('{')
        end = text.rfind('}')
        if start != -1 and end != -1:
            text = text[start:end+1]
        
        return text
    
    def _create_word_search_grid(self, words, size):
        """Create a word search grid with words placed randomly"""
        grid = [['' for _ in range(size)] for _ in range(size)]
        placed_words = []
        
        # Sort words by length (longest first) for better placement
        words_sorted = sorted(words, key=len, reverse=True)
        
        # Try to place each word
        for word in words_sorted[:12]:
            word = word.upper()
            placed = False
            attempts = 0
            
            while not placed and attempts < 100:
                # Random direction: horizontal, vertical, or diagonal
                direction = random.choice(['H', 'V', 'D', 'DR'])  # Added reverse diagonal
                
                try:
                    if direction == 'H':  # Horizontal
                        if len(word) > size:
                            attempts += 1
                            continue
                        row = random.randint(0, size - 1)
                        col = random.randint(0, size - len(word))
                        if self._can_place_word(grid, word, row, col, 0, 1):
                            self._place_word(grid, word, row, col, 0, 1)
                            placed_words.append(word)
                            placed = True
                    
                    elif direction == 'V':  # Vertical
                        if len(word) > size:
                            attempts += 1
                            continue
                        row = random.randint(0, size - len(word))
                        col = random.randint(0, size - 1)
                        if self._can_place_word(grid, word, row, col, 1, 0):
                            self._place_word(grid, word, row, col, 1, 0)
                            placed_words.append(word)
                            placed = True
                    
                    elif direction == 'D':  # Diagonal down-right
                        if len(word) > size:
                            attempts += 1
                            continue
                        row = random.randint(0, size - len(word))
                        col = random.randint(0, size - len(word))
                        if self._can_place_word(grid, word, row, col, 1, 1):
                            self._place_word(grid, word, row, col, 1, 1)
                            placed_words.append(word)
                            placed = True
                    
                    else:  # Diagonal down-left
                        if len(word) > size:
                            attempts += 1
                            continue
                        row = random.randint(0, size - len(word))
                        col = random.randint(len(word) - 1, size - 1)
                        if self._can_place_word(grid, word, row, col, 1, -1):
                            self._place_word(grid, word, row, col, 1, -1)
                            placed_words.append(word)
                            placed = True
                
                except Exception:
                    pass
                
                attempts += 1
        
        # Fill empty spaces with random letters
        letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        for i in range(size):
            for j in range(size):
                if grid[i][j] == '':
                    grid[i][j] = random.choice(letters)
        
        return grid, placed_words
    
    def _can_place_word(self, grid, word, row, col, row_dir, col_dir):
        """Check if a word can be placed at the given position"""
        size = len(grid)
        for i, letter in enumerate(word):
            r = row + i * row_dir
            c = col + i * col_dir
            # Check bounds
            if r < 0 or r >= size or c < 0 or c >= size:
                return False
            # Check conflicts
            if grid[r][c] != '' and grid[r][c] != letter:
                return False
        return True
    
    def _place_word(self, grid, word, row, col, row_dir, col_dir):
        """Place a word in the grid"""
        for i, letter in enumerate(word):
            r = row + i * row_dir
            c = col + i * col_dir
            grid[r][c] = letter
    
    def generate_nqueens_challenge(self, text):
        """Generate an N-Queens educational challenge based on content"""
        
        # Validate input
        if not text or len(text.strip()) < 50:
            return {
                'success': False,
                'error': 'Content too short to generate meaningful challenge. Please provide more educational content.'
            }
        
        prompt = f"""
        Based on the following educational content, create an N-Queens learning challenge.
        
        Extract 8 key concepts, terms, or facts that students should learn from this content.
        Each concept will be represented as a "queen" in the 8-Queens puzzle.
        
        Content:
        {text[:3000]}
        
        Return ONLY a valid JSON object in this exact format (no additional text):
        {{
            "concepts": [
                {{"id": 1, "term": "concept name", "description": "brief explanation"}},
                {{"id": 2, "term": "concept name", "description": "brief explanation"}},
                {{"id": 3, "term": "concept name", "description": "brief explanation"}},
                {{"id": 4, "term": "concept name", "description": "brief explanation"}},
                {{"id": 5, "term": "concept name", "description": "brief explanation"}},
                {{"id": 6, "term": "concept name", "description": "brief explanation"}},
                {{"id": 7, "term": "concept name", "description": "brief explanation"}},
                {{"id": 8, "term": "concept name", "description": "brief explanation"}}
            ],
            "title": "Challenge title related to the content topic",
            "learning_goal": "What students will learn by completing this challenge"
        }}
        
        Requirements:
        - Must include exactly 8 concepts
        - Keep descriptions under 20 words each
        - Focus on the most important learning points
        """
        
        try:
            response = self.model.generate_content(prompt)
            text_response = response.text.strip()
            
            # Clean up response
            text_response = self._extract_json(text_response)
            data = json.loads(text_response)
            
            # Validate concepts
            if 'concepts' not in data or len(data['concepts']) < 8:
                raise ValueError("Need exactly 8 concepts for 8-Queens puzzle")
            
            # Ensure we have exactly 8 concepts
            concepts = data['concepts'][:8]
            
            # Pad with generic concepts if needed
            while len(concepts) < 8:
                concepts.append({
                    'id': len(concepts) + 1,
                    'term': f'Concept {len(concepts) + 1}',
                    'description': 'Additional learning point'
                })
            
            # Generate a valid solution using backtracking
            solution = self._solve_nqueens(8)
            
            if not solution:
                # Fallback to known solution
                solution = [0, 4, 7, 5, 2, 6, 1, 3]
            
            return {
                'success': True,
                'game_type': 'nqueens',
                'title': data.get('title', '8 Concepts Challenge'),
                'learning_goal': data.get('learning_goal', 'Master key concepts through strategic placement'),
                'concepts': concepts,
                'board_size': 8,
                'solution': solution,
                'hint_sequence': self._generate_hint_sequence(solution, concepts)
            }
        
        except Exception as e:
            print(f"Error generating N-Queens challenge: {e}")
            return {
                'success': False,
                'error': f'Failed to generate challenge: {str(e)}'
            }
    
    def _solve_nqueens(self, n):
        """
        Solve N-Queens puzzle using backtracking algorithm
        Returns a list where index is row and value is column position
        """
        def is_safe(board, row, col):
            """Check if queen can be placed at board[row][col]"""
            # Check column
            for i in range(row):
                if board[i] == col:
                    return False
            
            # Check diagonal (upper-left)
            for i in range(row):
                if abs(board[i] - col) == abs(i - row):
                    return False
            
            return True
        
        def backtrack(board, row):
            """Recursively place queens using backtracking"""
            if row == n:
                return True
            
            for col in range(n):
                if is_safe(board, row, col):
                    board[row] = col
                    if backtrack(board, row + 1):
                        return True
                    board[row] = -1  # Backtrack
            
            return False
        
        board = [-1] * n
        if backtrack(board, 0):
            return board
        return None
    
    def _generate_hint_sequence(self, solution, concepts):
        """Generate hints for solving the puzzle step by step"""
        hints = []
        for row, col in enumerate(solution):
            concept = concepts[row] if row < len(concepts) else {'term': f'Concept {row+1}'}
            hints.append({
                'row': row,
                'col': col,
                'concept': concept.get('term', f'Concept {row+1}'),
                'hint': f"Place '{concept.get('term', f'Concept {row+1}')}' in column {col + 1}"
            })
        return hints
    
    def generate_concept_matching(self, text):
        """Generate a matching game connecting related concepts"""
        
        # Validate input
        if not text or len(text.strip()) < 50:
            return {
                'success': False,
                'error': 'Content too short to generate meaningful game. Please provide more educational content.'
            }
        
        prompt = f"""
        Based on the following educational content, create a concept matching game.
        
        Create 8-10 pairs of related items from the content. These could be:
        - Terms and their definitions
        - Causes and their effects
        - Problems and their solutions
        - Concepts and their applications
        - People and their contributions
        
        Content:
        {text[:3000]}
        
        Return ONLY a valid JSON object (no additional text):
        {{
            "pairs": [
                {{"left": "Term/Concept", "right": "Definition/Related item", "id": 1}},
                {{"left": "Term/Concept", "right": "Definition/Related item", "id": 2}}
            ],
            "title": "Matching game title related to content",
            "instructions": "Brief instructions for the game"
        }}
        
        Requirements:
        - Must include at least 8 pairs
        - Keep items concise (under 15 words)
        - Make connections clear and educational
        """
        
        try:
            response = self.model.generate_content(prompt)
            text_response = response.text.strip()
            
            # Clean up response
            text_response = self._extract_json(text_response)
            data = json.loads(text_response)
            
            # Validate pairs
            if 'pairs' not in data or len(data['pairs']) < 6:
                raise ValueError("Need at least 6 pairs for matching game")
            
            pairs = data['pairs'][:10]  # Limit to 10 pairs
            
            # Shuffle the right side for the game
            right_items = [p['right'] for p in pairs]
            random.shuffle(right_items)
            
            return {
                'success': True,
                'game_type': 'matching',
                'title': data.get('title', 'Concept Matching Game'),
                'instructions': data.get('instructions', 'Match each item on the left with its corresponding match on the right'),
                'pairs': pairs,
                'shuffled_right': right_items
            }
        
        except Exception as e:
            print(f"Error generating matching game: {e}")
            return {
                'success': False,
                'error': f'Failed to generate matching game: {str(e)}'
            }
    
    def verify_nqueens_solution(self, board):
        """
        Verify if the N-Queens solution is valid
        Board can be either a 2D array or a 1D array (column positions)
        """
        n = len(board)
        
        # Convert 2D board to 1D if necessary
        if isinstance(board[0], list):
            solution = []
            for row in board:
                col_pos = row.index(1) if 1 in row else -1
                if col_pos == -1:
                    return False
                solution.append(col_pos)
        else:
            solution = board
        
        # Check if we have exactly n queens
        if len(solution) != n:
            return False
        
        # Check for valid column positions
        if any(col < 0 or col >= n for col in solution):
            return False
        
        # Check if all columns are unique
        if len(set(solution)) != n:
            return False
        
        # Check diagonal conflicts
        for i in range(n):
            for j in range(i + 1, n):
                # Check if queens at positions i and j conflict
                if abs(solution[i] - solution[j]) == abs(i - j):
                    return False
        
        return True
    
    def get_nqueens_hint(self, current_board, solution):
        """Get a hint for the next move in N-Queens puzzle"""
        n = len(current_board)
        
        # Find first empty row
        for row in range(n):
            if current_board[row] == -1:
                return {
                    'row': row,
                    'col': solution[row],
                    'hint': f'Try placing a queen in row {row + 1}, column {solution[row] + 1}'
                }
        
        return {'hint': 'Puzzle complete or no hint available'}