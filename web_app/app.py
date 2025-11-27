# web_app/app.py
import streamlit as st
import os
import sys
import time

# Add src to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.animator import EducationalAnimator
from src.utils import save_animation_plan

def initialize_session_state():
    """Initialize session state variables"""
    if 'animator' not in st.session_state:
        st.session_state.animator = EducationalAnimator()
    if 'generated_video' not in st.session_state:
        st.session_state.generated_video = None
    if 'animation_plan' not in st.session_state:
        st.session_state.animation_plan = None

def main():
    # Page configuration
    st.set_page_config(
        page_title="Educational Animation Generator",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.title("🎓 Educational Animation Generator")
    st.markdown("""
    Transform **any educational concept** into engaging animated videos using AI!
    
    Simply describe what you want to teach, and we'll create a professional animation for you.
    """)
    
    # Sidebar with examples
    with st.sidebar:
        st.header("💡 Examples")
        
        example_concepts = {
            "Mathematics": [
                "Show Pythagoras theorem with growing squares on triangle sides",
                "Visualize the area of a circle with radius growing",
                "Demonstrate quadratic equation graph"
            ],
            "Computer Science": [
                "Show bubble sort algorithm with colored bars",
                "Visualize binary search on sorted array",
                "Demonstrate stack data structure with push and pop"
            ],
            "Science": [
                "Explain photosynthesis with sun, plant and gas exchange",
                "Show solar system with planets orbiting sun",
                "Demonstrate water cycle with evaporation and condensation"
            ],
            "Physics": [
                "Show projectile motion at 45 degree angle",
                "Demonstrate simple harmonic motion with spring",
                "Visualize magnetic field lines"
            ]
        }
        
        for category, examples in example_concepts.items():
            with st.expander(category):
                for example in examples:
                    if st.button(example, key=example, use_container_width=True):
                        st.session_state.user_input = example
                        st.rerun()
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📝 Describe Your Educational Concept")
        
        # Text input
        user_input = st.text_area(
            "What do you want to animate?",
            value=st.session_state.get('user_input', 'Show Pythagoras theorem with growing squares on triangle sides'),
            height=120,
            placeholder="Examples: 'Explain photosynthesis', 'Show bubble sort algorithm', 'Demonstrate projectile motion'...",
            help="Be as descriptive as possible for better results"
        )
        
        # Advanced options
        with st.expander("⚙️ Advanced Options"):
            col_a, col_b = st.columns(2)
            with col_a:
                animation_speed = st.slider("Animation Speed", 0.5, 2.0, 1.0, 0.1)
            with col_b:
                theme = st.selectbox("Theme", ["Professional", "Colorful", "Minimal"])
    
    with col2:
        st.subheader("🎯 Quick Actions")
        
        if st.button("🚀 Generate Animation", type="primary", use_container_width=True):
            if not user_input.strip():
                st.error("Please enter a concept description")
            else:
                with st.spinner("Creating your educational animation... This may take 1-2 minutes."):
                    try:
                        # Generate animation
                        video_path, animation_plan = st.session_state.animator.generate(user_input)
                        
                        if video_path and os.path.exists(video_path):
                            st.session_state.generated_video = video_path
                            st.session_state.animation_plan = animation_plan
                            st.session_state.generation_time = time.time()
                            st.success("✅ Animation created successfully!")
                        else:
                            st.error("❌ Failed to create animation. Please try a different description.")
                            
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
        
        if st.session_state.generated_video:
            if st.button("🔄 Generate New", use_container_width=True):
                st.session_state.generated_video = None
                st.session_state.animation_plan = None
                st.rerun()
    
    # Display results
    if st.session_state.generated_video:
        st.markdown("---")
        st.subheader("🎥 Your Educational Animation")
        
        # Video display
        col_video, col_info = st.columns([2, 1])
        
        with col_video:
            st.video(st.session_state.generated_video)
            
            # Download button
            with open(st.session_state.generated_video, "rb") as f:
                st.download_button(
                    "📥 Download Video",
                    f,
                    file_name="educational_animation.mp4",
                    mime="video/mp4",
                    use_container_width=True
                )
        
        with col_info:
            st.subheader("📊 Animation Details")
            
            if st.session_state.animation_plan:
                plan = st.session_state.animation_plan
                
                st.metric("Objects Created", len(plan.get('objects', [])))
                st.metric("Animations", len(plan.get('animations', [])))
                st.metric("Title", plan.get('title', 'Unknown'))
                
                if st.button("📋 Show Animation Plan"):
                    st.json(plan)
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: gray;'>
        Built with ❤️ using Ollama, Manim, and Streamlit | 
        Works 100% offline! 🤖
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()