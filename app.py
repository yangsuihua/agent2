# -*- coding: utf-8 -*-
import streamlit as st
import json
import os
import sys
from datetime import datetime
from openai import OpenAI
import uuid

# Ensure UTF-8 encoding for stdout/stderr
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8')

# Page configuration
st.set_page_config(
    page_title="DeepSeek Chat Client",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better aesthetics
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #FF6B35;
        --secondary-color: #004E89;
        --accent-color: #F77F00;
        --bg-dark: #1A1A2E;
        --bg-light: #16213E;
    }
    
    /* Chat message styling */
    .stChatMessage {
        background: linear-gradient(135deg, rgba(255,107,53,0.05) 0%, rgba(0,78,137,0.05) 100%);
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 3px solid var(--primary-color);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    }
    
    /* Button styling */
    .stButton>button {
        background: linear-gradient(135deg, #FF6B35 0%, #F77F00 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(255,107,53,0.3);
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(255,107,53,0.4);
    }
    
    /* Input styling */
    .stTextInput>div>div>input, .stTextArea>div>div>textarea {
        background: rgba(30,30,50,0.8) !important;
        border: 1px solid rgba(255,107,53,0.3) !important;
        border-radius: 8px !important;
        color: #FFFFFF !important;
    }
    
    /* Placeholder text color */
    .stTextInput>div>div>input::placeholder, .stTextArea>div>div>textarea::placeholder {
        color: rgba(255,255,255,0.5) !important;
    }
    
    /* Focus state */
    .stTextInput>div>div>input:focus, .stTextArea>div>div>textarea:focus {
        border-color: rgba(255,107,53,0.6) !important;
        box-shadow: 0 0 0 1px rgba(255,107,53,0.3) !important;
    }
    
    /* History item styling */
    .history-item {
        padding: 0.75rem;
        margin: 0.5rem 0;
        background: rgba(255,255,255,0.05);
        border-radius: 8px;
        border-left: 3px solid var(--accent-color);
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .history-item:hover {
        background: rgba(255,107,53,0.1);
        transform: translateX(5px);
    }
    
    /* Title styling */
    h1 {
        background: linear-gradient(135deg, #FF6B35 0%, #F77F00 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'Courier New', monospace;
        font-weight: 800;
        letter-spacing: -1px;
    }
    
    h2, h3 {
        color: #FF6B35;
        font-family: 'Courier New', monospace;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)

# Constants
SESSION_FILE = "session.json"
DEFAULT_API_BASE = "https://api.deepseek.com"

# Initialize session state
if "sessions" not in st.session_state:
    st.session_state.sessions = []
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None
if "available_models" not in st.session_state:
    st.session_state.available_models = []

# File operations
def load_sessions():
    """Load sessions from JSON file"""
    if os.path.exists(SESSION_FILE):
        try:
            with open(SESSION_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            st.error(f"Error loading sessions: {e}")
            return []
    return []

def save_sessions(sessions):
    """Save sessions to JSON file"""
    try:
        with open(SESSION_FILE, 'w', encoding='utf-8') as f:
            json.dump(sessions, f, indent=2, ensure_ascii=False)
    except Exception as e:
        st.error(f"Error saving sessions: {e}")

def create_new_session():
    """Create a new chat session"""
    session_id = str(uuid.uuid4())
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_session = {
        "id": session_id,
        "title": f"Chat {timestamp}",
        "created_at": timestamp,
        "messages": [],
        "config": {
            "api_base": DEFAULT_API_BASE,
            "api_key": "",
            "system_prompt": "",
            "model": ""
        }
    }
    return new_session

def get_current_session():
    """Get the current active session"""
    if st.session_state.current_session_id:
        for session in st.session_state.sessions:
            if session["id"] == st.session_state.current_session_id:
                return session
    return None

def update_current_session(session):
    """Update the current session in the sessions list"""
    for i, s in enumerate(st.session_state.sessions):
        if s["id"] == session["id"]:
            st.session_state.sessions[i] = session
            save_sessions(st.session_state.sessions)
            break

def fetch_models(api_base, api_key):
    """Fetch available models from the API"""
    try:
        client = OpenAI(api_key=api_key, base_url=api_base)
        models = client.models.list()
        return [model.id for model in models.data]
    except Exception as e:
        st.error(f"Error fetching models: {e}")
        return []

def stream_chat_response(client, messages, model):
    """Stream chat response from the API"""
    try:
        stream = client.chat.completions.create(
            model=model,
            messages=messages,
            stream=True
        )
        for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content
    except Exception as e:
        yield f"Error: {str(e)}"

# Load sessions on startup
if not st.session_state.sessions:
    st.session_state.sessions = load_sessions()
    if not st.session_state.sessions:
        # Create initial session if none exist
        new_session = create_new_session()
        st.session_state.sessions.append(new_session)
        st.session_state.current_session_id = new_session["id"]
        save_sessions(st.session_state.sessions)
    else:
        # Set the most recent session as current
        st.session_state.current_session_id = st.session_state.sessions[-1]["id"]

# Layout: 3 columns
left_sidebar = st.sidebar
col_main = st.container()

# Right sidebar using columns
with st.container():
    main_col, right_col = st.columns([3, 1])

# LEFT SIDEBAR - History & Management
with left_sidebar:
    st.title("💬 Chat History")
    
    if st.button("➕ New Chat", use_container_width=True):
        new_session = create_new_session()
        st.session_state.sessions.append(new_session)
        st.session_state.current_session_id = new_session["id"]
        save_sessions(st.session_state.sessions)
        st.rerun()
    
    st.markdown("---")
    
    # Display history list
    st.subheader("📚 Sessions")
    for session in reversed(st.session_state.sessions):
        is_current = session["id"] == st.session_state.current_session_id
        button_label = f"{'🔵 ' if is_current else '⚪ '}{session['title']}"
        
        if st.button(button_label, key=f"session_{session['id']}", use_container_width=True):
            st.session_state.current_session_id = session["id"]
            st.rerun()

# Get current session
current_session = get_current_session()

# RIGHT SIDEBAR - Configuration
with right_col:
    st.markdown("### ⚙️ Configuration")
    
    if current_session:
        # API Settings
        st.markdown("#### 🔌 API Settings")
        api_base = st.text_input(
            "API Base URL",
            value=current_session["config"]["api_base"],
            key=f"api_base_input_{current_session['id']}"
        )
        
        api_key = st.text_input(
            "API Key",
            value=current_session["config"]["api_key"],
            type="password",
            key=f"api_key_input_{current_session['id']}"
        )
        
        # Update config when changed
        if api_base != current_session["config"]["api_base"]:
            current_session["config"]["api_base"] = api_base
            update_current_session(current_session)
        
        if api_key != current_session["config"]["api_key"]:
            current_session["config"]["api_key"] = api_key
            update_current_session(current_session)
        
        st.markdown("---")
        
        # System Prompt
        col_prompt_title, col_prompt_btn = st.columns([4, 1])
        with col_prompt_title:
            st.markdown("#### 🎭 System Prompt")
        with col_prompt_btn:
            if st.button("📝", key=f"edit_prompt_btn_{current_session['id']}", help="Open editor"):
                st.session_state[f"show_prompt_dialog_{current_session['id']}"] = True
        
        # Use a timestamp-based key to force refresh after dialog closes
        prompt_key_suffix = st.session_state.get(f"prompt_refresh_{current_session['id']}", 0)
        system_prompt = st.text_area(
            "System Prompt",
            value=current_session["config"]["system_prompt"],
            height=150,
            key=f"system_prompt_input_{current_session['id']}_{prompt_key_suffix}"
        )
        
        if system_prompt != current_session["config"]["system_prompt"]:
            current_session["config"]["system_prompt"] = system_prompt
            update_current_session(current_session)
        
        # System Prompt Dialog
        if st.session_state.get(f"show_prompt_dialog_{current_session['id']}", False):
            @st.dialog("✍️ Edit System Prompt", width="large")
            def edit_system_prompt():
                st.markdown("**Enter your system prompt below:**")
                edited_prompt = st.text_area(
                    "System Prompt",
                    value=current_session["config"]["system_prompt"],
                    height=400,
                    key=f"dialog_prompt_{current_session['id']}",
                    label_visibility="collapsed"
                )
                
                col1, col2, col3 = st.columns([1, 1, 1])
                with col2:
                    if st.button("✅ Confirm", use_container_width=True, type="primary"):
                        current_session["config"]["system_prompt"] = edited_prompt
                        update_current_session(current_session)
                        st.session_state[f"show_prompt_dialog_{current_session['id']}"] = False
                        # Increment refresh counter to force text_area to reload with new value
                        st.session_state[f"prompt_refresh_{current_session['id']}"] = prompt_key_suffix + 1
                        st.rerun()
                with col3:
                    if st.button("❌ Cancel", use_container_width=True):
                        st.session_state[f"show_prompt_dialog_{current_session['id']}"] = False
                        st.rerun()
            
            edit_system_prompt()
        
        st.markdown("---")
        
        # Model Selection
        st.markdown("#### 🤖 Model Selection")
        if st.button("🔄 Fetch Models", use_container_width=True):
            if api_key and api_base:
                with st.spinner("Fetching models..."):
                    models = fetch_models(api_base, api_key)
                    if models:
                        st.session_state.available_models = models
                        st.success(f"Found {len(models)} models!")
            else:
                st.warning("Please enter API Key and Base URL first.")
        
        if st.session_state.available_models:
            current_model = current_session["config"]["model"]
            if current_model not in st.session_state.available_models and st.session_state.available_models:
                current_model = st.session_state.available_models[0]
            
            selected_model = st.selectbox(
                "Select Model",
                options=st.session_state.available_models,
                index=st.session_state.available_models.index(current_model) if current_model in st.session_state.available_models else 0,
                key=f"model_select_{current_session['id']}"
            )
            
            if selected_model != current_session["config"]["model"]:
                current_session["config"]["model"] = selected_model
                update_current_session(current_session)
        else:
            st.info("Click 'Fetch Models' to load available models.")
        
        st.markdown("---")
        
        # Session Info
        st.markdown("#### 📊 Session Info")
        st.caption(f"**Created:** {current_session['created_at']}")
        st.caption(f"**Messages:** {len(current_session['messages'])}")
        
        # Delete session button
        if len(st.session_state.sessions) > 1:
            if st.button("🗑️ Delete Session", use_container_width=True):
                st.session_state.sessions = [s for s in st.session_state.sessions if s["id"] != current_session["id"]]
                st.session_state.current_session_id = st.session_state.sessions[-1]["id"]
                save_sessions(st.session_state.sessions)
                st.rerun()

# MAIN AREA - Chat Interface
with main_col:
    st.title("🤖 DeepSeek Chat Client")
    
    if current_session:
        # Display chat history with collapsible messages
        chat_container = st.container()
        with chat_container:
            # Group messages in pairs (user + assistant)
            i = 0
            while i < len(current_session["messages"]):
                message = current_session["messages"][i]
                
                # Check if this is a user message followed by an assistant message
                if message["role"] == "user":
                    # Create preview text for the expander
                    user_preview = message["content"][:80] + ("..." if len(message["content"]) > 80 else "")
                    
                    # Check if there's an assistant response
                    has_response = (i + 1 < len(current_session["messages"]) and 
                                  current_session["messages"][i + 1]["role"] == "assistant")
                    
                    # Determine if this is the last exchange (keep it expanded)
                    is_last_exchange = (i >= len(current_session["messages"]) - 2)
                    
                    with st.expander(f"💬 {user_preview}", expanded=is_last_exchange):
                        # Display user message
                        with st.chat_message("user"):
                            st.markdown(message["content"])
                        
                        # Display assistant response if exists
                        if has_response:
                            assistant_message = current_session["messages"][i + 1]
                            with st.chat_message("assistant"):
                                st.markdown(assistant_message["content"])
                            i += 2  # Skip both user and assistant messages
                        else:
                            i += 1
                else:
                    # Standalone assistant message (shouldn't happen normally)
                    with st.expander(f"🤖 Assistant message", expanded=True):
                        with st.chat_message("assistant"):
                            st.markdown(message["content"])
                    i += 1
        
        # Chat input with editor button
        col_input_label, col_input_btn = st.columns([10, 1])
        with col_input_btn:
            if st.button("📝", key=f"edit_message_btn_{current_session['id']}", help="Open message editor"):
                st.session_state[f"show_message_dialog_{current_session['id']}"] = True
        
        # Message Editor Dialog
        if st.session_state.get(f"show_message_dialog_{current_session['id']}", False):
            @st.dialog("✍️ Compose Message", width="large")
            def edit_message():
                st.markdown("**Enter your message below:**")
                # Get current input value
                current_input = st.session_state.get(f"user_input_{current_session['id']}", "")
                user_message = st.text_area(
                    "Message",
                    value=current_input,
                    height=400,
                    key=f"dialog_message_{current_session['id']}",
                    label_visibility="collapsed"
                )
                
                col1, col2, col3 = st.columns([1, 1, 1])
                with col2:
                    if st.button("✅ Confirm", use_container_width=True, type="primary"):
                        # Update the input field value
                        st.session_state[f"user_input_{current_session['id']}"] = user_message
                        st.session_state[f"show_message_dialog_{current_session['id']}"] = False
                        # Increment refresh counter to force input to reload
                        input_refresh = st.session_state.get(f"input_refresh_{current_session['id']}", 0)
                        st.session_state[f"input_refresh_{current_session['id']}"] = input_refresh + 1
                        st.rerun()
                with col3:
                    if st.button("❌ Cancel", use_container_width=True):
                        st.session_state[f"show_message_dialog_{current_session['id']}"] = False
                        st.rerun()
            
            edit_message()
        
        # Use text_area with send button instead of chat_input for better control
        input_refresh = st.session_state.get(f"input_refresh_{current_session['id']}", 0)
        col_text, col_send = st.columns([9, 1])
        with col_text:
            prompt = st.text_area(
                "Type your message here...",
                value=st.session_state.get(f"user_input_{current_session['id']}", ""),
                height=100,
                key=f"chat_input_{current_session['id']}_{input_refresh}",
                label_visibility="collapsed",
                placeholder="Type your message here..."
            )
        with col_send:
            send_clicked = st.button("📤\nSend", key=f"send_btn_{current_session['id']}", use_container_width=True, type="primary")
        
        # Update session state when input changes
        if prompt != st.session_state.get(f"user_input_{current_session['id']}", ""):
            st.session_state[f"user_input_{current_session['id']}"] = prompt
        
        if send_clicked and prompt.strip():
            # Validate configuration
            if not current_session["config"]["api_key"]:
                st.error("⚠️ Please enter your API Key in the configuration panel.")
            elif not current_session["config"]["model"]:
                st.error("⚠️ Please select a model in the configuration panel.")
            else:
                # Add user message
                current_session["messages"].append({
                    "role": "user",
                    "content": prompt
                })
                
                # Update title if this is the first message
                if len(current_session["messages"]) == 1:
                    current_session["title"] = prompt[:50] + ("..." if len(prompt) > 50 else "")
                
                update_current_session(current_session)
                
                # Clear input after sending
                st.session_state[f"user_input_{current_session['id']}"] = ""
                
                # Display user message
                with st.chat_message("user"):
                    st.markdown(prompt)
                
                # Prepare messages for API
                api_messages = [
                    {"role": "system", "content": current_session["config"]["system_prompt"]}
                ] + current_session["messages"]
                
                # Stream assistant response
                with st.chat_message("assistant"):
                    message_placeholder = st.empty()
                    full_response = ""
                    
                    try:
                        client = OpenAI(
                            api_key=current_session["config"]["api_key"],
                            base_url=current_session["config"]["api_base"]
                        )
                        
                        for chunk in stream_chat_response(
                            client,
                            api_messages,
                            current_session["config"]["model"]
                        ):
                            full_response += chunk
                            message_placeholder.markdown(full_response + "▌")
                        
                        message_placeholder.markdown(full_response)
                        
                        # Add assistant message
                        current_session["messages"].append({
                            "role": "assistant",
                            "content": full_response
                        })
                        update_current_session(current_session)
                        
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
    else:
        st.info("Please create a new chat or select an existing one from the sidebar.")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #888; font-size: 0.9em;'>"
    "Built with ❤️ using Streamlit | DeepSeek API Client"
    "</div>",
    unsafe_allow_html=True
)
