#!/usr/bin/env python3
"""
Streamlit UI for corporate knowledge base search.
Enhanced UI for hackathon demo.
"""
import streamlit as st
import requests
from typing import List, Dict
import time

# Config
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Corporate Knowledge Base",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .search-box {
        font-size: 1.2rem;
        padding: 1rem;
        border-radius: 10px;
    }
    .result-card {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        border-left: 4px solid #667eea;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .result-header {
        color: #667eea;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .result-text {
        color: #333;
        line-height: 1.6;
    }
    .score-badge {
        background-color: #667eea;
        color: white;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-weight: 600;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
    .footer-text {
        text-align: center;
        color: #666;
        padding: 2rem 0;
        border-top: 1px solid #e0e0e0;
        margin-top: 3rem;
    }
    .stButton>button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 5px;
        font-weight: 600;
    }
    .no-results {
        text-align: center;
        padding: 3rem;
        color: #666;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🔍 Corporate Knowledge Base</h1>
    <p style="font-size: 1.1rem; margin-top: 1rem;">
        Intelligent search powered by semantic AI
    </p>
</div>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Search Settings")
    
    top_k = st.slider(
        "Results to show",
        min_value=1,
        max_value=20,
        value=5,
        help="Number of most relevant results"
    )
    
    source_filter = st.text_input(
        "Filter by source",
        "",
        placeholder="e.g., policy.pdf",
        help="Only search in specific files"
    )
    
    st.markdown("---")
    
    # Stats with custom styling
    st.markdown("### 📊 Statistics")
    try:
        stats = requests.get(f"{API_URL}/stats", timeout=2).json()
        doc_count = stats.get("total_documents", 0)
        
        st.markdown(f"""
        <div class="metric-card">
            <h2 style="margin: 0;">{doc_count:,}</h2>
            <p style="margin: 0.5rem 0 0 0;">Document Chunks</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.success("✅ API Connected")
    except:
        st.markdown("""
        <div class="metric-card">
            <h2 style="margin: 0;">0</h2>
            <p style="margin: 0.5rem 0 0 0;">Document Chunks</p>
        </div>
        """, unsafe_allow_html=True)
        st.error("❌ API Offline")
    
    st.markdown("---")
    
    # Tips section
    with st.expander("💡 Search Tips"):
        st.markdown("""
        - Use **natural language** questions
        - Try: *"What is our vacation policy?"*
        - Or: *"How do I request remote work?"*
        - The AI understands context and meaning
        """)
    
    # About section
    with st.expander("ℹ️ About"):
        st.markdown("""
        **Technology Stack:**
        - Semantic embeddings
        - Vector similarity search
        - ChromaDB storage
        - FastAPI backend
        
        Built for rapid knowledge discovery.
        """)

# Main search area
st.markdown("### 🔎 Search Your Knowledge Base")

# Search input with custom styling
query = st.text_input(
    "What would you like to know?",
    placeholder="e.g., What is our vacation policy?",
    label_visibility="collapsed",
    key="search_input"
)

# Search execution
if query:
    with st.spinner("🔍 Searching knowledge base..."):
        try:
            # Query API
            params = {"q": query, "top_k": top_k}
            if source_filter:
                params["source_filter"] = source_filter
            
            start_time = time.time()
            response = requests.get(f"{API_URL}/search", params=params, timeout=10)
            search_time = time.time() - start_time
            
            data = response.json()
            results = data.get("results", [])
            
            if results:
                # Results header
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"### ✨ Found {len(results)} relevant results")
                with col2:
                    st.caption(f"⚡ {search_time:.2f}s")
                
                st.markdown("---")
                
                # Display results with enhanced styling
                for i, result in enumerate(results, 1):
                    # Create a nice card for each result
                    st.markdown(f"""
                    <div class="result-card">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem;">
                            <div>
                                <span style="color: #999; font-size: 0.9rem;">Result #{i}</span>
                                <h3 class="result-header" style="margin: 0.3rem 0;">
                                    📄 {result['source']}
                                </h3>
                            </div>
                            <span class="score-badge">
                                {int(result['score'] * 100)}% match
                            </span>
                        </div>
                        <div class="result-text">
                            {result['text']}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Optional: Show metadata in expander
                    with st.expander("🔧 View metadata"):
                        st.json(result['metadata'])
                
            else:
                # No results found
                st.markdown("""
                <div class="no-results">
                    <h2>🤷 No results found</h2>
                    <p>Try rephrasing your question or using different keywords.</p>
                    <p style="margin-top: 1rem; color: #999;">
                        💡 Example: "vacation policy" instead of "PTO rules"
                    </p>
                </div>
                """, unsafe_allow_html=True)
        
        except requests.exceptions.ConnectionError:
            st.error("""
            ❌ **Cannot connect to API**
            
            Please make sure the backend is running:
            ```bash
            python api.py
            ```
            """)
        except requests.exceptions.Timeout:
            st.warning("⏱️ Search timed out. Try again or refine your query.")
        except Exception as e:
            st.error(f"❌ Unexpected error: {e}")

else:
    # Empty state - show example queries
    st.markdown("""
    <div style="text-align: center; padding: 3rem 2rem; color: #666;">
        <h3 style="color: #667eea;">👋 Start by asking a question</h3>
        <p style="margin-top: 1rem;">Try these example queries:</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🏖️ Vacation Policy", use_container_width=True):
            st.session_state.search_input = "What is our vacation policy?"
            st.rerun()
    
    with col2:
        if st.button("🏠 Remote Work", use_container_width=True):
            st.session_state.search_input = "How do I request remote work?"
            st.rerun()
    
    with col3:
        if st.button("📞 HR Contact", use_container_width=True):
            st.session_state.search_input = "Who do I contact for HR questions?"
            st.rerun()

# Footer
st.markdown("""
<div class="footer-text">
    <p>🚀 Powered by semantic AI • Built for rapid knowledge discovery</p>
    <p style="font-size: 0.9rem; color: #999; margin-top: 0.5rem;">
        Made with ❤️ for hackathon demo
    </p>
</div>
""", unsafe_allow_html=True)
