# ==============================================================================
# 0. REQUIRED LIBRARIES & DEPENDENCIES
# ==============================================================================
# Core web framework for session state management and UI notifications
import streamlit as st


# ==============================================================================
# 1. SESSION STATE INITIALIZATION
# ==============================================================================
# Initialize required Streamlit session state keys to prevent KeyError exceptions
def init_state():
    """
    Initializes the Session State variables if they do not exist.
    This ensures the app has a stable memory structure across re-runs.
    """
    # Initialize chat history list
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    # Initialize LLM object placeholder
    if "llm" not in st.session_state:
        st.session_state.llm = None
    
    # Initialize SQL database toolkit placeholder
    if "toolkit" not in st.session_state:
        st.session_state.toolkit = None

    # Initialize persistent conversation summary memory placeholder
    if "agent_memory" not in st.session_state:
        st.session_state.agent_memory = None


# ==============================================================================
# 2. STATE RESET & CALLBACK HANDLERS
# ==============================================================================
# Perform a hard reset on all session components when the API key is modified
def change_on_api_key():
    """
    Triggered when the user modifies the API Key.
    Performs a 'Hard Reset' to ensure the new key is used for future connections.
    """
    # Clear chat history to avoid context mismatch
    st.session_state.messages = []
    
    # Reset LLM, database toolkit, and agent memory to force re-initialization
    st.session_state.llm = None
    st.session_state.toolkit = None
    st.session_state.agent_memory = None
    
    # Remove active agent executor from memory so it rebuilds with the new key
    st.session_state.pop("agent_executor", None)
    
    st.toast("API Key updated! System reset.", icon="🔄")


# Perform a full system reset by wiping UI history, memory, toolkit, and agent
def reset_state():
    """
    Triggered by the 'Full System Reset' button.
    Performs a 'Hard Reset': Wipes the Chat UI, destroys the Agent's Memory, 
    and kills the Database Connection. 
    Use this to start completely fresh (Tabula Rasa).
    """
    # Clear displayed chat history
    st.session_state.messages = []
    
    # Reset LLM, database toolkit, and persistent memory
    st.session_state.llm = None
    st.session_state.toolkit = None
    st.session_state.agent_memory = None 
    
    # Remove active agent executor from memory
    st.session_state.pop("agent_executor", None)
    
    st.toast("System fully reset. Memory wiped!", icon="🔄")


# Perform a visual-only reset while preserving the underlying agent memory
def reset_chat_display():
    """
    Triggered by the 'Clear Screen Only' button.
    Performs a 'Visual Reset': Removes chat messages from the screen ONLY.
    CRITICAL: The Agent's memory is PRESERVED, so the AI still remembers 
    what you discussed previously.
    """
    # Clear UI message history without modifying agent_memory
    st.session_state.messages = []
    
    st.toast("Screen cleared! Memory retained.", icon="🧹")


# Invalidate the active agent executor to apply a new language prompt while retaining memory
def change_on_lan():
    """
    Triggered when the user modifies the 'Language' selection in the sidebar.
    This performs a specific reset to ensure the new language preference is 
    injected into the Agent's system prompt.
    """
    # Remove active agent executor so it rebuilds with the updated language prompt
    st.session_state.pop("agent_executor", None)
    
    st.toast("Language preference updated! Reconfiguring AI Agent...", icon="🌐")
