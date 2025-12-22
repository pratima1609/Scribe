"""
Streamlit Web Interface for Sign Language RAG Model
"""
import streamlit as st
import json
from pathlib import Path
import config
from rag_engine import get_rag_engine
from pathlib import Path

# Page configuration
st.set_page_config(
    page_title="Sign Language RAG Model",
    page_icon="🤟",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    .sign-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
        border-left: 5px solid #1f77b4;
    }
    .gloss-badge {
        background-color: #1f77b4;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        display: inline-block;
        margin: 0.3rem;
        font-weight: bold;
    }
    .success-badge {
        background-color: #28a745;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-size: 0.9rem;
    }
    .warning-badge {
        background-color: #ffc107;
        color: black;
        padding: 0.3rem 0.8rem;
        border-radius: 15px;
        font-size: 0.9rem;
    }
    .metric-card {
        background-color: #e9ecef;
        border-radius: 8px;
        padding: 1rem;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)


def initialize_rag_engine():
    """Initialize RAG engine with caching"""
    if 'rag_engine' not in st.session_state:
        with st.spinner("Initializing RAG Engine..."):
            st.session_state.rag_engine = get_rag_engine()
    return st.session_state.rag_engine


def display_sign_result(result: dict, index: int):
    """Display a single sign result"""
    with st.container():
        col1, col2 = st.columns([1, 3])
        
        with col1:
            if result.get('illustration_url'):
                media_path = result['illustration_url']
                if media_path.startswith('http'):
                    try:
                        st.image(media_path, width=200)
                    except Exception:
                        st.info(f"🖼️ {result['type'].upper()}")
                else:
                    local_path = Path(media_path)
                    if local_path.exists():
                        if local_path.suffix.lower() in {'.mp4', '.mov'}:
                            st.video(str(local_path))
                        else:
                            st.image(str(local_path), width=200)
                    else:
                        st.info(f"🖼️ {result['type'].upper()}\n\n{media_path}")
        
        with col2:
            st.markdown(f"**Gloss:** `{result['gloss']}`")
            st.markdown(f"**Language:** {result['language']}")
            st.markdown(f"**Similarity:** {result.get('similarity', 0):.2%}")
            
            if result.get('handshape'):
                st.markdown(f"**Handshape:** {result['handshape']}")
            if result.get('motion'):
                st.markdown(f"**Motion:** {result['motion']}")
            if result.get('description'):
                st.markdown(f"**Description:** {result['description']}")


def display_fallback(fallback: dict):
    """Display LLM fallback response"""
    st.markdown(f"""
    <div class="sign-card" style="border-left-color: #ffc107;">
        <h4>⚠️ {fallback['gloss']} (Not in Database)</h4>
        <p><strong>Explanation:</strong> {fallback['explanation']}</p>
    """, unsafe_allow_html=True)
    
    if fallback.get('alternatives'):
        st.markdown(f"**Suggested alternatives:** {', '.join(fallback['alternatives'])}")
    
    if fallback.get('handshape_info'):
        st.markdown(f"**Handshape info:** {fallback['handshape_info']}")
    
    st.markdown("</div>", unsafe_allow_html=True)


def main():
    # Header
    st.markdown('<div class="main-header">🤟 Sign Language RAG Model</div>', unsafe_allow_html=True)
    st.markdown("**Retrieval-Augmented Generation for Sign Language Illustrations**")
    
    # Initialize RAG engine
    rag_engine = initialize_rag_engine()
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Language selection
        language = st.selectbox(
            "Sign Language",
            config.SUPPORTED_LANGUAGES,
            index=config.SUPPORTED_LANGUAGES.index(config.DEFAULT_LANGUAGE)
        )
        
        # Top-K results
        top_k = st.slider("Results per gloss", 1, 5, config.TOP_K_RESULTS)
        
        # Similarity threshold
        similarity_threshold = st.slider(
            "Similarity threshold",
            0.0, 1.0, config.SIMILARITY_THRESHOLD,
            help="Minimum similarity score to consider a match"
        )
        
        st.divider()
        
        # Database stats
        st.header("📊 Database Stats")
        stats = rag_engine.get_database_stats()
        
        st.metric("Total Signs", stats['total_signs'])
        
        if stats['languages']:
            st.write("**By Language:**")
            for lang, count in stats['languages'].items():
                st.write(f"- {lang}: {count} signs")
        
        st.divider()
        
        # Add sign section
        with st.expander("➕ Add New Sign"):
            st.subheader("Add Sign to Database")
            
            new_gloss = st.text_input("Gloss (e.g., THANK-YOU)")
            new_illustration = st.text_input("Illustration URL")
            new_language = st.selectbox("Language", config.SUPPORTED_LANGUAGES, key="new_lang")
            new_type = st.selectbox("Type", ["image", "gif", "video", "svg"])
            new_handshape = st.text_input("Handshape (optional)")
            new_motion = st.text_input("Motion (optional)")
            new_description = st.text_area("Description (optional)")
            
            if st.button("Add Sign"):
                if new_gloss and new_illustration:
                    sign_data = {
                        'gloss': new_gloss.upper(),
                        'illustration_url': new_illustration,
                        'language': new_language,
                        'type': new_type,
                        'handshape': new_handshape,
                        'motion': new_motion,
                        'description': new_description
                    }
                    try:
                        sign_id = rag_engine.add_sign_to_database(sign_data)
                        st.success(f"✅ Added sign: {sign_id}")
                    except Exception as e:
                        st.error(f"Error adding sign: {e}")
                else:
                    st.warning("Please fill in Gloss and Illustration URL")
    
    # Main content
    tab1, tab2, tab3 = st.tabs(["🔍 Search Signs", "📚 Browse Database", "ℹ️ About"])
    
    with tab1:
        st.markdown('<div class="sub-header">Search for Sign Language Illustrations</div>', unsafe_allow_html=True)
        
        # Search input
        col1, col2 = st.columns([4, 1])
        with col1:
            user_input = st.text_input(
                "Enter text:",
                placeholder="e.g., Thank you to all",
                label_visibility="collapsed"
            )
        with col2:
            search_button = st.button("🔍 Search", type="primary", use_container_width=True)
        
        # Example queries
        st.markdown("**Examples:** *Thank you to all* • *Hello how are you* • *I love you*")
        
        if search_button and user_input:
            # Update config with sidebar values
            config.SIMILARITY_THRESHOLD = similarity_threshold
            
            # Perform search
            with st.spinner("Searching..."):
                results = rag_engine.retrieve_signs(user_input, language, top_k)
            
            # Display gloss conversion
            st.markdown('<div class="sub-header">📝 Gloss Conversion</div>', unsafe_allow_html=True)
            st.markdown(f"**Input:** {results['input_text']}")
            
            gloss_html = "**Glosses:** "
            for gloss in results['glosses']:
                gloss_html += f'<span class="gloss-badge">{gloss}</span>'
            st.markdown(gloss_html, unsafe_allow_html=True)
            
            # Display metrics
            st.markdown('<div class="sub-header">📊 Results Summary</div>', unsafe_allow_html=True)
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Glosses", results['total_glosses'])
            with col2:
                st.metric("✅ Found", results['found_count'])
            with col3:
                st.metric("⚠️ Missing", results['missing_count'])
            
            # Display found signs
            if results['found_signs']:
                st.markdown('<div class="sub-header">✅ Found Signs</div>', unsafe_allow_html=True)
                
                for i, result in enumerate(results['found_signs']):
                    with st.expander(f"🤟 {result['gloss']} (Query: {result['query_gloss']})", expanded=True):
                        display_sign_result(result, i)
            
            # Display missing signs with LLM fallback
            if results['missing_signs']:
                st.markdown('<div class="sub-header">⚠️ Signs Not Found (LLM Assistance)</div>', unsafe_allow_html=True)
                
                for fallback in results['missing_signs']:
                    display_fallback(fallback)
    
    with tab2:
        st.markdown('<div class="sub-header">📚 Browse All Signs in Database</div>', unsafe_allow_html=True)
        
        # Filters
        col1, col2 = st.columns(2)
        with col1:
            filter_language = st.selectbox("Filter by language", ["All"] + config.SUPPORTED_LANGUAGES)
        
        # Get all signs
        all_signs = rag_engine.vector_store.list_all_signs()
        
        # Apply filter
        if filter_language != "All":
            all_signs = [s for s in all_signs if s['language'] == filter_language]
        
        st.write(f"**Total signs:** {len(all_signs)}")
        
        # Display signs in a grid
        if all_signs:
            for i in range(0, len(all_signs), 2):
                cols = st.columns(2)
                for j, col in enumerate(cols):
                    if i + j < len(all_signs):
                        sign = all_signs[i + j]
                        with col:
                            with st.container():
                                st.markdown(f"### {sign['gloss']}")
                                st.markdown(f"**Language:** {sign['language']}")
                                
                                if sign['illustration_url'].startswith('http'):
                                    try:
                                        st.image(sign['illustration_url'], width=200)
                                    except:
                                        st.info(f"🖼️ {sign['type']}")
                                else:
                                    st.info(f"🖼️ {sign['type']}\n\n{sign['illustration_url']}")
                                
                                if sign.get('description'):
                                    st.markdown(f"*{sign['description']}*")
                                
                                st.divider()
        else:
            st.info("No signs in database yet. Add some using the sidebar!")
    
    with tab3:
        st.markdown('<div class="sub-header">About This System</div>', unsafe_allow_html=True)
        
        st.markdown("""
        ### 🎯 What is this?
        
        This is a **Retrieval-Augmented Generation (RAG) system** for sign language illustrations.
        It helps convert natural language text into sign language representations.
        
        ### 🔄 How it works
        
        1. **Text Input** - User enters text in natural language
        2. **Text → Gloss** - Convert text to sign language glosses (standardized notation)
        3. **Embedding** - Generate vector embeddings for each gloss
        4. **Vector Search** - Search for matching signs in the database
        5. **Display Results** - Show sign illustrations or animations
        6. **LLM Fallback** - If sign not found, use AI to explain or suggest alternatives
        
        ### 📊 Data Structure
        
        Each sign in the database contains:
        
        ```json
        {
          "gloss": "THANK-YOU",
          "language": "ISL",
          "illustration_url": "path/to/image.png",
          "type": "image",
          "handshape": "flat",
          "motion": "chin-forward",
          "description": "Express gratitude"
        }
        ```
        
        ### 🛠️ Technology Stack
        
        - **Vector Database:** ChromaDB
        - **Embeddings:** Sentence Transformers
        - **LLM Fallback:** Gemini (optional)
        - **Web Interface:** Streamlit
        
        ### 📝 Supported Languages
        
        - **ISL** - Indian Sign Language (default)
        - **ASL** - American Sign Language
        - **BSL** - British Sign Language
        
        ### 💡 Tips
        
        - Use natural language - the system will convert it to glosses automatically
        - Adjust the similarity threshold if you're getting too many/few results
        - Add new signs using the sidebar to expand the database
        - The LLM fallback provides explanations when signs aren't found
        
        ### 🚀 Getting Started
        
        1. Try the example queries in the Search tab
        2. Browse existing signs in the Browse tab
        3. Add your own signs using the sidebar
        
        ---
        
        **Note:** This is a demonstration system. For production use, you would:
        - Add more comprehensive sign databases
        - Include actual sign videos/GIFs
        - Implement user authentication
        - Add sign recording/upload features
        - Integrate with sign language learning platforms
        """)


if __name__ == "__main__":
    main()


