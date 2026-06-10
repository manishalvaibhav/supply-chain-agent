"""
Streamlit chat interface for the Supply Chain Query Agent.
"""

import streamlit as st
from agent import build_agent, run_agent, build_chat_history

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Supply Chain Agent",
    page_icon="🏭",
    layout="centered",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .stChatMessage { padding: 0.75rem 1rem; }
    .main-header { 
        text-align: center; 
        padding: 1rem 0 0.5rem 0;
        border-bottom: 2px solid #e0e0e0;
        margin-bottom: 1.5rem;
    }
    .suggestion-box {
        background: #f8f9fa;
        border: 1px solid #dee2e6;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin: 0.25rem 0;
        font-size: 0.9rem;
        cursor: pointer;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h2>🏭 Supply Chain Query Agent</h2>
    <p style="color: #666; margin: 0;">Ask me about orders, deliveries, inventory & suppliers</p>
</div>
""", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent" not in st.session_state:
    with st.spinner("Initializing agent..."):
        st.session_state.agent = build_agent()

# ── Suggested questions (only when chat is empty) ─────────────────────────────
if not st.session_state.messages:
    st.markdown("**💡 Try asking:**")
    suggestions = [
        "What is the status of order ORD-1001?",
        "Track the delivery for ORD-1005",
        "Which parts are low on stock?",
        "Tell me about supplier SUP-002",
        "Show me all inventory levels",
    ]
    cols = st.columns(2)
    for i, suggestion in enumerate(suggestions):
        if cols[i % 2].button(suggestion, key=f"sug_{i}", use_container_width=True):
            st.session_state.pending_input = suggestion
            st.rerun()

# ── Chat history ──────────────────────────────────────────────────────────────
for msg in st.session_state.messages:
    with st.chat_message(msg["role"], avatar="🧑" if msg["role"] == "user" else "🤖"):
        st.markdown(msg["content"])

# ── Handle suggestion clicks ──────────────────────────────────────────────────
if "pending_input" in st.session_state:
    user_input = st.session_state.pop("pending_input")
else:
    user_input = None

# ── Chat input ────────────────────────────────────────────────────────────────
typed_input = st.chat_input("Ask about orders, deliveries, inventory, or suppliers...")
if typed_input:
    user_input = typed_input

# ── Process input ─────────────────────────────────────────────────────────────
if user_input:
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user", avatar="🧑"):
        st.markdown(user_input)

    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("Querying supply chain data..."):
            try:
                history = build_chat_history(st.session_state.messages[:-1])
                response = run_agent(st.session_state.agent, user_input, history)
            except Exception as e:
                response = f"⚠️ Error: {str(e)}\n\nPlease check your GROQ_API_KEY in the `.env` file."
        st.markdown(response)

    st.session_state.messages.append({"role": "assistant", "content": response})

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 📋 Quick Reference")
    st.markdown("**Orders:** ORD-1001 to ORD-1006")
    st.markdown("**Parts:** BRK-4521, ENG-8810, ELC-5501...")
    st.markdown("**Suppliers:** SUP-001 to SUP-006")
    st.divider()
    st.markdown("### 🛠 Tools Available")
    st.markdown("- 📦 Order Status\n- 🚚 Delivery Tracking\n- 🏪 Inventory Levels\n- 🏢 Supplier Info")
    st.divider()
    if st.button("🗑 Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()