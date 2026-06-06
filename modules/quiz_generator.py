"""
Quiz Generator Module
Generates quiz questions and evaluates answers with K-Means student clustering
"""

import google.generativeai as genai
import os
import json
import re
import numpy as np
from datetime import datetime
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from dotenv import load_dotenv

load_dotenv()

class QuizGenerator:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-3-flash')
        
        # For K-Means clustering
        self.scaler = StandardScaler()
        self.student_performance_data = []
        self.kmeans_model = None
        
        # Difficulty levels mapped to clusters
        self.difficulty_mapping = {
            0: 'easy',      # Weak students
            1: 'medium',    # Average students
            2: 'hard'       # Above average students
        }
    
    def generate_quiz(self, text, num_questions=15, difficulty='medium', student_id=None):
        """
        Generate quiz questions from text with specified difficulty
        
        Args:
            text: Educational content to generate quiz from
            num_questions: Number of questions (10-20)
            difficulty: 'easy', 'medium', or 'hard'
            student_id: Optional student identifier for personalization
        """
        
        num_questions = max(10, min(20, num_questions))
        
        # Difficulty-specific instructions
        difficulty_instructions = {
            'easy': """
            - Focus on basic recall and understanding
            - Use straightforward language
            - Test fundamental concepts and definitions
            - Options should be clearly distinct
            - Questions should be direct and unambiguous
            """,
            'medium': """
            - Mix of recall and application questions
            - Test understanding and ability to apply concepts
            - Include some analysis questions
            - Options may require careful consideration
            - Balance between straightforward and challenging
            """,
            'hard': """
            - Focus on application, analysis, and synthesis
            - Test deep understanding and critical thinking
            - Include scenario-based questions
            - Options should be subtle and require careful analysis
            - Challenge students to connect multiple concepts
            """
        }
        
        prompt = f"""
        Create exactly {num_questions} multiple-choice quiz questions based on the following educational content.
        
        DIFFICULTY LEVEL: {difficulty.upper()}
        
        Requirements for {difficulty} difficulty:
        {difficulty_instructions.get(difficulty, difficulty_instructions['medium'])}
        
        General Requirements:
        - 4 options per question (A, B, C, D)
        - Only one correct answer per question
        - All questions should be from the provided content
        - Include variety in question types
        
        Content:
        {text[:4000]}
        
        Format each question EXACTLY like this:
        
        Question 1: [Question text]
        A) [Option A]
        B) [Option B]
        C) [Option C]
        D) [Option D]
        Correct Answer: [A/B/C/D]
        Explanation: [Brief explanation]
        Difficulty: [{difficulty}]
        
        Generate {num_questions} questions:
        """
        
        try:
            response = self.model.generate_content(prompt)
            questions = self._parse_quiz_response(response.text)
            
            # Add metadata
            quiz_metadata = {
                'generated_at': datetime.now().isoformat(),
                'difficulty': difficulty,
                'student_id': student_id,
                'content_preview': text[:200] + '...' if len(text) > 200 else text
            }
            
            return {
                'success': True,
                'questions': questions,
                'total': len(questions),
                'difficulty': difficulty,
                'metadata': quiz_metadata
            }
        
        except Exception as e:
            print(f"Error generating quiz: {e}")
            return {
                'success': False,
                'error': str(e),
                'questions': []
            }
    
    def _parse_quiz_response(self, response_text):
        """Parse quiz response into structured format"""
        questions = []
        current_question = {}
        lines = response_text.split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Match question number
            if re.match(r'Question \d+:', line):
                if current_question and current_question.get('question'):
                    questions.append(current_question)
                current_question = {
                    'question': line.split(':', 1)[1].strip() if ':' in line else '',
                    'options': {},
                    'correct_answer': '',
                    'explanation': '',
                    'difficulty': 'medium'
                }
            
            # Match options
            elif re.match(r'^[A-D]\)', line):
                option_letter = line[0]
                option_text = line[2:].strip()
                if current_question:
                    current_question['options'][option_letter] = option_text
            
            # Match correct answer
            elif line.startswith('Correct Answer:'):
                answer = line.replace('Correct Answer:', '').strip()
                match = re.search(r'[A-D]', answer)
                if match and current_question:
                    current_question['correct_answer'] = match.group()
            
            # Match explanation
            elif line.startswith('Explanation:'):
                if current_question:
                    current_question['explanation'] = line.replace('Explanation:', '').strip()
            
            # Match difficulty
            elif line.startswith('Difficulty:'):
                if current_question:
                    diff = line.replace('Difficulty:', '').strip().lower()
                    current_question['difficulty'] = diff.replace('[', '').replace(']', '')
        
        # Add last question
        if current_question and current_question.get('question'):
            questions.append(current_question)
        
        return questions
    
    def evaluate_quiz(self, questions, user_answers, student_id=None, time_taken=None):
        """
        Evaluate quiz and provide feedback
        
        Args:
            questions: List of question objects
            user_answers: List of user's answers
            student_id: Student identifier
            time_taken: Time taken to complete quiz (in seconds)
        """
        
        if len(questions) != len(user_answers):
            return {
                'success': False,
                'error': 'Mismatch between questions and answers'
            }
        
        correct_count = 0
        results = []
        weak_areas = []
        
        for i, (question, user_answer) in enumerate(zip(questions, user_answers)):
            correct_answer = question.get('correct_answer', '')
            is_correct = user_answer.upper() == correct_answer.upper()
            
            if is_correct:
                correct_count += 1
            else:
                weak_areas.append(question.get('question', ''))
            
            results.append({
                'question_number': i + 1,
                'question': question.get('question', ''),
                'user_answer': user_answer,
                'correct_answer': correct_answer,
                'is_correct': is_correct,
                'explanation': question.get('explanation', ''),
                'difficulty': question.get('difficulty', 'medium')
            })
        
        score = (correct_count / len(questions)) * 100
        
        # Store performance data for clustering
        performance_data = {
            'student_id': student_id,
            'score': score,
            'time_taken': time_taken or 0,
            'num_attempts': 1,  # This should be tracked externally
            'timestamp': datetime.now().isoformat()
        }
        
        # Generate improvement suggestions
        improvement_prompt = f"""
        A student scored {score:.1f}% ({correct_count}/{len(questions)} correct).

        Struggled with:
        {chr(10).join(weak_areas[:5])}

        Provide 4-5 specific study tips as SHORT sentences (one brief sentence each).
        Be encouraging and actionable. Focus only on what matters most.
        """

        try:
            improvement_response = self.model.generate_content(improvement_prompt)
            suggestions = improvement_response.text
        except:
            suggestions = """• Review the incorrect answers and focus on understanding why each answer was wrong
• Revisit the key concepts from the missed questions
• Practice similar problems to reinforce weak areas
• Don't just memorize—understand the underlying principles"""

        return {
            'success': True,
            'score': score,
            'correct': correct_count,
            'total': len(questions),
            'results': results,
            'suggestions': suggestions,
            'performance': self._get_performance_level(score),
            'performance_data': performance_data
        }
    
    def add_student_performance(self, student_id, score, time_taken, num_attempts=1):
        """
        Add student performance data for clustering
        
        Args:
            student_id: Student identifier
            score: Quiz score (0-100)
            time_taken: Time in seconds
            num_attempts: Number of attempts on similar content
        """
        
        self.student_performance_data.append({
            'student_id': student_id,
            'score': score,
            'time_taken': time_taken,
            'num_attempts': num_attempts,
            'timestamp': datetime.now().isoformat()
        })
        
        print(f"Added performance data for student {student_id}: Score={score}, Time={time_taken}s")
    
    def cluster_students(self, n_clusters=3):
        """
        Apply K-Means clustering to categorize students into performance groups
        
        Returns:
            Dictionary with clustering results
        """
        
        if len(self.student_performance_data) < n_clusters:
            return {
                'success': False,
                'error': f'Need at least {n_clusters} student records for clustering. Currently have {len(self.student_performance_data)}.'
            }
        
        print(f"\n=== Clustering {len(self.student_performance_data)} students into {n_clusters} groups ===")
        
        try:
            # Prepare feature matrix
            features = []
            student_ids = []
            
            for data in self.student_performance_data:
                # Features: [score, normalized_time, num_attempts]
                # Normalize time (assuming max reasonable time is 3600 seconds = 1 hour)
                normalized_time = min(data['time_taken'] / 3600.0, 1.0)
                
                features.append([
                    data['score'],
                    normalized_time,
                    data['num_attempts']
                ])
                student_ids.append(data['student_id'])
            
            features = np.array(features)
            
            # Standardize features
            features_scaled = self.scaler.fit_transform(features)
            
            # Apply K-Means
            self.kmeans_model = KMeans(
                n_clusters=n_clusters,
                init='k-means++',
                max_iter=300,
                n_init=10,
                random_state=42
            )
            
            cluster_labels = self.kmeans_model.fit_predict(features_scaled)
            
            # Analyze clusters to determine difficulty mapping
            cluster_stats = {}
            for i in range(n_clusters):
                cluster_mask = cluster_labels == i
                cluster_scores = features[cluster_mask][:, 0]  # Extract scores
                
                cluster_stats[i] = {
                    'mean_score': np.mean(cluster_scores),
                    'count': np.sum(cluster_mask),
                    'students': [student_ids[j] for j, label in enumerate(cluster_labels) if label == i]
                }
            
            # Sort clusters by mean score and assign difficulty
            sorted_clusters = sorted(cluster_stats.items(), key=lambda x: x[1]['mean_score'])
            
            difficulty_assignment = {}
            difficulty_levels = ['easy', 'medium', 'hard']
            
            for idx, (cluster_id, stats) in enumerate(sorted_clusters):
                difficulty = difficulty_levels[min(idx, len(difficulty_levels) - 1)]
                difficulty_assignment[cluster_id] = difficulty
                stats['assigned_difficulty'] = difficulty
            
            # Create student-to-cluster mapping
            student_clusters = {}
            for student_id, cluster_label in zip(student_ids, cluster_labels):
                student_clusters[student_id] = {
                    'cluster': int(cluster_label),
                    'difficulty': difficulty_assignment[cluster_label]
                }
            
            print("\n=== Clustering Results ===")
            for cluster_id, stats in cluster_stats.items():
                print(f"Cluster {cluster_id} ({stats['assigned_difficulty']}):")
                print(f"  Mean Score: {stats['mean_score']:.2f}")
                print(f"  Students: {stats['count']}")
            
            return {
                'success': True,
                'n_clusters': n_clusters,
                'cluster_stats': cluster_stats,
                'student_clusters': student_clusters,
                'difficulty_assignment': difficulty_assignment
            }
        
        except Exception as e:
            print(f"Error in clustering: {e}")
            import traceback
            traceback.print_exc()
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_recommended_difficulty(self, student_id):
        """
        Get recommended quiz difficulty for a student based on their cluster
        
        Args:
            student_id: Student identifier
            
        Returns:
            Recommended difficulty level ('easy', 'medium', or 'hard')
        """
        
        # If no clustering has been done, return medium
        if not self.kmeans_model:
            print("No clustering model available. Returning default difficulty.")
            return 'medium'
        
        # Find student's most recent performance data
        student_data = None
        for data in reversed(self.student_performance_data):
            if data['student_id'] == student_id:
                student_data = data
                break
        
        if not student_data:
            print(f"No performance data found for student {student_id}. Returning default difficulty.")
            return 'medium'
        
        # Prepare features for prediction
        normalized_time = min(student_data['time_taken'] / 3600.0, 1.0)
        features = np.array([[
            student_data['score'],
            normalized_time,
            student_data['num_attempts']
        ]])
        
        # Scale features
        features_scaled = self.scaler.transform(features)
        
        # Predict cluster
        cluster = self.kmeans_model.predict(features_scaled)[0]
        
        # Map cluster to difficulty
        difficulty = self.difficulty_mapping.get(cluster, 'medium')
        
        print(f"Student {student_id} assigned to cluster {cluster} -> difficulty: {difficulty}")
        
        return difficulty
    
    def generate_adaptive_quiz(self, text, student_id, num_questions=15):
        """
        Generate a quiz with adaptive difficulty based on student's cluster
        
        Args:
            text: Educational content
            student_id: Student identifier
            num_questions: Number of questions
            
        Returns:
            Quiz with appropriate difficulty level
        """
        
        # Get recommended difficulty
        difficulty = self.get_recommended_difficulty(student_id)
        
        print(f"\nGenerating {difficulty} difficulty quiz for student {student_id}")
        
        # Generate quiz with recommended difficulty
        return self.generate_quiz(
            text=text,
            num_questions=num_questions,
            difficulty=difficulty,
            student_id=student_id
        )
    
    def _get_performance_level(self, score):
        """Determine performance level"""
        if score >= 90:
            return "Excellent! Outstanding performance!"
        elif score >= 75:
            return "Great job! You have a good understanding!"
        elif score >= 60:
            return "Good effort! Keep practicing!"
        elif score >= 50:
            return "Fair! You need more practice."
        else:
            return "Keep studying! You'll get better with practice!"
    
    def get_student_analytics(self, student_id):
        """
        Get comprehensive analytics for a student
        
        Args:
            student_id: Student identifier
            
        Returns:
            Dictionary with student analytics
        """
        
        student_records = [
            data for data in self.student_performance_data 
            if data['student_id'] == student_id
        ]
        
        if not student_records:
            return {
                'success': False,
                'error': 'No records found for this student'
            }
        
        scores = [r['score'] for r in student_records]
        times = [r['time_taken'] for r in student_records]
        
        return {
            'success': True,
            'student_id': student_id,
            'total_attempts': len(student_records),
            'average_score': np.mean(scores),
            'best_score': np.max(scores),
            'worst_score': np.min(scores),
            'average_time': np.mean(times),
            'improvement': scores[-1] - scores[0] if len(scores) > 1 else 0,
            'recent_performance': student_records[-5:],  # Last 5 attempts
            'current_difficulty': self.get_recommended_difficulty(student_id)
        }