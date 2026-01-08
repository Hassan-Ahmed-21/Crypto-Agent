import streamlit as st
import sys
import os

# Ensure src is in path to allow imports
# This allows running 'streamlit run src/streamlit_app.py' from the project root
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.processor import AgentProcessor

def initialize_session_state():
    """Initialize session state variables if they don't exist."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "agent" not in st.session_state:
        # Initialize the agent once and keep it in session state
        # This preserves the agent's memory (ConversationMemory) across reruns
        st.session_state.agent = AgentProcessor(kb_path="data/kb.json")

def main():
    st.set_page_config(page_title="Crypto Agent", page_icon="🪙", layout="wide")
    
    initialize_session_state()

    # Sidebar
    with st.sidebar:
        st.title("🪙 Crypto Agent")
        st.markdown(
            "I can answer questions about cryptocurrency prices, metadata, consensus mechanisms, and more."
        )
        st.markdown("### supported Commands")
        st.markdown("- `Price of [Symbol]`")
        st.markdown("- `What is [Symbol]?`")
        st.markdown("- `Consensus of [Symbol]`")
        st.markdown("- `Market cap of [Symbol]`")
        
        st.divider()
        
        if st.button("Reset Conversation", type="primary"):
            st.session_state.messages = []
            st.session_state.agent = AgentProcessor(kb_path="data/kb.json")
            st.rerun()

    # Main Chat Interface
    st.title("Crypto Agent Interaction")

    # Display chat messages from history on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Accept user input
    if prompt := st.chat_input("Ask about a cryptocurrency..."):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        # Display user message in chat message container
        with st.chat_message("user"):
            st.markdown(prompt)

        # Display assistant response in chat message container
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Process query through the agent
                    result = st.session_state.agent.process_query(prompt)
                    
                    # The process_query returns a dict with 'response', 'source', 'confidence'
                    # The 'response' key currently contains the full text including Source/Confidence lines.
                    # We might want to strip those for the main display if we show them separately.
                    
                    full_response = result["response"]
                    source = result.get("source", "Unknown")
                    confidence = result.get("confidence", 0.0)
                    
                    # Heuristic to clean up the main text if it duplicates the metadata
                    # Our agent adds "\nSource: ...\nConfidence: ..." at the end.
                    # Let's clean it for better UI presentation.
                    clean_response = full_response.split("\nSource:")[0].strip()
                    
                    st.markdown(clean_response)
                    
                    # Display Metadata subtly
                    col1, col2 = st.columns(2)
                    with col1:
                        st.caption(f"**Source:** {source}")
                    with col2:
                        st.caption(f"**Confidence:** {confidence}")
                    
                    # Add assistant response to chat history (store full response for consistency)
                    st.session_state.messages.append({"role": "assistant", "content": full_response})
                    
                except Exception as e:
                    error_msg = f"An error occurred: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

if __name__ == "__main__":
    main()
