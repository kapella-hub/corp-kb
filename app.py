#!/usr/bin/env python3
"""
Streamlit UI for corporate knowledge base search.
"""
import streamlit as st
import requests
from typing import List, Dict

# Config
API_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Corporate Knowledge Base",
    page_icon="🔍",
    layout="wide"
)

# Title
st.title("🔍 Corporate Knowledge Base")
st.markdown("Search across all company documents with semantic search")

# Sidebar
with st.sidebar:
    st.header("Settings")
    top_k = st.slider("Number of results", min_value=1, max_value=20, value=5)
    source_filter = st.text_input("Filter by source (optional)", "")
    
    # Stats
    try:
        stats = requests.get(f"{API_URL}/stats").json()
        st.metric("Total Documents", stats.get("total_documents", 0))
    except:
        st.warning("⚠️ API not reachable")

# Search box
query = st.text_input("Search:", placeholder="e.g., What is our vacation policy?", label_visibility="collapsed")

if query:
    with st.spinner("Searching..."):
        try:
            # Query API
            params = {"q": query, "top_k": top_k}
            if source_filter:
                params["source_filter"] = source_filter
            
            response = requests.get(f"{API_URL}/search", params=params)
            data = response.json()
            
            results = data.get("results", [])
            
            if results:
                st.success(f"Found {len(results)} results")
                
                # Display results
                for i, result in enumerate(results, 1):
                    with st.container():
                        col1, col2 = st.columns([4, 1])
                        
                        with col1:
                            st.markdown(f"### {i}. {result['source']}")
                            st.write(result['text'])
                        
                        with col2:
                            score_pct = int(result['score'] * 100)
                            st.metric("Relevance", f"{score_pct}%")
                        
                        st.divider()
            else:
                st.info("No results found. Try a different query.")
        
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to API. Make sure `api.py` is running on port 8000.")
        except Exception as e:
            st.error(f"❌ Error: {e}")

# Footer
st.markdown("---")
st.caption("💡 Tip: Use natural language queries. The search understands context, not just keywords.")
