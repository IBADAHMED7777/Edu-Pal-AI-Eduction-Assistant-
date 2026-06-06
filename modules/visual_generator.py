# """
# Visual Generator Module
# Generates educational visuals: flowcharts, mindmaps, and timelines using Mermaid.js
# """
# import google.generativeai as genai
# import os
# import re
# from dotenv import load_dotenv

# load_dotenv()

# class VisualGenerator:
#     def __init__(self):
#         api_key = 'AIzaSyAlJBXeJLOa7YpPKisoisnfluWBNZBAJNM'
#         if not api_key:
#             raise ValueError("GOOGLE_API_KEY not found in environment variables")
#         genai.configure(api_key=api_key)
#         self.model = genai.GenerativeModel('gemini-2.5-flash')
    
#     def generate_visuals(self, text, output_folder=None, visual_type='everything'):
#         """Generate visual concepts and Mermaid diagrams based on type"""
        
#         # Determine what to generate based on visual_type
#         if visual_type == 'flowchart':
#             types_instruction = "Generate 3-5 FLOWCHARTS showing processes, decision trees, and workflows"
#             expected_count = 3
#         elif visual_type == 'mindmap':
#             types_instruction = "Generate 3-5 MINDMAPS showing concept relationships and hierarchies"
#             expected_count = 3
#         elif visual_type == 'timeline':
#             types_instruction = "Generate 2-3 TIMELINES showing chronological progression and historical development"
#             expected_count = 2
#         elif visual_type == 'illustrations':
#             types_instruction = "Generate 3-5 IMAGE DESCRIPTIONS for educational illustrations"
#             expected_count = 3
#         else:  # everything
#             types_instruction = """Generate 8 visual concepts with variety:
# - 3 FLOWCHARTS (processes, decision trees)
# - 2 MINDMAPS (concept relationships)
# - 2 TIMELINES (chronological events)
# - 1 ILLUSTRATION (image description)"""
#             expected_count = 8
        
#         prompt = f"""
# Based on the following educational content, create visual concepts.

# {types_instruction}

# For each visual, provide EXACTLY in this format (including the separators):

# ===VISUAL START===
# Type: [FLOWCHART/MINDMAP/TIMELINE/ILLUSTRATION]
# Title: [clear, concise title - MAX 5 WORDS]
# Description: [what it shows - 1 sentence ONLY]
# Key Elements: [element1, element2, element3, element4]
# Purpose: [learning objective - 1 sentence ONLY]
# ===VISUAL END===

# CRITICAL RULES:
# - Use EXACTLY the format above with ===VISUAL START=== and ===VISUAL END===
# - Keep titles SHORT (max 5 words)
# - Keep descriptions BRIEF (1 sentence, max 15 words)
# - List 3-5 key elements as simple comma-separated items
# - Use clear, educational language
# - Generate EXACTLY the number requested

# Content to visualize:
# {text[:3000]}

# Generate the visuals now:
# """
        
#         try:
#             response = self.model.generate_content(prompt)
#             print("VisualGenerator raw response received")
            
#             visual_concepts = self._parse_visual_response(response.text)
#             print(f"Parsed {len(visual_concepts)} visual concepts")
            
#             if len(visual_concepts) == 0:
#                 print("No visuals parsed, using fallback generation")
#                 visual_concepts = self._generate_fallback_visuals(text, visual_type)
            
#             # Generate appropriate content for each visual
#             for i, concept in enumerate(visual_concepts):
#                 print(f"Processing visual {i+1}: {concept.get('type')} - {concept.get('title')}")
#                 visual_type_val = concept.get('type', '').upper()
                
#                 if 'ILLUSTRATION' in visual_type_val or 'IMAGE' in visual_type_val:
#                     concept['image_prompt'] = self._generate_image_prompt(concept)
#                 else:
#                     mermaid_code = self.generate_mermaid_diagram(concept, text)
#                     if mermaid_code:
#                         # Validate Mermaid code
#                         if self._validate_mermaid_code(mermaid_code, concept.get('type', '')):
#                             concept['mermaid_code'] = mermaid_code
                            
#                             # Save to file if output folder provided
#                             if output_folder:
#                                 self._save_mermaid_file(concept, output_folder)
#                         else:
#                             print(f"Invalid Mermaid code for {concept.get('title')}, using fallback")
#                             concept['mermaid_code'] = self._get_fallback_diagram(concept.get('type', 'FLOWCHART'))
            
#             # Validate required types
#             types_present = [v.get('type', '').upper() for v in visual_concepts]
            
#             return {
#                 'success': True,
#                 'visuals': visual_concepts,
#                 'validation': {
#                     'has_flowchart': any('FLOW' in t for t in types_present),
#                     'has_mindmap': any('MIND' in t or 'MAP' in t for t in types_present),
#                     'has_timeline': any('TIME' in t for t in types_present),
#                     'has_illustrations': any('ILLUST' in t or 'IMAGE' in t for t in types_present)
#                 },
#                 'total_diagrams': len(visual_concepts)
#             }
            
#         except Exception as e:
#             print(f"Error generating visuals: {e}")
#             return {
#                 'success': False,
#                 'error': str(e),
#                 'visuals': []
#             }
    
#     def _parse_visual_response(self, response_text):
#         """Parse the visual response into structured format"""
#         visuals = []
        
#         # Split by visual blocks
#         blocks = re.split(r'===VISUAL START===', response_text)
        
#         for block in blocks[1:]:  # Skip first empty split
#             if '===VISUAL END===' not in block:
#                 continue
            
#             # Extract content between START and END
#             content = block.split('===VISUAL END===')[0].strip()
            
#             visual = {}
#             for line in content.split('\n'):
#                 line = line.strip()
#                 if line.startswith('Type:'):
#                     visual['type'] = line.replace('Type:', '').strip()
#                 elif line.startswith('Title:'):
#                     visual['title'] = line.replace('Title:', '').strip()
#                 elif line.startswith('Description:'):
#                     visual['description'] = line.replace('Description:', '').strip()
#                 elif line.startswith('Key Elements:'):
#                     visual['key_elements'] = line.replace('Key Elements:', '').strip()
#                 elif line.startswith('Purpose:'):
#                     visual['purpose'] = line.replace('Purpose:', '').strip()
            
#             if 'type' in visual and 'title' in visual:
#                 visuals.append(visual)
        
#         return visuals
    
#     def _validate_mermaid_code(self, code, visual_type):
#         """Validate that Mermaid code is properly formatted"""
#         if not code or len(code.strip()) == 0:
#             return False
        
#         code = code.strip()
#         visual_type = visual_type.upper()
        
#         # Check for proper diagram type declaration
#         if 'FLOW' in visual_type:
#             return code.startswith('flowchart') or code.startswith('graph')
#         elif 'MIND' in visual_type or 'MAP' in visual_type:
#             return code.startswith('mindmap')
#         elif 'TIME' in visual_type:
#             return code.startswith('timeline')
        
#         return True
    
#     def generate_mermaid_diagram(self, concept, original_text):
#         """Generate clean, working Mermaid.js code"""
#         visual_type = concept.get('type', '').upper()
#         title = concept.get('title', 'Diagram')
#         description = concept.get('description', '')
#         key_elements = concept.get('key_elements', '')
        
#         # Determine diagram type and generate
#         if 'FLOW' in visual_type:
#             return self._generate_flowchart(title, description, key_elements, original_text)
#         elif 'MIND' in visual_type or 'MAP' in visual_type:
#             return self._generate_mindmap(title, description, key_elements, original_text)
#         elif 'TIME' in visual_type:
#             return self._generate_timeline(title, description, key_elements, original_text)
#         else:
#             return self._generate_flowchart(title, description, key_elements, original_text)
    
#     def _generate_flowchart(self, title, description, key_elements, context):
#         """Generate a colorful, filled flowchart"""
#         prompt = f"""
# Create ONLY Mermaid.js flowchart code with COLORS and STYLING. No explanations, no markdown fences.

# Topic: {title}
# Description: {description}
# Key Elements: {key_elements}

# ABSOLUTE REQUIREMENTS:
# 1. First line MUST be: flowchart TD
# 2. Use ONLY these shapes:
#    - [Rectangle] for processes
#    - {{{{Diamond}}}} for decisions (4 curly braces each side)
#    - ([Rounded]) for start/end
# 3. Use simple IDs: A, B, C, D, E, F, G
# 4. Keep labels 2-4 words maximum
# 5. Use --> for arrows
# 6. For decisions, use -->|Yes| and -->|No|
# 7. Create exactly 6-8 nodes
# 8. NO special characters in labels except spaces and hyphens
# 9. MUST add style classes for colors:
#    - classDef startEnd fill:#e1bee7,stroke:#8e24aa,stroke-width:3px,color:#000
#    - classDef process fill:#81d4fa,stroke:#0288d1,stroke-width:2px,color:#000
#    - classDef decision fill:#ffab91,stroke:#e64a19,stroke-width:2px,color:#000
# 10. Apply classes: class A,G startEnd; class B,D,E,F process; class C decision

# EXAMPLE OUTPUT (copy this structure):
# flowchart TD
#     A([Start]) --> B[First Step]
#     B --> C{{{{Question?}}}}
#     C -->|Yes| D[Action One]
#     C -->|No| E[Action Two]
#     D --> F[Next Step]
#     E --> F
#     F --> G([End])
    
#     classDef startEnd fill:#e1bee7,stroke:#8e24aa,stroke-width:3px,color:#000
#     classDef process fill:#81d4fa,stroke:#0288d1,stroke-width:2px,color:#000
#     classDef decision fill:#ffab91,stroke:#e64a19,stroke-width:2px,color:#000
#     class A,G startEnd
#     class B,D,E,F process
#     class C decision

# Generate ONLY the code, starting with 'flowchart TD':
# """
        
#         try:
#             response = self.model.generate_content(prompt)
#             code = self._clean_mermaid_code(response.text)
            
#             # Ensure it starts correctly
#             if not code.startswith('flowchart'):
#                 code = 'flowchart TD\n' + code
            
#             # Ensure styles are present
#             if 'classDef' not in code:
#                 code += '\n\nclassDef startEnd fill:#e1bee7,stroke:#8e24aa,stroke-width:3px,color:#000\n'
#                 code += 'classDef process fill:#81d4fa,stroke:#0288d1,stroke-width:2px,color:#000\n'
#                 code += 'classDef decision fill:#ffab91,stroke:#e64a19,stroke-width:2px,color:#000\n'
            
#             return code
#         except Exception as e:
#             print(f"Error generating flowchart: {e}")
#             return self._get_fallback_flowchart()
    
#     def _generate_mindmap(self, title, description, key_elements, context):
#         """Generate a colorful mindmap"""
#         # Clean title for mindmap root
#         clean_title = title[:30]  # Limit length
        
#         prompt = f"""
# Create ONLY Mermaid.js mindmap code with COLORS. No explanations, no markdown fences.

# Topic: {title}
# Description: {description}
# Key Elements: {key_elements}

# ABSOLUTE REQUIREMENTS:
# 1. First line MUST be: mindmap
# 2. Second line MUST be: root(({clean_title}))
# 3. Use 2-space indentation for each level
# 4. Maximum 3 levels deep
# 5. Keep labels 2-4 words maximum
# 6. Create exactly 4-5 main branches
# 7. Each branch should have 2-3 sub-items
# 8. NO special characters in labels
# 9. MUST add style for root node: :::urgent for orange/red color

# EXAMPLE OUTPUT (copy this structure):
# mindmap
#   root((Main Topic))
#     :::urgent
#     Branch One
#       Detail A
#       Detail B
#     Branch Two
#       Detail C
#       Detail D
#     Branch Three
#       Detail E
#       Detail F

# Generate ONLY the code, starting with 'mindmap':
# """
        
#         try:
#             response = self.model.generate_content(prompt)
#             code = self._clean_mermaid_code(response.text)
            
#             # Ensure it starts correctly
#             if not code.startswith('mindmap'):
#                 code = f'mindmap\n  root(({clean_title}))\n' + code
            
#             return code
#         except Exception as e:
#             print(f"Error generating mindmap: {e}")
#             return self._get_fallback_mindmap(title)
    
#     def _generate_timeline(self, title, description, key_elements, context):
#         """Generate a clean timeline"""
#         prompt = f"""
# Create ONLY Mermaid.js timeline code. No explanations, no markdown fences.

# Topic: {title}
# Description: {description}
# Key Elements: {key_elements}

# ABSOLUTE REQUIREMENTS:
# 1. First line MUST be: timeline
# 2. Second line MUST be: title {title}
# 3. Use format: Period : Event One : Event Two
# 4. Keep periods SHORT (years, dates, phases)
# 5. Keep events 3-5 words maximum
# 6. Create exactly 5-6 time periods
# 7. 1-2 events per period
# 8. NO special characters except colons and hyphens

# EXAMPLE OUTPUT (copy this structure):
# timeline
#     title Project Development
#     2020 : Planning Phase : Team Setup
#     2021 : Development : Initial Testing
#     2022 : Beta Release : User Feedback
#     2023 : Official Launch : Marketing
#     2024 : Expansion : New Features

# Generate ONLY the code, starting with 'timeline':
# """
        
#         try:
#             response = self.model.generate_content(prompt)
#             code = self._clean_mermaid_code(response.text)
            
#             # Ensure it starts correctly
#             if not code.startswith('timeline'):
#                 code = f'timeline\n    title {title}\n' + code
            
#             return code
#         except Exception as e:
#             print(f"Error generating timeline: {e}")
#             return self._get_fallback_timeline(title)
    
#     def _clean_mermaid_code(self, text):
#         """Clean and extract Mermaid code from response"""
#         # Remove markdown fences
#         text = re.sub(r'```mermaid\s*', '', text)
#         text = re.sub(r'```\s*', '', text)
        
#         # Remove any explanatory text before the diagram
#         lines = text.split('\n')
#         start_idx = 0
#         for i, line in enumerate(lines):
#             if line.strip().startswith(('flowchart', 'mindmap', 'timeline', 'graph')):
#                 start_idx = i
#                 break
        
#         text = '\n'.join(lines[start_idx:])
#         return text.strip()
    
#     def _generate_image_prompt(self, concept):
#         """Generate a detailed prompt for AI image generation"""
#         title = concept.get('title', '')
#         description = concept.get('description', '')
#         key_elements = concept.get('key_elements', '')
        
#         prompt = f"""Educational illustration: {title}. {description}. 
# Key elements: {key_elements}. 
# Style: Clean, modern, professional educational diagram with clear labels, 
# vibrant colors, simple shapes, suitable for learning materials."""
        
#         return prompt
    
#     def _get_fallback_diagram(self, visual_type):
#         """Get appropriate fallback based on type"""
#         visual_type = visual_type.upper()
#         if 'FLOW' in visual_type:
#             return self._get_fallback_flowchart()
#         elif 'MIND' in visual_type or 'MAP' in visual_type:
#             return self._get_fallback_mindmap("Concept Map")
#         elif 'TIME' in visual_type:
#             return self._get_fallback_timeline("Timeline")
#         return self._get_fallback_flowchart()
    
#     def _get_fallback_flowchart(self):
#         """Fallback flowchart if generation fails"""
#         return """flowchart TD
#     A([Start]) --> B[Gather Information]
#     B --> C{Understand Topic?}
#     C -->|Yes| D[Apply Knowledge]
#     C -->|No| E[Review Material]
#     E --> B
#     D --> F[Practice]
#     F --> G([Complete])"""
    
#     def _get_fallback_mindmap(self, title):
#         """Fallback mindmap if generation fails"""
#         return f"""mindmap
#   root(({title}))
#     Key Concept One
#       Detail A
#       Detail B
#     Key Concept Two
#       Detail C
#       Detail D
#     Key Concept Three
#       Detail E
#       Detail F
#     Application
#       Practice
#       Review"""
    
#     def _get_fallback_timeline(self, title):
#         """Fallback timeline if generation fails"""
#         return f"""timeline
#     title {title}
#     Phase 1 : Introduction : Setup
#     Phase 2 : Development : Learning
#     Phase 3 : Practice : Application
#     Phase 4 : Mastery : Review
#     Phase 5 : Extension : Advanced Topics"""
    
#     def _generate_fallback_visuals(self, text, visual_type):
#         """Generate basic fallback visuals when parsing fails"""
#         visuals = []
        
#         if visual_type in ['flowchart', 'everything']:
#             visuals.append({
#                 'type': 'FLOWCHART',
#                 'title': 'Process Overview',
#                 'description': 'Shows the main process flow',
#                 'key_elements': 'Start, Process, Decision, End',
#                 'purpose': 'Understand the workflow'
#             })
        
#         if visual_type in ['mindmap', 'everything']:
#             visuals.append({
#                 'type': 'MINDMAP',
#                 'title': 'Concept Map',
#                 'description': 'Shows relationships between concepts',
#                 'key_elements': 'Main topic, Subtopics, Details',
#                 'purpose': 'Visualize concept structure'
#             })
        
#         if visual_type in ['timeline', 'everything']:
#             visuals.append({
#                 'type': 'TIMELINE',
#                 'title': 'Development Timeline',
#                 'description': 'Shows chronological progression',
#                 'key_elements': 'Phases, Events, Milestones',
#                 'purpose': 'Track progress over time'
#             })
        
#         return visuals
    
#     def _save_mermaid_file(self, concept, output_folder):
#         """Save Mermaid code to .mmd file"""
#         try:
#             os.makedirs(output_folder, exist_ok=True)
            
#             title = concept.get('title', 'diagram').lower()
#             # Clean filename
#             title = re.sub(r'[^\w\s-]', '', title)
#             title = re.sub(r'[-\s]+', '_', title)
#             title = title[:50]
            
#             filename = f"{title}.mmd"
#             filepath = os.path.join(output_folder, filename)
            
#             with open(filepath, 'w', encoding='utf-8') as f:
#                 mermaid_code = concept.get('mermaid_code', '')
#                 f.write(mermaid_code)
            
#             concept['saved_file'] = filepath
#             print(f"Saved: {filepath}")
            
#         except Exception as e:
#             print(f"Error saving file: {e}")


# Example usage:
"""
Visual Generator Module
Generates educational visuals: flowcharts, mindmaps, and timelines using Mermaid.js
"""
import google.generativeai as genai
import os
import re
from dotenv import load_dotenv

load_dotenv()

class VisualGenerator:
    def __init__(self):
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-3-flash')
    
    def generate_visuals(self, text, output_folder=None, visual_type='flowchart'):
        """Generate visual concepts and Mermaid diagrams based on type"""
        
        # Determine what to generate based on visual_type
        if visual_type == 'flowchart':
            types_instruction = "Generate 3-5 FLOWCHARTS showing processes, decision trees, and workflows"
            expected_count = 3
        elif visual_type == 'mindmap':
            types_instruction = "Generate 3-5 MINDMAPS showing concept relationships and hierarchies"
            expected_count = 3
        elif visual_type == 'timeline':
            types_instruction = "Generate 2-3 TIMELINES showing chronological progression and historical development"
            expected_count = 2
        else:
            # Default to flowchart if invalid type
            types_instruction = "Generate 3-5 FLOWCHARTS showing processes, decision trees, and workflows"
            expected_count = 3
        
        prompt = f"""
Based on the following educational content, create visual concepts.

{types_instruction}

For each visual, provide EXACTLY in this format (including the separators):

===VISUAL START===
Type: [FLOWCHART/MINDMAP/TIMELINE]
Title: [clear, concise title - MAX 5 WORDS]
Description: [what it shows - 1 sentence ONLY]
Key Elements: [element1, element2, element3, element4]
Purpose: [learning objective - 1 sentence ONLY]
===VISUAL END===

CRITICAL RULES:
- Use EXACTLY the format above with ===VISUAL START=== and ===VISUAL END===
- Keep titles SHORT (max 5 words)
- Keep descriptions BRIEF (1 sentence, max 15 words)
- List 3-5 key elements as simple comma-separated items
- Use clear, educational language
- Generate EXACTLY the number requested

Content to visualize:
{text[:3000]}

Generate the visuals now:
"""
        
        try:
            response = self.model.generate_content(prompt)
            print("VisualGenerator raw response received")
            
            visual_concepts = self._parse_visual_response(response.text)
            print(f"Parsed {len(visual_concepts)} visual concepts")
            
            if len(visual_concepts) == 0:
                print("No visuals parsed, using fallback generation")
                visual_concepts = self._generate_fallback_visuals(text, visual_type)
            
            # Generate appropriate content for each visual
            for i, concept in enumerate(visual_concepts):
                print(f"Processing visual {i+1}: {concept.get('type')} - {concept.get('title')}")
                visual_type_val = concept.get('type', '').upper()
                
                mermaid_code = self.generate_mermaid_diagram(concept, text)
                if mermaid_code:
                    # Validate Mermaid code
                    if self._validate_mermaid_code(mermaid_code, concept.get('type', '')):
                        concept['mermaid_code'] = mermaid_code
                        
                        # Save to file if output folder provided
                        if output_folder:
                            self._save_mermaid_file(concept, output_folder)
                    else:
                        print(f"Invalid Mermaid code for {concept.get('title')}, using fallback")
                        concept['mermaid_code'] = self._get_fallback_diagram(concept.get('type', 'FLOWCHART'))
            
            # Validate required types
            types_present = [v.get('type', '').upper() for v in visual_concepts]
            
            return {
                'success': True,
                'visuals': visual_concepts,
                'validation': {
                    'has_flowchart': any('FLOW' in t for t in types_present),
                    'has_mindmap': any('MIND' in t or 'MAP' in t for t in types_present),
                    'has_timeline': any('TIME' in t for t in types_present)
                },
                'total_diagrams': len(visual_concepts)
            }
            
        except Exception as e:
            print(f"Error generating visuals: {e}")
            return {
                'success': False,
                'error': str(e),
                'visuals': []
            }
    
    def _parse_visual_response(self, response_text):
        """Parse the visual response into structured format"""
        visuals = []
        
        # Split by visual blocks
        blocks = re.split(r'===VISUAL START===', response_text)
        
        for block in blocks[1:]:  # Skip first empty split
            if '===VISUAL END===' not in block:
                continue
            
            # Extract content between START and END
            content = block.split('===VISUAL END===')[0].strip()
            
            visual = {}
            for line in content.split('\n'):
                line = line.strip()
                if line.startswith('Type:'):
                    visual['type'] = line.replace('Type:', '').strip()
                elif line.startswith('Title:'):
                    visual['title'] = line.replace('Title:', '').strip()
                elif line.startswith('Description:'):
                    visual['description'] = line.replace('Description:', '').strip()
                elif line.startswith('Key Elements:'):
                    visual['key_elements'] = line.replace('Key Elements:', '').strip()
                elif line.startswith('Purpose:'):
                    visual['purpose'] = line.replace('Purpose:', '').strip()
            
            if 'type' in visual and 'title' in visual:
                visuals.append(visual)
        
        return visuals
    
    def _validate_mermaid_code(self, code, visual_type):
        """Validate that Mermaid code is properly formatted"""
        if not code or len(code.strip()) == 0:
            return False
        
        code = code.strip()
        visual_type = visual_type.upper()
        
        # Check for proper diagram type declaration
        if 'FLOW' in visual_type:
            return code.startswith('flowchart') or code.startswith('graph')
        elif 'MIND' in visual_type or 'MAP' in visual_type:
            return code.startswith('mindmap')
        elif 'TIME' in visual_type:
            return code.startswith('timeline')
        
        return True
    
    def generate_mermaid_diagram(self, concept, original_text):
        """Generate clean, working Mermaid.js code"""
        visual_type = concept.get('type', '').upper()
        title = concept.get('title', 'Diagram')
        description = concept.get('description', '')
        key_elements = concept.get('key_elements', '')
        
        # Determine diagram type and generate
        if 'FLOW' in visual_type:
            return self._generate_flowchart(title, description, key_elements, original_text)
        elif 'MIND' in visual_type or 'MAP' in visual_type:
            return self._generate_mindmap(title, description, key_elements, original_text)
        elif 'TIME' in visual_type:
            return self._generate_timeline(title, description, key_elements, original_text)
        else:
            return self._generate_flowchart(title, description, key_elements, original_text)
    
    def _generate_flowchart(self, title, description, key_elements, context):
        """Generate a colorful, filled flowchart"""
        prompt = f"""
Create ONLY Mermaid.js flowchart code with COLORS and STYLING. No explanations, no markdown fences.

Topic: {title}
Description: {description}
Key Elements: {key_elements}

ABSOLUTE REQUIREMENTS:
1. First line MUST be: flowchart TD
2. Use ONLY these shapes:
   - [Rectangle] for processes
   - {{{{Diamond}}}} for decisions (4 curly braces each side)
   - ([Rounded]) for start/end
3. Use simple IDs: A, B, C, D, E, F, G
4. Keep labels 2-4 words maximum
5. Use --> for arrows
6. For decisions, use -->|Yes| and -->|No|
7. Create exactly 6-8 nodes
8. NO special characters in labels except spaces and hyphens
9. MUST add style classes for colors:
   - classDef startEnd fill:#e1bee7,stroke:#8e24aa,stroke-width:3px,color:#000
   - classDef process fill:#81d4fa,stroke:#0288d1,stroke-width:2px,color:#000
   - classDef decision fill:#ffab91,stroke:#e64a19,stroke-width:2px,color:#000
10. Apply classes: class A,G startEnd; class B,D,E,F process; class C decision

EXAMPLE OUTPUT (copy this structure):
flowchart TD
    A([Start]) --> B[First Step]
    B --> C{{{{Question?}}}}
    C -->|Yes| D[Action One]
    C -->|No| E[Action Two]
    D --> F[Next Step]
    E --> F
    F --> G([End])
    
    classDef startEnd fill:#e1bee7,stroke:#8e24aa,stroke-width:3px,color:#000
    classDef process fill:#81d4fa,stroke:#0288d1,stroke-width:2px,color:#000
    classDef decision fill:#ffab91,stroke:#e64a19,stroke-width:2px,color:#000
    class A,G startEnd
    class B,D,E,F process
    class C decision

Generate ONLY the code, starting with 'flowchart TD':
"""
        
        try:
            response = self.model.generate_content(prompt)
            code = self._clean_mermaid_code(response.text)
            
            # Ensure it starts correctly
            if not code.startswith('flowchart'):
                code = 'flowchart TD\n' + code
            
            # Ensure styles are present
            if 'classDef' not in code:
                code += '\n\nclassDef startEnd fill:#e1bee7,stroke:#8e24aa,stroke-width:3px,color:#000\n'
                code += 'classDef process fill:#81d4fa,stroke:#0288d1,stroke-width:2px,color:#000\n'
                code += 'classDef decision fill:#ffab91,stroke:#e64a19,stroke-width:2px,color:#000\n'
            
            return code
        except Exception as e:
            print(f"Error generating flowchart: {e}")
            return self._get_fallback_flowchart()
    
    def _generate_mindmap(self, title, description, key_elements, context):
        """Generate a colorful mindmap"""
        # Clean title for mindmap root
        clean_title = title[:30]  # Limit length
        
        prompt = f"""
Create ONLY Mermaid.js mindmap code with COLORS. No explanations, no markdown fences.

Topic: {title}
Description: {description}
Key Elements: {key_elements}

ABSOLUTE REQUIREMENTS:
1. First line MUST be: mindmap
2. Second line MUST be: root(({clean_title}))
3. Use 2-space indentation for each level
4. Maximum 3 levels deep
5. Keep labels 2-4 words maximum
6. Create exactly 4-5 main branches
7. Each branch should have 2-3 sub-items
8. NO special characters in labels
9. MUST add style for root node: :::urgent for orange/red color

EXAMPLE OUTPUT (copy this structure):
mindmap
  root((Main Topic))
    :::urgent
    Branch One
      Detail A
      Detail B
    Branch Two
      Detail C
      Detail D
    Branch Three
      Detail E
      Detail F

Generate ONLY the code, starting with 'mindmap':
"""
        
        try:
            response = self.model.generate_content(prompt)
            code = self._clean_mermaid_code(response.text)
            
            # Ensure it starts correctly
            if not code.startswith('mindmap'):
                code = f'mindmap\n  root(({clean_title}))\n' + code
            
            return code
        except Exception as e:
            print(f"Error generating mindmap: {e}")
            return self._get_fallback_mindmap(title)
    
    def _generate_timeline(self, title, description, key_elements, context):
        """Generate a clean timeline"""
        prompt = f"""
Create ONLY Mermaid.js timeline code. No explanations, no markdown fences.

Topic: {title}
Description: {description}
Key Elements: {key_elements}

ABSOLUTE REQUIREMENTS:
1. First line MUST be: timeline
2. Second line MUST be: title {title}
3. Use format: Period : Event One : Event Two
4. Keep periods SHORT (years, dates, phases)
5. Keep events 3-5 words maximum
6. Create exactly 5-6 time periods
7. 1-2 events per period
8. NO special characters except colons and hyphens

EXAMPLE OUTPUT (copy this structure):
timeline
    title Project Development
    2020 : Planning Phase : Team Setup
    2021 : Development : Initial Testing
    2022 : Beta Release : User Feedback
    2023 : Official Launch : Marketing
    2024 : Expansion : New Features

Generate ONLY the code, starting with 'timeline':
"""
        
        try:
            response = self.model.generate_content(prompt)
            code = self._clean_mermaid_code(response.text)
            
            # Ensure it starts correctly
            if not code.startswith('timeline'):
                code = f'timeline\n    title {title}\n' + code
            
            return code
        except Exception as e:
            print(f"Error generating timeline: {e}")
            return self._get_fallback_timeline(title)
    
    def _clean_mermaid_code(self, text):
        """Clean and extract Mermaid code from response"""
        # Remove markdown fences
        text = re.sub(r'```mermaid\s*', '', text)
        text = re.sub(r'```\s*', '', text)
        
        # Remove any explanatory text before the diagram
        lines = text.split('\n')
        start_idx = 0
        for i, line in enumerate(lines):
            if line.strip().startswith(('flowchart', 'mindmap', 'timeline', 'graph')):
                start_idx = i
                break
        
        text = '\n'.join(lines[start_idx:])
        return text.strip()
    
    def _get_fallback_diagram(self, visual_type):
        """Get appropriate fallback based on type"""
        visual_type = visual_type.upper()
        if 'FLOW' in visual_type:
            return self._get_fallback_flowchart()
        elif 'MIND' in visual_type or 'MAP' in visual_type:
            return self._get_fallback_mindmap("Concept Map")
        elif 'TIME' in visual_type:
            return self._get_fallback_timeline("Timeline")
        return self._get_fallback_flowchart()
    
    def _get_fallback_flowchart(self):
        """Fallback flowchart if generation fails"""
        return """flowchart TD
    A([Start]) --> B[Gather Information]
    B --> C{Understand Topic?}
    C -->|Yes| D[Apply Knowledge]
    C -->|No| E[Review Material]
    E --> B
    D --> F[Practice]
    F --> G([Complete])"""
    
    def _get_fallback_mindmap(self, title):
        """Fallback mindmap if generation fails"""
        return f"""mindmap
  root(({title}))
    Key Concept One
      Detail A
      Detail B
    Key Concept Two
      Detail C
      Detail D
    Key Concept Three
      Detail E
      Detail F
    Application
      Practice
      Review"""
    
    def _get_fallback_timeline(self, title):
        """Fallback timeline if generation fails"""
        return f"""timeline
    title {title}
    Phase 1 : Introduction : Setup
    Phase 2 : Development : Learning
    Phase 3 : Practice : Application
    Phase 4 : Mastery : Review
    Phase 5 : Extension : Advanced Topics"""
    
    def _generate_fallback_visuals(self, text, visual_type):
        """Generate basic fallback visuals when parsing fails"""
        visuals = []
        
        if visual_type == 'flowchart':
            visuals.append({
                'type': 'FLOWCHART',
                'title': 'Process Overview',
                'description': 'Shows the main process flow',
                'key_elements': 'Start, Process, Decision, End',
                'purpose': 'Understand the workflow'
            })
        
        if visual_type == 'mindmap':
            visuals.append({
                'type': 'MINDMAP',
                'title': 'Concept Map',
                'description': 'Shows relationships between concepts',
                'key_elements': 'Main topic, Subtopics, Details',
                'purpose': 'Visualize concept structure'
            })
        
        if visual_type == 'timeline':
            visuals.append({
                'type': 'TIMELINE',
                'title': 'Development Timeline',
                'description': 'Shows chronological progression',
                'key_elements': 'Phases, Events, Milestones',
                'purpose': 'Track progress over time'
            })
        
        return visuals
    
    def _save_mermaid_file(self, concept, output_folder):
        """Save Mermaid code to .mmd file"""
        try:
            os.makedirs(output_folder, exist_ok=True)
            
            title = concept.get('title', 'diagram').lower()
            # Clean filename
            title = re.sub(r'[^\w\s-]', '', title)
            title = re.sub(r'[-\s]+', '_', title)
            title = title[:50]
            
            filename = f"{title}.mmd"
            filepath = os.path.join(output_folder, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                mermaid_code = concept.get('mermaid_code', '')
                f.write(mermaid_code)
            
            concept['saved_file'] = filepath
            print(f"Saved: {filepath}")
            
        except Exception as e:
            print(f"Error saving file: {e}")