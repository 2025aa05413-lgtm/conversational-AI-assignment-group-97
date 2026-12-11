import streamlit as st
from prepmate.retriever import ResourceRetriever
from prepmate.chat_engine import PrepMateEngine
from prepmate.database import get_memories
from prepmate.memory import format_memory

st.set_page_config(page_title="PrepMate | Placement Preparation Finder", page_icon="🎯", layout="wide")
st.title("🎯 PrepMate")
st.caption("Conversational Placement Preparation Resource Finder | BITS Pilani WILP – P22 | Version 7.0")
with st.sidebar:
    st.header("Student profile")
    st.caption("PrepMate v7.0")
    profile_id = st.text_input("Profile ID", value="student_demo", help="Reuse this ID to load saved preferences in a later session.")
    st.info("Preferences are stored locally in SQLite. Use a non-sensitive demo profile ID.")
    st.markdown(
        "**Phase I capabilities**\n\n"
        "- L5: Persistent memory (SQLite)\n"
        "- L6: Semantic retrieval (Sentence Transformers + FAISS)\n"
        "- L7: Conversational context (recent turns)\n"
        "- L8: Duplicate-free recommendations"
    )

@st.cache_resource(show_spinner="Loading embedding model and indexing the resource catalogue...")
def load_engine():
    return PrepMateEngine(ResourceRetriever())

try:
    engine = load_engine()
except Exception as exc:
    st.error("The semantic retrieval engine could not start.")
    st.exception(exc)
    st.info("Install dependencies with `pip install -r requirements.txt`. The embedding model downloads on first run, so internet access is required initially.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        for item in msg.get("resources", []):
            st.markdown(f"**{item['title']}** · {item['category']} · {item['level']}  ")
            st.write(item["description"])
            st.markdown(f"[Open resource]({item['url']})")

prompt = st.chat_input("Example: I'm preparing for a Data Scientist role. I prefer Python and Machine Learning. I have 3 months.")
if prompt:
    st.session_state.messages.append({"role":"user", "content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    result = engine.respond(profile_id.strip() or "student_demo", prompt)
    st.session_state.messages.append({"role":"assistant", "content":result["text"], "resources":result["resources"]})
    with st.chat_message("assistant"):
        st.markdown(result["text"])
        for item in result["resources"]:
            st.markdown(f"**{item['title']}** · {item['category']} · {item['level']}  ")
            st.write(item["description"])
            st.markdown(f"[Open resource]({item['url']})")
with st.expander("Inspect saved profile (L5 memory)"):
    st.code(format_memory(get_memories(profile_id.strip() or "student_demo")))
with st.expander("About this prototype"):
    st.write("PrepMate uses SQLite for persistent student preferences and FAISS vector similarity search over a curated resource catalogue. The initial response layer uses deterministic application logic; it does not yet call a generative LLM.")
