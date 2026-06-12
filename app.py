import streamlit as st
from pypdf import PdfReader
import ollama

st.set_page_config(page_title="AI Resume Analyzer", layout="wide")

st.title("💬 AI Resume Analyzer (Chat + Button)")

# 🔹 Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# 🔹 Upload resume
uploaded_file = st.file_uploader("Upload your Resume (PDF)", type="pdf")

def extract_text_from_pdf(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        if page.extract_text():
            text += page.extract_text()
    return text

resume_text = ""
if uploaded_file:
    resume_text = extract_text_from_pdf(uploaded_file)

# 🔹 ===== BUTTON SECTION =====
if resume_text:
    st.subheader("📊 Quick Analysis")

    if st.button("🔍 Analyze Resume"):
        with st.spinner("Analyzing..."):
            prompt = f"""
            Analyze this resume and provide:
            1. Skills
            2. Strengths
            3. Weaknesses
            4. Suggestions
            5. Job roles
            6. ATS Score out of 100

            Resume:
            {resume_text}
            """

            response = ollama.chat(
                model="llama3.2:3b",
                messages=[{"role": "user", "content": prompt}]
            )

            result = response["message"]["content"]

        st.success("✅ Analysis Complete")
        st.write(result)

# 🔹 ===== CHAT SECTION =====

st.subheader("💬 Chat with your Resume")

# Show previous chat
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_input = st.chat_input("Ask something about your resume...")

if user_input:
    if not resume_text:
        st.warning("⚠️ Please upload a resume first.")
    else:
        # Add user message
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.chat_message("user"):
            st.markdown(user_input)

        # Prepare messages
        messages = [
            {
                "role": "system",
                "content": "You are a professional resume analyzer."
            },
            {
                "role": "user",
                "content": f"""
                Resume:
                {resume_text}

                Question:
                {user_input}
                """
            }
        ]

        # AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking... 🤖"):
                response = ollama.chat(
                    model="llama3.2:3b",
                    messages=messages
                )

                reply = response["message"]["content"]
                st.markdown(reply)

        # Save response
        st.session_state.messages.append({"role": "assistant", "content": reply})