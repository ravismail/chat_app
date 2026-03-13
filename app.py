import streamlit as st
from openai import OpenAI
import os

# Must be the very first Streamlit command
st.set_page_config(
    page_title="Llama 3.2 Chat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better aesthetics
st.markdown("""
<style>
    /* Main container background and text */
    .stApp {
        background-color: #1E1E2E;
        color: #F8F8F2;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: #F8F8F2 !important;
        font-family: 'Inter', sans-serif !important;
        font-weight: 600 !important;
    }
    
    /* Title glowing effect */
    .app-title {
        background: linear-gradient(90deg, #F63366, #FF9B9B);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3rem;
        font-weight: 800;
        margin-bottom: 0rem;
        padding-bottom: 0.5rem;
    }
    
    /* Sidebar */
    .css-1d391kg {  /* Adjust sidebar specific target if necessary (Streamlit classes change) */
        background-color: #282A36;
    }

    /* Chat input area */
    .stChatInputContainer {
        border-radius: 20px;
        padding-bottom: 2rem;
    }
    
    /* Button styling */
    .stButton>button {
        border-radius: 8px;
        transition: all 0.2s ease-in-out;
        background-color: #282A36;
        border: 1px solid #44475A;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(246, 51, 102, 0.3);
        border-color: #F63366;
        color: #F63366;
    }
    
    /* Message styling */
    .stChatMessage {
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        background-color: #282A36;
        border: 1px solid #44475A;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)

# Main Title Area
st.markdown('<p class="app-title">✨ Local Llama 3.2 Chat</p>', unsafe_allow_html=True)
st.caption("Secure, localized inferencing powered by Docker Desktop")
st.divider()

# Sidebar Setup
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/c/c2/Meta_logo_%282021%29.svg/512px-Meta_logo_%282021%29.svg.png", width=60)
    st.markdown("### 🎛️ Settings")
    st.markdown("Configure your AI assistant.")
    
    # Information widget
    llm_base_url = os.environ.get("LLM_BASE_URL", "http://host.docker.internal:12434/engines/v1")
    model_name = os.environ.get("LLM_MODEL_NAME", "ai/llama3.2")
    st.info(f"Operating locally at `{llm_base_url}` using model `{model_name}`.", icon="🔒")
    
    st.divider()
    
    # Action Buttons
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown("<br><br><br><br><br>", unsafe_allow_html=True)
    st.caption("Developed by Ravi")

# Client initialization
client = OpenAI(
    base_url=os.environ.get("LLM_BASE_URL", "http://host.docker.internal:12434/engines/v1"),
    api_key="not-needed" # Local LLM usually doesn't need an API key
)

model_name = os.environ.get("LLM_MODEL_NAME", "ai/llama3.2")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
    # Add an initial greeting
    st.session_state.messages.append({
        "role": "assistant", 
        "content": "Hello! I am Llama 3.2, running perfectly on your local machine. How can I help you today?"
    })

# Avatars definition
avatar_map = {
    "user": "🧑‍💻",
    "assistant": "🦙"
}

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"], avatar=avatar_map.get(message["role"], "🤖")):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("Type your message here..."):
    # Display user message in chat message container
    st.chat_message("user", avatar=avatar_map["user"]).markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Get response from local LLM
    try:
        # Create a container for the assistant's reply (can be used for streaming if streaming was enabled)
        with st.chat_message("assistant", avatar=avatar_map["assistant"]):
            with st.spinner("Llama is thinking..."):
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.messages
                    ],
                    stream=False,
                )
                
            assistant_reply = response.choices[0].message.content
            st.markdown(assistant_reply)
            
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": assistant_reply})
        
    except Exception as e:
        st.error(f"**Connection Error:** Make sure your local engine is running. Details: `{str(e)}`")
