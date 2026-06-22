import streamlit as st
import requests
import time

# Backend URL
BACKEND_URL = "http://localhost:8000/chat"

# Page Configuration
st.set_page_config(
    page_title="Founders' Compass",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- PREMIUM DESIGN SYSTEM (CSS) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

    /* Global Reset */
    * {
        font-family: 'Inter', sans-serif;
    }

    /* Main Background */
    .stApp {
        background-color: #F8FAFC;
    }

    /* Animations */
    @keyframes float {
        0% { transform: translateY(0px); }
        50% { transform: translateY(-10px); }
        100% { transform: translateY(0px); }
    }

    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Login Card Styling */
    .login-container {
        background: white;
        padding: 2.5rem 2rem; /* Reduced padding for better proportions */
        border-radius: 16px;
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
        text-align: center;
        max-width: 450px;
        margin: 5vh auto 3rem auto; /* Added 3rem bottom margin */
        border: 1px solid #F1F5F9;
        animation: fadeIn 0.8s ease-out;
    }
    
    .login-logo {
        font-size: 5rem;
        margin-bottom: 1.5rem;
        display: inline-block;
        animation: float 6s ease-in-out infinite;
        filter: drop-shadow(0 10px 10px rgba(79, 70, 229, 0.3));
    }
    
    .login-title {
        font-size: 2.5rem;
        font-weight: 800;
        letter-spacing: -0.03em;
        color: #1E1B4B;
        margin-bottom: 0.5rem;
    }
    
    .login-subtitle {
        color: #64748B;
        font-size: 1.1rem;
        line-height: 1.6;
        margin-bottom: 3rem;
    }

    /* Chat Interface Styling */
    .chat-header {
        background: white;
        padding: 1.5rem;
        border-bottom: 1px solid #E2E8F0;
        margin-bottom: 2rem;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    
    .header-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #4338CA; /* Indigo 700 */
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Message Bubbles */
    .stChatMessage {
        background: transparent;
    }
    
    .user-bubble {
        background-color: #EEF2FF; /* Indigo 50 */
        padding: 1rem 1.5rem;
        border-radius: 16px 16px 0 16px;
        color: #3730A3; /* Indigo 800 */
        border: 1px solid #C7D2FE;
        display: inline-block;
        max-width: 80%;
        float: right;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
    }
    
    .ai-bubble {
        background-color: white;
        padding: 1.5rem;
        border-radius: 16px 16px 16px 0;
        color: #334155;
        border: 1px solid #E2E8F0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        max-width: 90%;
    }

    /* Agent Badges */
    .agent-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.3rem 0.8rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.8rem;
    }
    
    .badge-legal {
        background: #E0E7FF;
        color: #3730A3;
        border: 1px solid #C7D2FE;
    }
    
    .badge-financial {
        background: #ECFDF5;
        color: #047857;
        border: 1px solid #6EE7B7;
    }
    
    .badge-system {
        background: #F8FAFC;
        color: #475569;
        border: 1px solid #E2E8F0;
    }

    /* Source Cards */
    .source-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 3px solid #94A3B8;
        padding: 0.8rem;
        border-radius: 4px;
        margin-top: 0.5rem;
        font-size: 0.85rem;
        color: #475569;
    }

    /* Custom Button */
    .stButton > button {
        background-color: #4F46E5; /* Indigo 600 */
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px; /* Slightly sharper */
        font-weight: 600;
        width: 100%;
        transition: all 0.2s;
        box-shadow: 0 4px 6px -1px rgba(79, 70, 229, 0.2);
    }
    
    .stButton > button:hover {
        background-color: #4338CA;
        box-shadow: 0 10px 15px -3px rgba(79, 70, 229, 0.3);
        transform: translateY(-1px);
    }

    /* Unhide Streamlit Elements for Sidebar Access */
    #MainMenu {visibility: visible;}
    footer {visibility: visible;}
    header {visibility: visible;}
    
</style>
""", unsafe_allow_html=True)

# --- STATE MANAGEMENT ---
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "username" not in st.session_state:
    st.session_state.username = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "guest_mode" not in st.session_state:
    st.session_state.guest_mode = False

# --- AUTH VIEW (The "Popup") ---
def login_view():
    col1, col2, col3 = st.columns([1, 2, 1]) # Make middle column wider
    with col2:
        st.markdown("""
        <div class="login-container">
            <div class="login-logo">🧭</div>
            <div class="login-title">Founders' Compass</div>
            <div class="login-subtitle">Your AI Legal Partner for Indian Startups</div>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["Login", "Sign Up"])
        
        with tab1:
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="••••••••")
                submitted = st.form_submit_button("Sign In")
                
                if submitted:
                    try:
                        res = requests.post(f"{BACKEND_URL.replace('/chat', '')}/login", 
                                          json={"username": username, "password": password})
                        if res.status_code == 200:
                            data = res.json()
                            st.session_state.user_id = data["user_id"]
                            st.session_state.username = data["username"]
                            st.session_state.guest_mode = False
                            st.rerun()
                        else:
                            st.error("Invalid credentials")
                    except Exception as e:
                        st.error(f"Connection Error: {e}")

        with tab2:
            with st.form("signup_form"):
                new_user = st.text_input("Choose Username")
                new_pass = st.text_input("Choose Password", type="password")
                submitted = st.form_submit_button("Create Account")
                
                if submitted:
                    try:
                        res = requests.post(f"{BACKEND_URL.replace('/chat', '')}/register", 
                                          json={"username": new_user, "password": new_pass})
                        if res.status_code == 200:
                            st.success("Account created! Please login.")
                        else:
                            st.error("Signup failed")
                    except:
                        st.error("Could not connect to server")
        
        st.markdown("<div style='text-align: center; margin-top: 1rem;'>OR</div>", unsafe_allow_html=True)
        if st.button("Continue as Guest", use_container_width=True):
            st.session_state.guest_mode = True
            st.session_state.username = "Guest"
            st.session_state.user_id = None
            st.rerun()

# --- MAIN APP VIEW ---
def app_view():
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.username}")
        
        # New Chat Button
        if st.button("➕ New Chat", type="primary"):
            st.session_state.messages = []
            st.session_state.session_id = None
            st.rerun()
            
        st.divider()
        
        # Chat History Section
        st.markdown("### 🕒 History")
        if st.session_state.user_id:
            try:
                # Fetch history from backend
                res = requests.get(f"{BACKEND_URL.replace('/chat', '')}/history/{st.session_state.user_id}")
                if res.status_code == 200:
                    history = res.json()
                    for chat in history:
                        # Display session preview
                        if st.button(f"📄 {chat['timestamp'][:10]}...", key=chat['session_id']):
                            try:
                                conv_res = requests.get(f"{BACKEND_URL.replace('/chat', '')}/conversation/{chat['session_id']}")
                                if conv_res.status_code == 200:
                                    st.session_state.messages = conv_res.json()
                                    st.session_state.session_id = chat['session_id']
                                    st.rerun()
                            except:
                                st.error("Failed to load chat")
                else:
                    st.caption("No history found.")
            except:
                st.caption("Could not load history.")
        else:
            st.caption("Login to save history.")

        st.divider()
        st.markdown("### 🛠️ Tools")
        if st.button("🔄 Update Knowledge Base"):
            with st.spinner("Updating..."):
                try:
                    requests.post(f"{BACKEND_URL.replace('/chat', '')}/update-index", params={"max_articles": 30})
                    st.success("Knowledge Base Updated!")
                except:
                    st.error("Update failed")
        
        if st.session_state.guest_mode:
            st.info("Guest Mode Active")
            if st.button("Login", type="secondary"):
                st.session_state.guest_mode = False
                st.session_state.user_id = None
                st.rerun()
        else:
            if st.button("Logout", type="secondary"):
                st.session_state.user_id = None
                st.session_state.username = None
                st.rerun()

    # Header
    st.markdown("""
    <div class="chat-header">
        <div class="header-title">
            <span>🧭</span> Founders' Compass
        </div>
        <div style="color: #64748B; font-size: 0.9rem;">
            Research-Grade Legal AI
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Chat Area
    for i, msg in enumerate(st.session_state.messages):
        if msg["role"] == "user":
            with st.chat_message("user", avatar="👤"):
                st.markdown(f'<div class="user-bubble">{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            with st.chat_message("assistant", avatar="🧭"):
                # Agent Badge
                agent_name = msg.get("agent", "System")
                badge_type = "badge-legal" if "Legal" in agent_name else "badge-financial" if "Financial" in agent_name else "badge-system"
                icon = "📜" if "Legal" in agent_name else "💰" if "Financial" in agent_name else "🤖"
                
                st.markdown(f"""
                <div class="ai-bubble">
                    <div class="agent-badge {badge_type}">
                        {icon} {agent_name}
                    </div>
                    {msg["content"]}
                </div>
                """, unsafe_allow_html=True)
                
                # Sources
                if msg.get("sources"):
                    with st.expander("📚 View Legal Sources"):
                        for src in msg["sources"]:
                            # Use 'source' directly as it's flattened in the backend response
                            source_name = src.get("source", "Document")
                            st.markdown(f"""
                            <div class="source-card">
                                <div style="font-weight: 600; color: #1E1B4B; margin-bottom: 4px; font-size: 0.9rem;">
                                    📄 {source_name}
                                </div>
                                <div style="font-size: 0.85rem; color: #475569;">
                                    {src.get('content', '')[:200]}...
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                
                # Feedback Buttons
                col_a, col_b, col_c = st.columns([1, 1, 10])
                with col_a:
                    if st.button("👍", key=f"up_{i}", help="Helpful"):
                        try:
                            requests.post(f"{BACKEND_URL.replace('/chat', '')}/feedback", 
                                        json={"session_id": st.session_state.session_id, "message_index": i, "feedback_type": "up"})
                            st.toast("Thanks for feedback!")
                        except:
                            pass
                with col_b:
                    if st.button("👎", key=f"down_{i}", help="Not Helpful"):
                        try:
                            requests.post(f"{BACKEND_URL.replace('/chat', '')}/feedback", 
                                        json={"session_id": st.session_state.session_id, "message_index": i, "feedback_type": "down"})
                            st.toast("Thanks for feedback!")
                        except:
                            pass

    # Input Area
    if prompt := st.chat_input("Ask about Indian Startup Law..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()

    # Handle Response (if last message is user)
    if st.session_state.messages and st.session_state.messages[-1]["role"] == "user":
        with st.chat_message("assistant", avatar="🧭"):
            with st.spinner("Analyzing legal database..."):
                try:
                    # Prepare payload
                    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[:-1]]
                    payload = {
                        "message": st.session_state.messages[-1]["content"],
                        "history": history,
                        "session_id": st.session_state.session_id,
                        "user_id": st.session_state.user_id
                    }
                    
                    response = requests.post(BACKEND_URL, json=payload, timeout=600)
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.session_id = data.get("session_id")
                        
                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": data["answer"],
                            "agent": data.get("agent", "System"),
                            "sources": data.get("sources", [])
                        })
                        st.rerun()
                    else:
                        st.error(f"Backend Error ({response.status_code}): {response.text}")
                except Exception as e:
                    st.error(f"Connection Error: {e}")

# --- ROUTING ---
if not st.session_state.user_id and not st.session_state.guest_mode:
    login_view()
else:
    app_view()
