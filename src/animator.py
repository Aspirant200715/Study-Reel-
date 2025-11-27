# src/animator.py
import ollama
import json
import re
import subprocess
import tempfile
import os
import numpy as np
from typing import Dict, List, Any, Tuple

class EducationalAnimator:
    def __init__(self, model_name: str = 'phi3:mini'):
        self.model_name = model_name
        self.output_dir = "../outputs"
        os.makedirs(self.output_dir, exist_ok=True)
        
    def text_to_animation_plan(self, user_text: str) -> Dict[str, Any]:
        """
        Convert any educational text description into structured animation plan
        using local LLM (Ollama)
        """
        prompt = f"""
        You are an expert educational animation designer. Convert the user's educational concept description into a detailed animation plan.
        
        USER CONCEPT: "{user_text}"
        
        OUTPUT ONLY VALID JSON in this exact format:
        {{
            "title": "Descriptive title for the animation",
            "description": "Brief description of what will be animated",
            "objects": [
                {{
                    "id": "unique_id_1",
                    "type": "circle|rectangle|line|arrow|text|equation|image|polygon",
                    "properties": {{
                        "color": "RED|BLUE|GREEN|YELLOW|WHITE|ORANGE|PURPLE",
                        "position": [x, y, z],
                        "text": "Label text if applicable",
                        "size": 1.0,
                        "radius": 0.5,
                        "width": 2.0,
                        "height": 1.0,
                        "equation": "LaTeX equation if type is equation"
                    }}
                }}
            ],
            "animations": [
                {{
                    "object": "object_id",
                    "action": "create|fade_in|fade_out|move|write|draw|transform|highlight|rotate",
                    "duration": 2.0,
                    "start_time": 0.0,
                    "parameters": {{
                        "path": [[x1,y1,z1], [x2,y2,z2], ...],
                        "target": [x, y, z],
                        "color": "COLOR"
                    }}
                }}
            ],
            "style": {{
                "background_color": "BLACK|WHITE|BLUE",
                "show_grid": false,
                "theme": "professional"
            }}
        }}
        
        IMPORTANT: 
        - Use appropriate objects for the educational concept
        - Create logical animation sequences
        - Include relevant labels and explanations
        - Make it educationally valuable
        
        EXAMPLES:
        
        For "Pythagoras theorem":
        - Use triangles and squares
        - Animate squares growing on triangle sides
        - Show area calculations
        
        For "Bubble sort":
        - Use rectangular bars for numbers
        - Animate comparisons and swaps
        - Highlight sorted sections
        
        For "Photosynthesis":
        - Use sun, plant, CO2, O2 elements
        - Animate energy and gas flows
        - Show chemical equations
        """
        
        try:
            print("🧠 Analyzing educational concept with AI...")
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={'temperature': 0.1}  # Low randomness for consistent JSON
            )
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response['response'], re.DOTALL)
            if json_match:
                animation_plan = json.loads(json_match.group())
                print("✅ Successfully parsed animation plan")
                return animation_plan
                
        except Exception as e:
            print(f"❌ AI parsing failed: {e}")
        
        # Fallback plan that works for any concept
        return self._get_fallback_plan(user_text)
    
    def _get_fallback_plan(self, user_text: str) -> Dict[str, Any]:
        """Provide a basic animation plan when AI parsing fails"""
        return {
            "title": f"Explanation: {user_text[:30]}...",
            "description": user_text,
            "objects": [
                {
                    "id": "main_text",
                    "type": "text",
                    "properties": {
                        "text": user_text,
                        "color": "WHITE",
                        "position": [0, 0, 0],
                        "font_size": 24
                    }
                },
                {
                    "id": "background",
                    "type": "rectangle", 
                    "properties": {
                        "color": "BLUE",
                        "width": 10,
                        "height": 6,
                        "position": [0, 0, -1]  # Behind text
                    }
                }
            ],
            "animations": [
                {
                    "object": "background",
                    "action": "fade_in",
                    "duration": 1.0,
                    "start_time": 0.0
                },
                {
                    "object": "main_text", 
                    "action": "write",
                    "duration": 3.0,
                    "start_time": 1.0
                }
            ],
            "style": {
                "background_color": "BLACK",
                "show_grid": False,
                "theme": "professional"
            }
        }
    
    def generate_manim_code(self, animation_plan: Dict[str, Any]) -> str:
        """Generate Manim Python code from animation plan"""
        
        objects_code = ""
        for obj in animation_plan.get("objects", []):
            obj_id = obj["id"]
            obj_type = obj["type"]
            props = obj.get("properties", {})
            
            if obj_type == "text":
                objects_code += f'''
        # Text: {obj_id}
        {obj_id} = Text(
            "{props.get('text', 'Text')}",
            font_size={props.get('font_size', 24)},
            color=self._get_color("{props.get('color', 'WHITE')}")
        )
        {obj_id}.move_to([{props.get('position', [0,0,0])[0]}, {props.get('position', [0,0,0])[1]}, {props.get('position', [0,0,0])[2]}])
                '''
                
            elif obj_type == "circle":
                objects_code += f'''
        # Circle: {obj_id}
        {obj_id} = Circle(
            radius={props.get('radius', 0.5)},
            color=self._get_color("{props.get('color', 'WHITE')}"),
            fill_opacity=0.5
        )
        {obj_id}.move_to([{props.get('position', [0,0,0])[0]}, {props.get('position', [0,0,0])[1]}, {props.get('position', [0,0,0])[2]}])
                '''
                
            elif obj_type == "rectangle":
                objects_code += f'''
        # Rectangle: {obj_id}
        {obj_id} = Rectangle(
            height={props.get('height', 1.0)},
            width={props.get('width', 2.0)},
            color=self._get_color("{props.get('color', 'WHITE')}"),
            fill_opacity=0.5
        )
        {obj_id}.move_to([{props.get('position', [0,0,0])[0]}, {props.get('position', [0,0,0])[1]}, {props.get('position', [0,0,0])[2]}])
                '''
                
            elif obj_type == "line":
                points = props.get('points', [[-2, 0, 0], [2, 0, 0]])
                objects_code += f'''
        # Line: {obj_id}
        {obj_id} = Line(
            start=[{points[0][0]}, {points[0][1]}, {points[0][2]}],
            end=[{points[1][0]}, {points[1][1]}, {points[1][2]}],
            color=self._get_color("{props.get('color', 'WHITE')}")
        )
                '''
        
        # Generate animation sequences
        animations_code = ""
        for anim in animation_plan.get("animations", []):
            obj_id = anim["object"]
            action = anim["action"]
            duration = anim.get("duration", 1.0)
            start_time = anim.get("start_time", 0.0)
            
            if start_time > 0:
                animations_code += f'        self.wait({start_time})\n'
                
            if action == "create":
                animations_code += f'        self.play(Create({obj_id}), run_time={duration})\n'
            elif action == "fade_in":
                animations_code += f'        self.play(FadeIn({obj_id}), run_time={duration})\n'
            elif action == "fade_out":
                animations_code += f'        self.play(FadeOut({obj_id}), run_time={duration})\n'
            elif action == "write":
                animations_code += f'        self.play(Write({obj_id}), run_time={duration})\n'
            elif action == "move":
                target = anim.get("parameters", {}).get("target", [2, 0, 0])
                animations_code += f'        self.play({obj_id}.animate.move_to([{target[0]}, {target[1]}, {target[2]}]), run_time={duration})\n'
        
        manim_template = f'''
from manim import *
import numpy as np

class EducationalAnimation(Scene):
    def construct(self):
        # Setup scene style
        style = {json.dumps(animation_plan.get('style', {}))}
        self.camera.background_color = self._get_color(style.get('background_color', 'BLACK'))
        
        # Create title
        title = Text("{animation_plan.get('title', 'Educational Animation')}", 
                    font_size=36, 
                    color=WHITE)
        title.to_edge(UP)
        self.play(Write(title), run_time=1.5)
        
        # Create all objects
{objects_code}
        
        # Execute animations
{animations_code}
        
        # Final pause
        self.wait(2)
    
    def _get_color(self, color_name):
        colors = {{
            "RED": RED, "BLUE": BLUE, "GREEN": GREEN, "YELLOW": YELLOW,
            "WHITE": WHITE, "BLACK": BLACK, "ORANGE": ORANGE, "PURPLE": PURPLE
        }}
        return colors.get(color_name.upper(), WHITE)

if __name__ == "__main__":
    scene = EducationalAnimation()
    scene.render()
'''
        return manim_template
    
    def render_animation(self, animation_plan: Dict[str, Any], output_filename: str) -> str:
        """Render animation using Manim"""
        
        # Generate Manim code
        manim_code = self.generate_manim_code(animation_plan)
        
        # Create temporary Python file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(manim_code)
            temp_file = f.name
        
        try:
            print("🎬 Rendering animation with Manim...")
            
            # Run Manim to generate video
            result = subprocess.run([
                'manim', '-ql', temp_file, 'EducationalAnimation', 
                '-o', output_filename
            ], capture_output=True, text=True, cwd=self.output_dir)
            
            if result.returncode == 0:
                video_path = os.path.join(self.output_dir, f"{output_filename}.mp4")
                if os.path.exists(video_path):
                    print(f"✅ Animation rendered: {video_path}")
                    return video_path
                else:
                    print("❌ Video file not found after rendering")
                    return None
            else:
                print(f"❌ Manim rendering failed: {result.stderr}")
                return None
                
        except Exception as e:
            print(f"❌ Rendering error: {e}")
            return None
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def generate(self, user_text: str) -> Tuple[str, Dict[str, Any]]:
        """
        Main method: Convert educational text to animation video
        
        Returns:
            tuple: (video_file_path, animation_plan)
        """
        print(f"🚀 Processing: '{user_text}'")
        
        # Step 1: Convert text to animation plan
        animation_plan = self.text_to_animation_plan(user_text)
        
        # Step 2: Generate unique filename
        import hashlib
        filename_hash = hashlib.md5(user_text.encode()).hexdigest()[:8]
        output_filename = f"animation_{filename_hash}"
        
        # Step 3: Render animation
        video_path = self.render_animation(animation_plan, output_filename)
        
        return video_path, animation_plan

# Simple test
if __name__ == "__main__":
    animator = EducationalAnimator()
    
    # Test with a simple concept
    test_text = "Show a circle transforming into a square"
    video, plan = animator.generate(test_text)
    
    if video:
        print(f"🎉 Test successful! Video: {video}")
    else:
        print("❌ Test failed")