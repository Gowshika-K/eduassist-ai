import os
import streamlit as st
from groq import Groq
import random
from datetime import date
from dotenv import load_dotenv

# --- Load .env file ---
load_dotenv()

# --- Get API Key Safely ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# --- Safety Check ---
if not GROQ_API_KEY:
    st.error("❌ GROQ_API_KEY not found! Please check your .env file.")
    st.stop()

# --- Page Setup ---
st.set_page_config(page_title="EduAssist AI", page_icon="🎓", layout="centered")

# --- Groq Client ---
client = Groq(api_key=GROQ_API_KEY)

# --- Motivational Quotes ---
QUOTES = [
    "🌟 'The secret of getting ahead is getting started.' – Mark Twain",
    "📚 'Education is the most powerful weapon you can use to change the world.' – Nelson Mandela",
    "💪 'Believe you can and you're halfway there.' – Theodore Roosevelt",
    "🚀 'Don't watch the clock; do what it does. Keep going.' – Sam Levenson",
    "🎯 'Success is the sum of small efforts repeated day in and day out.' – Robert Collier",
    "🌱 'The expert in anything was once a beginner.' – Helen Hayes",
]

# --- System Prompt ---
SYSTEM_PROMPT = """
You are EduAssist AI, a friendly and helpful student support assistant in India.
You help students with:
- College admissions queries
- Course and stream selection
- Scholarship information (NSP, INSPIRE, state scholarships)
- Career guidance
- Study tips and resources
- Exam preparation advice (JEE, NEET, GATE, CAT, UPSC)

Always be encouraging, clear, and supportive.
Use emojis to make responses engaging.
When giving roadmaps or plans, use numbered steps.
Keep answers concise and student-friendly.
"""

# --- Sidebar ---
with st.sidebar:
    st.header("🎓 EduAssist AI")
    st.divider()

    st.subheader("💡 Quote of the Day")
    random.seed(str(date.today()))
    st.info(random.choice(QUOTES))
    st.divider()

    st.subheader("👤 Your Profile")
    student_name = st.text_input("Your Name", placeholder="e.g. Gowshika")
    student_stream = st.selectbox("Your Stream", [
        "Select Stream",
        "Engineering (B.Tech/B.E.)",
        "Medical (MBBS/BDS)",
        "Arts & Humanities",
        "Commerce & Finance",
        "Science (B.Sc)",
        "Management (BBA/MBA)",
        "Law",
        "Other"
    ])
    student_year = st.selectbox("Year of Study", [
        "Select Year",
        "1st Year", "2nd Year", "3rd Year",
        "4th Year", "Final Year", "Post Graduate"
    ])
    st.divider()

    st.write("I can help you with:")
    st.success("✅ College Admissions")
    st.success("✅ Scholarship Queries")
    st.success("✅ Career Guidance")
    st.success("✅ Course Selection")
    st.success("✅ Exam Tips")
    st.divider()
    st.caption("Built for FlowZint AI Hackathon 2026")

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# --- Title ---
if student_name:
    st.title(f"🎓 Hey {student_name}! I'm EduAssist AI")
else:
    st.title("🎓 EduAssist AI")
st.caption("Your Smart Student Support Assistant — Ask me anything about college, courses & careers!")
st.divider()

# --- Quick Question Buttons ---
st.subheader("⚡ Quick Questions")
col1, col2, col3 = st.columns(3)
quick_prompt = None

with col1:
    if st.button("🏫 Top Colleges"):
        quick_prompt = "What are the top colleges in India for my stream?"
    if st.button("💰 Scholarships"):
        quick_prompt = "What scholarships are available for Indian students?"

with col2:
    if st.button("📅 Study Roadmap"):
        quick_prompt = "Give me a step by step study roadmap for my stream and year."
    if st.button("💼 Career Options"):
        quick_prompt = "What are the best career options for my stream?"

with col3:
    if st.button("📝 Exam Tips"):
        quick_prompt = "Give me top exam preparation tips and tricks."
    if st.button("🌍 Study Abroad"):
        quick_prompt = "How do I apply to study abroad after my degree?"

st.divider()

# --- Chat Memory ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Show Previous Chat ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- Input (Quick Button OR Typed) ---
user_input = quick_prompt or st.chat_input("Ask your question here...")

if user_input:
    # Build personalized profile context
    profile = ""
    if student_name:
        profile += f"Name: {student_name}. "
    if student_stream != "Select Stream":
        profile += f"Stream: {student_stream}. "
    if student_year != "Select Year":
        profile += f"Year: {student_year}. "

    final_prompt = f"[Student Profile: {profile}] {user_input}" if profile else user_input

    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    *[{"role": m["role"], "content": m["content"]}
                      for m in st.session_state.messages[:-1]],
                    {"role": "user", "content": final_prompt}
                ],
                stream=True
            )

            reply = st.write_stream(
                chunk.choices[0].delta.content or ""
                for chunk in response
                if chunk.choices[0].delta.content
            )

        except Exception as e:
            reply = "⚠️ Something went wrong. Please try again!"
            st.error(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})