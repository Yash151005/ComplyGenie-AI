"""
Main Streamlit Application for BIS Standards Recommendation Engine
Professional UI/UX with comprehensive features
"""
import streamlit as st
import json
from datetime import datetime
from typing import List
import time

from src.rag_pipeline import RAGPipeline, RecommendationResult
from src.config import RECOMMENDATIONS_COUNT
from src.utils import format_recommendation_for_display

# Page Configuration
st.set_page_config(
    page_title="ComplyGenie AI - BIS Standards Recommender",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for Professional UI
st.markdown(
    """
    <style>
    /* Main theme colors */
    :root {
        --primary-color: #0066cc;
        --secondary-color: #00a3e0;
        --success-color: #28a745;
        --warning-color: #ffc107;
        --danger-color: #dc3545;
    }

    /* Header styling */
    .header-container {
        background: linear-gradient(135deg, #0066cc 0%, #00a3e0 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        margin-bottom: 2rem;
    }

    .header-title {
        font-size: 2.5rem;
        font-weight: bold;
        margin: 0;
    }

    .header-subtitle {
        font-size: 1.1rem;
        opacity: 0.9;
        margin-top: 0.5rem;
    }

    /* Card styling */
    .card {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 4px solid #0066cc;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }

    .card.success {
        border-left-color: #28a745;
    }

    .card.warning {
        border-left-color: #ffc107;
    }

    /* Recommendation styling */
    .recommendation-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #e9ecef;
        margin-bottom: 1rem;
        transition: all 0.3s ease;
    }

    .recommendation-card:hover {
        box-shadow: 0 4px 8px rgba(0,102,204,0.15);
        border-color: #0066cc;
    }

    .standard-code {
        font-size: 1.4rem;
        font-weight: bold;
        color: #0066cc;
        margin-bottom: 0.5rem;
    }

    .standard-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #333;
        margin-bottom: 0.75rem;
    }

    .confidence-badge {
        display: inline-block;
        padding: 0.4rem 0.8rem;
        border-radius: 20px;
        font-size: 0.9rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }

    .confidence-high {
        background: #d4edda;
        color: #155724;
    }

    .confidence-medium {
        background: #fff3cd;
        color: #856404;
    }

    .confidence-low {
        background: #f8d7da;
        color: #721c24;
    }

    .rationale {
        font-size: 0.95rem;
        color: #555;
        line-height: 1.6;
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 6px;
    }

    /* Input styling */
    .input-section {
        background: #f8f9fa;
        padding: 2rem;
        border-radius: 8px;
        margin-bottom: 2rem;
    }

    /* Metrics styling */
    .metric-box {
        background: linear-gradient(135deg, #f8f9fa 0%, #ffffff 100%);
        padding: 1.5rem;
        border-radius: 8px;
        text-align: center;
        border: 1px solid #e9ecef;
    }

    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #0066cc;
    }

    .metric-label {
        font-size: 0.9rem;
        color: #666;
        margin-top: 0.5rem;
    }

    /* Button styling */
    .stButton>button {
        background: linear-gradient(135deg, #0066cc 0%, #00a3e0 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 6px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.3s ease;
        width: 100%;
    }

    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,102,204,0.3);
    }

    /* Loading animation */
    .loading {
        text-align: center;
        font-size: 1.2rem;
        color: #0066cc;
        font-weight: 600;
    }

    /* Alert styling */
    .alert {
        padding: 1rem;
        border-radius: 6px;
        margin-bottom: 1rem;
    }

    .alert-info {
        background: #e7f3ff;
        border-left: 4px solid #0066cc;
        color: #004085;
    }

    .alert-success {
        background: #d4edda;
        border-left: 4px solid #28a745;
        color: #155724;
    }

    .alert-warning {
        background: #fff3cd;
        border-left: 4px solid #ffc107;
        color: #856404;
    }

    /* Sidebar styling */
    .sidebar-section {
        margin-bottom: 2rem;
    }

    .sidebar-title {
        font-weight: bold;
        color: #0066cc;
        margin-bottom: 1rem;
        font-size: 1.1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize session state
if "pipeline" not in st.session_state:
    st.session_state.pipeline = None
if "sample_documents" not in st.session_state:
    st.session_state.sample_documents = {}
if "history" not in st.session_state:
    st.session_state.history = []


def load_sample_data():
    """Load sample BIS standards data"""
    sample_data = {
        "is_3956": """IS 3956:2021 - BUREAU OF INDIAN STANDARDS
        Specification for Portland Cement
        
        This standard covers the specification for Portland cement used in concrete and mortar.
        Key requirements: Fineness, strength development, chemical composition.
        Applicable to: All cement manufacturing and usage in India.""",
        
        "is_456": """IS 456:2000 - CODE OF PRACTICE FOR PLAIN AND REINFORCED CONCRETE
        
        This is the main code for design and construction of concrete structures.
        Covers: Design principles, material specifications, construction practices.
        Mandatory for: All structural concrete design in India.""",
        
        "is_383": """IS 383:2016 - SPECIFICATION FOR COARSE AND FINE AGGREGATES FROM NATURAL SOURCES FOR CONCRETE
        
        Specification for aggregates used in concrete production.
        Requirements: Grading, cleanliness, strength properties.
        Applications: All concrete construction.""",
        
        "is_1199": """IS 1199:1959 - CODE OF PRACTICE FOR SELECTION, INSTALLATION AND MAINTENANCE OF BUILDING HARDWARE
        
        Guidelines for building hardware selection and installation.
        Covers: Doors, windows, locks, hinges specifications.""",
        
        "is_875": """IS 875:2015 - CODE OF PRACTICE FOR DESIGN LOADS (OTHER THAN EARTHQUAKE) FOR BUILDINGS AND STRUCTURES
        
        Design loads specification for building design.
        Includes: Dead load, live load, wind load, snow load provisions.""",
    }
    return sample_data


def initialize_pipeline():
    """Initialize RAG pipeline with sample data"""
    if st.session_state.pipeline is None:
        with st.spinner("🔄 Initializing RAG Pipeline..."):
            st.session_state.sample_documents = load_sample_data()
            st.session_state.pipeline = RAGPipeline()
            st.session_state.pipeline.initialize(st.session_state.sample_documents)
        st.success("✅ Pipeline initialized successfully!")


def display_recommendation(index: int, rec: RecommendationResult):
    """Display a single recommendation card"""
    confidence_pct = rec.confidence * 100
    
    if confidence_pct >= 75:
        confidence_class = "confidence-high"
        confidence_label = "High Confidence"
    elif confidence_pct >= 50:
        confidence_class = "confidence-medium"
        confidence_label = "Medium Confidence"
    else:
        confidence_class = "confidence-low"
        confidence_label = "Low Confidence"

    html = f"""
    <div class="recommendation-card">
        <div class="standard-code">#{index+1} {rec.standard_code}</div>
        <div class="standard-title">{rec.standard_title}</div>
        <div class="confidence-badge {confidence_class}">{confidence_label}: {confidence_pct:.1f}%</div>
        <div class="rationale"><strong>Rationale:</strong><br/>{rec.rationale}</div>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def display_header():
    """Display professional header"""
    header_html = """
    <div class="header-container">
        <div class="header-title">🏢 ComplyGenie AI</div>
        <div class="header-subtitle">BIS Standards Recommendation Engine</div>
        <div style="margin-top: 1rem; font-size: 0.95rem;">
            Accelerating MSE Compliance • Automating BIS Standard Discovery
        </div>
    </div>
    """
    st.markdown(header_html, unsafe_allow_html=True)


def display_sidebar():
    """Display sidebar with information and controls"""
    with st.sidebar:
        st.markdown("### 📋 About This Project")
        st.info(
            """
            **ComplyGenie AI** is a RAG-based recommendation engine that helps 
            Micro and Small Enterprises (MSEs) identify relevant BIS standards 
            for their products in seconds.
            
            **Key Features:**
            - Instant BIS standard recommendations
            - Confidence-based ranking
            - Building materials focused
            - Sub-second response times
            """
        )

        st.markdown("### ⚙️ Configuration")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Top-K Results", RECOMMENDATIONS_COUNT)
        with col2:
            st.metric("Retrieval Docs", 5)

        st.markdown("### 📊 Statistics")
        if st.session_state.history:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Queries", len(st.session_state.history))
            with col2:
                avg_latency = sum(h["latency"] for h in st.session_state.history) / len(st.session_state.history)
                st.metric("Avg Latency", f"{avg_latency:.2f}s")
            with col3:
                avg_confidence = sum(h["avg_confidence"] for h in st.session_state.history) / len(st.session_state.history) * 100
                st.metric("Avg Confidence", f"{avg_confidence:.1f}%")

        st.markdown("### 🎯 Quick Tips")
        st.markdown(
            """
            1. **Be Specific**: Describe your product in detail
            2. **Include Context**: Mention product type and usage
            3. **Check Rationale**: Review why standards were recommended
            4. **Verify Results**: Always cross-check with official sources
            """
        )


def main():
    """Main application"""
    display_header()
    display_sidebar()

    # Initialize pipeline
    initialize_pipeline()

    # Main content
    st.markdown("---")

    # Input Section
    st.markdown("### 🔍 Enter Product Description")
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        user_query = st.text_area(
            label="Product Description",
            placeholder="Example: I manufacture Portland cement for concrete construction. What BIS standards should I follow?",
            height=100,
            label_visibility="collapsed"
        )
    
    with col2:
        st.write("")
        st.write("")
        search_button = st.button("🚀 Get Recommendations", use_container_width=True)

    # Process query
    if search_button and user_query:
        with st.spinner("⏳ Processing your query through RAG pipeline..."):
            try:
                start_time = time.time()
                recommendations, latency = st.session_state.pipeline.process_query(
                    user_query, 
                    top_k=RECOMMENDATIONS_COUNT
                )
                end_time = time.time()

                # Store in history
                if recommendations:
                    avg_confidence = sum(r.confidence for r in recommendations) / len(recommendations)
                    st.session_state.history.append({
                        "query": user_query,
                        "latency": latency,
                        "avg_confidence": avg_confidence,
                        "timestamp": datetime.now().isoformat()
                    })

                # Display results
                st.markdown("---")
                st.markdown("### 📋 Recommended BIS Standards")

                if recommendations:
                    # Metrics row
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.markdown(
                            f"""
                            <div class="metric-box">
                                <div class="metric-value">{len(recommendations)}</div>
                                <div class="metric-label">Standards Found</div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                    with col2:
                        avg_conf = (sum(r.confidence for r in recommendations) / len(recommendations)) * 100
                        st.markdown(
                            f"""
                            <div class="metric-box">
                                <div class="metric-value">{avg_conf:.1f}%</div>
                                <div class="metric-label">Avg Confidence</div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )
                    with col3:
                        st.markdown(
                            f"""
                            <div class="metric-box">
                                <div class="metric-value">{latency:.2f}s</div>
                                <div class="metric-label">Response Time</div>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    st.markdown("---")

                    # Display recommendations
                    for idx, rec in enumerate(recommendations):
                        display_recommendation(idx, rec)

                    # Export results
                    st.markdown("---")
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        export_data = {
                            "query": user_query,
                            "timestamp": datetime.now().isoformat(),
                            "recommendations": [
                                {
                                    "standard_code": r.standard_code,
                                    "title": r.standard_title,
                                    "confidence": r.confidence,
                                    "rationale": r.rationale
                                }
                                for r in recommendations
                            ],
                            "latency_seconds": latency
                        }
                        
                        st.download_button(
                            label="📥 Download Results (JSON)",
                            data=json.dumps(export_data, indent=2, ensure_ascii=False),
                            file_name=f"bis_recommendations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )

                    with col2:
                        csv_data = "Standard Code,Title,Confidence,Rationale\n"
                        for r in recommendations:
                            csv_data += f'"{r.standard_code}","{r.standard_title}",{r.confidence:.2f},"{r.rationale}"\n'
                        
                        st.download_button(
                            label="📊 Download as CSV",
                            data=csv_data,
                            file_name=f"bis_recommendations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv"
                        )

                else:
                    st.warning("⚠️ No standards found matching your query. Please try with different keywords.")

            except Exception as e:
                st.error(f"❌ Error processing query: {str(e)}")

    # Historical queries section
    if st.session_state.history:
        st.markdown("---")
        st.markdown("### 📜 Query History")
        
        if st.checkbox("Show history", value=False):
            for i, hist in enumerate(reversed(st.session_state.history[-5:])):  # Last 5
                with st.expander(f"Query {len(st.session_state.history) - i}: {hist['query'][:50]}..."):
                    st.write(f"**Query**: {hist['query']}")
                    st.write(f"**Time**: {hist['timestamp']}")
                    st.write(f"**Latency**: {hist['latency']:.2f}s")
                    st.write(f"**Avg Confidence**: {hist['avg_confidence']*100:.1f}%")


if __name__ == "__main__":
    main()
