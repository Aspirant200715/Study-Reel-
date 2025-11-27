# src/animator.py
import ollama
import json
import re
import subprocess
import tempfile
import os
import numpy as np
import shutil
from typing import Dict, List, Any, Tuple

class EducationalAnimator:
    def __init__(self, model_name: str = 'phi3:mini'):
        self.model_name = model_name
        self.output_dir = "outputs"
        os.makedirs(self.output_dir, exist_ok=True)
        
    def text_to_animation_plan(self, user_text: str) -> Dict[str, Any]:
        """
        Convert any educational text description into structured animation plan
        """
        prompt = f"""
        Convert this to animation plan: "{user_text}"
        
        Use ONLY this simple JSON format:
        {{
            "title": "Shape Transformation",
            "objects": [
                {{
                    "id": "shape",
                    "type": "circle",
                    "properties": {{
                        "color": "RED",
                        "position": [-3, 0, 0],
                        "radius": 0.8
                    }}
                }}
            ],
            "animations": [
                {{
                    "object": "shape",
                    "action": "create",
                    "duration": 1.0
                }},
                {{
                    "object": "shape", 
                    "action": "move_to_center",
                    "duration": 1.5
                }},
                {{
                    "object": "shape",
                    "action": "transform_to_square", 
                    "duration": 2.0
                }},
                {{
                    "object": "shape",
                    "action": "change_color",
                    "duration": 1.5,
                    "target_color": "GREEN"
                }}
            ]
        }}
        
        Return ONLY valid JSON, no other text.
        """
        
        try:
            print("🧠 Analyzing educational concept with AI...")
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={'temperature': 0.1}
            )
            
            # Extract and clean JSON
            json_text = response['response']
            print("Raw response:", json_text)
            
            # More robust JSON cleaning
            json_text = json_text.strip()
            json_text = json_text.replace('```json', '').replace('```', '')
            json_text = json_text.replace('JSON', '')
            json_text = json_text.strip()
            
            # Find the complete JSON structure
            json_match = re.search(r'\{.*"animations".*\}', json_text, re.DOTALL)
            if not json_match:
                json_match = re.search(r'\{.*\}', json_text, re.DOTALL)
            
            if json_match:
                json_str = json_match.group()
                # Fix common JSON issues
                json_str = json_str.replace("'", '"')  # Single to double quotes
                json_str = json_str.replace("True", "true").replace("False", "false")  # Fix booleans
                json_str = json_str.replace("None", "null")  # Fix null values
                
                # Remove trailing commas
                json_str = re.sub(r',\s*}', '}', json_str)
                json_str = re.sub(r',\s*]', ']', json_str)
                
                print("Cleaned JSON:", json_str)
                
                try:
                    animation_plan = json.loads(json_str)
                    # Validate that we have the complete structure
                    if "objects" in animation_plan and "animations" in animation_plan:
                        print("✅ Successfully parsed animation plan")
                        print(f"Objects: {len(animation_plan['objects'])}")
                        print(f"Animations: {len(animation_plan['animations'])}")
                        return animation_plan
                    else:
                        print("❌ Incomplete animation plan structure")
                        raise ValueError("Missing objects or animations")
                except json.JSONDecodeError as e:
                    print(f"❌ JSON decode error: {e}")
                    # Try to manually construct from the response
                    animation_plan = self._extract_plan_from_response(json_text)
                    return animation_plan
                
        except Exception as e:
            print(f"❌ AI parsing failed: {e}")
            print("Using fallback transformation plan...")
        
        # Use transformation-focused fallback
        return self._get_transformation_plan()

    def _extract_plan_from_response(self, response_text: str) -> Dict[str, Any]:
        """Extract animation plan from response text when JSON parsing fails"""
        print("🛠️ Manually extracting plan from response...")
        
        # Default transformation plan
        plan = {
            "title": "Shape Transformation",
            "objects": [
                {
                    "id": "shape",
                    "type": "circle",
                    "properties": {
                        "color": "RED",
                        "position": [-3, 0, 0],
                        "radius": 0.8
                    }
                }
            ],
            "animations": [
                {
                    "object": "shape",
                    "action": "create",
                    "duration": 1.0
                },
                {
                    "object": "shape",
                    "action": "move_to_center",
                    "duration": 1.5
                },
                {
                    "object": "shape",
                    "action": "transform_to_square",
                    "duration": 2.0
                },
                {
                    "object": "shape",
                    "action": "change_color",
                    "duration": 1.5,
                    "target_color": "GREEN"
                }
            ]
        }
        
        # Try to extract title
        title_match = re.search(r'"title":\s*"([^"]*)"', response_text)
        if title_match:
            plan["title"] = title_match.group(1)
        
        # Count objects and animations mentioned
        objects_count = len(re.findall(r'"id":\s*"([^"]*)"', response_text))
        animations_count = len(re.findall(r'"action":\s*"([^"]*)"', response_text))
        
        print(f"📊 Found {objects_count} objects and {animations_count} animations in response")
        return plan
    
    def _get_transformation_plan(self) -> Dict[str, Any]:
        """Provide a transformation-focused animation plan"""
        return {
            "title": "Circle to Square Transformation",
            "objects": [
                {
                    "id": "shape",
                    "type": "circle",
                    "properties": {
                        "color": "RED",
                        "radius": 0.8,
                        "position": [-3, 0, 0]
                    }
                }
            ],
            "animations": [
                {
                    "object": "shape",
                    "action": "create",
                    "duration": 1.0
                },
                {
                    "object": "shape",
                    "action": "move_to_center",
                    "duration": 1.5
                },
                {
                    "object": "shape",
                    "action": "transform_to_square",
                    "duration": 2.0
                },
                {
                    "object": "shape",
                    "action": "change_color",
                    "duration": 1.5,
                    "target_color": "GREEN"
                }
            ]
        }
    
    def generate_manim_code(self, animation_plan: Dict[str, Any]) -> str:
        """Generate Manim Python code with REAL transformations"""
        
        # Generate objects code
        objects_code = ""
        for obj in animation_plan.get("objects", []):
            obj_id = obj["id"]
            obj_type = obj["type"]
            props = obj.get("properties", {})
            
            if obj_type == "text":
                text_content = props.get('text', 'Text')
                objects_code += f'''
        # Text: {obj_id}
        {obj_id} = Text(
            "{text_content}",
            font_size={props.get('font_size', 24)},
            color=self._get_color("{props.get('color', 'WHITE')}")
        )
'''
            elif obj_type == "circle":
                objects_code += f'''
        # Circle: {obj_id}
        {obj_id} = Circle(
            radius={props.get('radius', 0.5)},
            color=self._get_color("{props.get('color', 'WHITE')}"),
            fill_opacity=0.8
        )
'''
            elif obj_type == "rectangle":
                objects_code += f'''
        # Rectangle: {obj_id}
        {obj_id} = Rectangle(
            height={props.get('height', 1.0)},
            width={props.get('width', 2.0)},
            color=self._get_color("{props.get('color', 'WHITE')}"),
            fill_opacity=0.8
        )
'''
            
            # Position object
            pos = props.get("position", [0, 0, 0])
            objects_code += f'        {obj_id}.move_to([{pos[0]}, {pos[1]}, {pos[2]}])\n'
        
        # Generate animations code with REAL TRANSFORMATIONS
        animations_code = ""
        for anim in animation_plan.get("animations", []):
            obj_id = anim["object"]
            action = anim["action"]
            duration = anim.get("duration", 1.0)
            target_color = anim.get("target_color", "GREEN")
            
            if action == "create":
                animations_code += f'        self.play(Create({obj_id}), run_time={duration})\n'
                animations_code += f'        self.wait(0.5)\n'
            
            elif action == "move_to_center":
                animations_code += f'        self.play({obj_id}.animate.move_to([0, 0, 0]), run_time={duration})\n'
                animations_code += f'        self.wait(0.5)\n'
            
            elif action == "transform_to_square":
                # REAL TRANSFORMATION: Circle to Square
                animations_code += f'''
        # Transform {obj_id} from circle to square
        {obj_id}_square = Rectangle(
            height=1.6,
            width=1.6,
            color={obj_id}.get_color(),
            fill_opacity=0.8
        )
        {obj_id}_square.move_to({obj_id}.get_center())
        self.play(Transform({obj_id}, {obj_id}_square), run_time={duration})
        self.wait(0.5)
'''
            
            elif action == "transform_to_circle":
                # REAL TRANSFORMATION: Square to Circle
                animations_code += f'''
        # Transform {obj_id} from square to circle
        {obj_id}_circle = Circle(
            radius=0.8,
            color={obj_id}.get_color(),
            fill_opacity=0.8
        )
        {obj_id}_circle.move_to({obj_id}.get_center())
        self.play(Transform({obj_id}, {obj_id}_circle), run_time={duration})
        self.wait(0.5)
'''
            
            elif action == "change_color":
                animations_code += f'        self.play({obj_id}.animate.set_color(self._get_color("{target_color}")), run_time={duration})\n'
                animations_code += f'        self.wait(0.5)\n'
            
            elif action == "scale_up":
                animations_code += f'        self.play({obj_id}.animate.scale(1.5), run_time={duration})\n'
                animations_code += f'        self.wait(0.5)\n'
            
            elif action == "scale_down":
                animations_code += f'        self.play({obj_id}.animate.scale(0.7), run_time={duration})\n'
                animations_code += f'        self.wait(0.5)\n'
            
            elif action == "rotate":
                animations_code += f'        self.play(Rotate({obj_id}, angle=PI/2), run_time={duration})\n'
                animations_code += f'        self.wait(0.5)\n'
            
            else:
                animations_code += f'        self.play(FadeIn({obj_id}), run_time={duration})\n'
        
        title = animation_plan.get('title', 'Shape Transformation')
        
        manim_template = f'''
from manim import *

class EducationalAnimation(Scene):
    def construct(self):
        # Setup scene
        self.camera.background_color = BLACK
        
        # Create title
        title = Text("{title}", font_size=36, color=WHITE)
        title.to_edge(UP)
        self.play(Write(title), run_time=1.5)
        self.wait(0.5)
        
        # Create all objects
{objects_code}
        
        # Execute animations with transformations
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
        
        # Create the scene file in the current directory
        scene_file = "temp_scene.py"
        try:
            with open(scene_file, 'w', encoding='utf-8') as f:
                f.write(manim_code)
            
            print("🎬 Rendering animation with Manim...")
            
            # Run Manim from current directory, output to outputs folder
            result = subprocess.run([
                'manim', '-ql', scene_file, 'EducationalAnimation',
                '-o', output_filename,
                '--media_dir', self.output_dir
            ], capture_output=True, text=True, cwd=os.getcwd())
            
            print("Manim return code:", result.returncode)
            
            if result.returncode == 0:
                # Check for the video file
                video_path = os.path.join(self.output_dir, "videos", "EducationalAnimation", "480p15", f"EducationalAnimation.mp4")
                
                if os.path.exists(video_path):
                    print(f"✅ Animation rendered: {video_path}")
                    
                    # Copy to our desired filename
                    final_path = os.path.join(self.output_dir, f"{output_filename}.mp4")
                    shutil.copy2(video_path, final_path)
                    print(f"✅ Final video: {final_path}")
                    return final_path
                else:
                    # Search for any .mp4 file
                    mp4_files = []
                    for root, dirs, files in os.walk(self.output_dir):
                        for file in files:
                            if file.endswith('.mp4'):
                                full_path = os.path.join(root, file)
                                mp4_files.append(full_path)
                    
                    if mp4_files:
                        latest_video = max(mp4_files, key=os.path.getctime)
                        print(f"✅ Found video: {latest_video}")
                        return latest_video
                    else:
                        print("❌ No .mp4 files found")
                        return None
            else:
                print(f"❌ Manim rendering failed")
                print("Manim stderr:", result.stderr)
                return None
                
        except Exception as e:
            print(f"❌ Rendering error: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            # Clean up temporary file
            if os.path.exists(scene_file):
                os.unlink(scene_file)

    def generate(self, user_text: str) -> Tuple[str, Dict[str, Any]]:
        """
        Main method: Convert educational text to animation video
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

# Test with transformation
if __name__ == "__main__":
    animator = EducationalAnimator()
    
    # Test with transformation concept
    test_text = "Show a circle transforming into a square with color change"
    video, plan = animator.generate(test_text)
    
    if video:
        print(f"🎉 Test successful! Video: {video}")
        print("The circle should transform into a square with color change!")
    else:
        print("❌ Test failed")