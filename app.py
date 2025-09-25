import streamlit as st
import os
from document_processor import DocumentProcessor
from vector_store import VectorStore
from rag_pipeline import RAGPipeline
from intent_classifier import IntentClassifier
import json

# Page configuration
st.set_page_config(
    page_title="RAG Chatbot - NEC & Wattmonk Assistant",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "rag_pipeline" not in st.session_state:
    st.session_state.rag_pipeline = None
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "documents_processed" not in st.session_state:
    st.session_state.documents_processed = False

def initialize_system():
    """Initialize the RAG system with pre-loaded documents"""
    try:
        with st.spinner("Initializing RAG system..."):
            # Initialize components
            doc_processor = DocumentProcessor()
            vector_store = VectorStore()
            intent_classifier = IntentClassifier()
            
            # Process NEC document
            nec_path = "knowledge_base/nec_code.pdf"
            if os.path.exists(nec_path):
                st.info("Processing NEC Code document...")
                nec_chunks = doc_processor.process_pdf(nec_path, source_type="NEC")
                if nec_chunks:
                    vector_store.add_documents(nec_chunks)
                    st.success(f"Processed {len(nec_chunks)} NEC chunks")
            
            # Process Wattmonk document
            wattmonk_path = "knowledge_base/wattmonk_info.txt"
            if os.path.exists(wattmonk_path):
                st.info("Processing Wattmonk document...")
                wattmonk_chunks = doc_processor.process_text_file(wattmonk_path, source_type="Wattmonk")
                if wattmonk_chunks:
                    vector_store.add_documents(wattmonk_chunks)
                    st.success(f"Processed {len(wattmonk_chunks)} Wattmonk chunks")
            
            # Initialize RAG pipeline
            rag_pipeline = RAGPipeline(vector_store, intent_classifier)
            
            st.session_state.rag_pipeline = rag_pipeline
            st.session_state.vector_store = vector_store
            st.session_state.documents_processed = True
            
            st.success("RAG system initialized successfully!")
            
    except Exception as e:
        st.error(f"Failed to initialize system: {str(e)}")
        return False
    
    return True

def main():
    st.title("⚡ RAG Chatbot - NEC & Wattmonk Assistant")
    st.markdown("Ask questions about NEC electrical codes, Wattmonk services, or general topics!")
    
    # Sidebar
    with st.sidebar:
        st.header("System Information")
        
        # API Key input
        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            value=os.getenv("GEMINI_API_KEY", ""),
            help="Enter your Google Gemini API key"
        )
        
        if api_key:
            os.environ["GEMINI_API_KEY"] = api_key
        
        # System initialization
        if not st.session_state.documents_processed:
            if st.button("Initialize System", type="primary"):
                if not api_key:
                    st.error("Please provide a Gemini API key first")
                else:
                    initialize_system()
        else:
            st.success("✅ System Ready")
            
            # Document upload section
            st.header("Upload Additional Documents")
            uploaded_file = st.file_uploader(
                "Upload PDF or text file",
                type=['pdf', 'txt'],
                help="Upload additional documents to expand the knowledge base"
            )
            
            if uploaded_file is not None:
                if st.button("Process Uploaded Document"):
                    process_uploaded_document(uploaded_file)
        
        # Statistics
        if st.session_state.vector_store:
            st.header("Knowledge Base Stats")
            stats = st.session_state.vector_store.get_stats()
            st.metric("Total Documents", stats.get("total_chunks", 0))
            st.metric("NEC Chunks", stats.get("nec_chunks", 0))
            st.metric("Wattmonk Chunks", stats.get("wattmonk_chunks", 0))
        
        # Clear conversation
        if st.button("Clear Conversation"):
            st.session_state.messages = []
            st.rerun()
    
    # Main chat interface
    if st.session_state.documents_processed and st.session_state.rag_pipeline:
        # Display chat messages
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
                if "source" in message and message["source"]:
                    st.caption(f"Source: {message['source']}")
        
        # Chat input
        if prompt := st.chat_input("Ask me about NEC codes, Wattmonk services, or anything else..."):
            # Add user message
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Generate response
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        response = st.session_state.rag_pipeline.generate_response(
                            prompt, 
                            st.session_state.messages[:-1]  # Chat history excluding current message
                        )
                        
                        st.markdown(response["answer"])
                        
                        # Show source attribution
                        if response.get("source"):
                            st.caption(f"Source: {response['source']}")
                        
                        # Show confidence if available
                        if response.get("confidence"):
                            st.caption(f"Confidence: {response['confidence']:.2f}")
                        
                        # Add assistant message
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": response["answer"],
                            "source": response.get("source", ""),
                            "confidence": response.get("confidence", 0)
                        })
                        
                    except Exception as e:
                        error_msg = f"Sorry, I encountered an error: {str(e)}"
                        st.error(error_msg)
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": error_msg
                        })
    
    else:
        # Welcome message
        st.info("👋 Welcome! Please initialize the system using the sidebar to start chatting.")
        
        # Show example queries
        st.header("Example Queries")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader("NEC Questions")
            st.markdown("""
            - What are the grounding requirements for electrical panels?
            - Explain NEC 250.4 requirements
            - What is the minimum wire gauge for 20 amp circuits?
            """)
        
        with col2:
            st.subheader("Wattmonk Questions")
            st.markdown("""
            - What services does Wattmonk offer?
            - How fast is the permit plan turnaround?
            - What is Zippy tool?
            """)
        
        with col3:
            st.subheader("General Questions")
            st.markdown("""
            - How do solar panels work?
            - What is the difference between AC and DC?
            - Explain electrical safety best practices
            """)

def process_uploaded_document(uploaded_file):
    """Process an uploaded document and add to vector store"""
    try:
        doc_processor = DocumentProcessor()
        
        if uploaded_file.type == "application/pdf":
            # Save temporarily and process
            with open(f"temp_{uploaded_file.name}", "wb") as f:
                f.write(uploaded_file.read())
            
            chunks = doc_processor.process_pdf(f"temp_{uploaded_file.name}", source_type="Uploaded")
            os.remove(f"temp_{uploaded_file.name}")
            
        else:  # text file
            content = uploaded_file.read().decode("utf-8")
            with open(f"temp_{uploaded_file.name}", "w", encoding="utf-8") as f:
                f.write(content)
            
            chunks = doc_processor.process_text_file(f"temp_{uploaded_file.name}", source_type="Uploaded")
            os.remove(f"temp_{uploaded_file.name}")
        
        if chunks:
            st.session_state.vector_store.add_documents(chunks)
            st.success(f"Successfully processed {len(chunks)} chunks from {uploaded_file.name}")
        else:
            st.warning("No content could be extracted from the uploaded file")
            
    except Exception as e:
        st.error(f"Error processing uploaded file: {str(e)}")

if __name__ == "__main__":
    main()
