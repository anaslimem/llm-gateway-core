import streamlit as st
import requests
import os

st.title("LLM Gateway Demo")

# Detect if running in Docker to choose the right URL
IN_DOCKER = os.path.exists('/.dockerenv')
if IN_DOCKER:
    DEFAULT_URL = "http://gateway:8000/api/v1/chat"
else:
    DEFAULT_URL = "http://127.0.0.1:8000/api/v1/chat"

# Simple Selection
model_hint = st.selectbox("Select Mode", options=["online", "local", "fast", "secure"])
api_key = "sk-gateway-123"

if "messages" not in st.session_state:
    st.session_state.messages = []

# Show history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

# Query Input
if query := st.chat_input("Enter your query"):
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.write(query)

    with st.chat_message("assistant"):
        payload = {
            "messages": st.session_state.messages,
            "model_hint": model_hint
        }
        headers = {"X-API-Key": api_key}
        
        try:
            # Call the gateway (increased timeout to 60s to match backend)
            response = requests.post(DEFAULT_URL, json=payload, headers=headers, timeout=60)
            
            if response.status_code == 200:
                data = response.json()
                content = data["content"]
                st.write(content)
                st.session_state.messages.append({"role": "assistant", "content": content})
            else:
                st.error(f"Gateway Error {response.status_code}: {response.text}")
                
        except Exception as e:
            st.error(f"Connection failed to {DEFAULT_URL}. Check if your gateway is running. Error: {str(e)}")

if st.button("Clear History"):
    st.session_state.messages = []
    st.rerun()
