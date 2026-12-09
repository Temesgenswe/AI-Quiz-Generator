
import os
import json
import streamlit as st
from groq import Groq

# ----------------------------------
# Page Configuration
# ----------------------------------
st.set_page_config(
    page_title="AI Quiz Generator",
    page_icon="📝",
    layout="wide"
)

# ----------------------------------
# Groq Configuration
# ----------------------------------
GROQ_API_KEY = (
    st.secrets.get("GROQ_API_KEY", "")
    if hasattr(st, "secrets")
    else ""
) or os.getenv("GROQ_API_KEY", "")

MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)

# ----------------------------------
# Application Styling
# ----------------------------------
st.markdown("""
<style>
.main {
    background-color: #f8fafc;
}
.header {
    background: linear-gradient(135deg, #030359, #25258a);
    padding: 25px;
    border-radius: 12px;
    color: white;
    margin-bottom: 25px;
}
.stButton > button {
    background-color: #030359;
    color: white;
    border-radius: 8px;
    width: 100%;
    padding: 10px;
    font-weight: bold;
}
.stButton > button:hover {
    background-color: #f27c22;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# ----------------------------------
# Header
# ----------------------------------
st.markdown("""
<div class="header">
    <h1>📝 AI Quiz Generator</h1>
    <p>Generate intelligent quizzes using Artificial Intelligence.</p>
</div>
""", unsafe_allow_html=True)

# ----------------------------------
# Initialize Session State
# ----------------------------------
if "quiz" not in st.session_state:
    st.session_state.quiz = None

if "submitted" not in st.session_state:
    st.session_state.submitted = False

# ----------------------------------
# Quiz Generation Function
# ----------------------------------
def generate_quiz(topic, material, count, difficulty, question_type):

    client = Groq(api_key=GROQ_API_KEY)

    prompt = f"""
You are an experienced educational assessment specialist.

Generate an accurate educational quiz using the following information.

TOPIC:
{topic}

LEARNING MATERIAL:
{material if material else "Use established knowledge about the topic."}

NUMBER OF QUESTIONS:
{count}

DIFFICULTY:
{difficulty}

QUESTION TYPE:
{question_type}

Return ONLY valid JSON using this exact structure:

{{
    "title": "Quiz title",
    "questions": [
        {{
            "question": "Question text",
            "options": [
                "Option A",
                "Option B",
                "Option C",
                "Option D"
            ],
            "correct_answer": "Option A",
            "explanation": "Explanation of the correct answer"
        }}
    ]
}}

RULES:
1. Generate exactly {count} questions.
2. Ensure all questions are relevant to the topic.
3. Multiple-choice questions must have four options.
4. True/False questions must have two options: True and False.
5. Mixed quizzes should contain both types.
6. Provide only one correct answer per question.
7. Ensure the correct answer matches one of the options exactly.
8. Avoid duplicate questions.
9. Provide a clear explanation for every answer.
10. Do not invent facts.
"""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You generate accurate educational quizzes and return valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.4,
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content
    return json.loads(result)


# ----------------------------------
# Sidebar
# ----------------------------------
with st.sidebar:
    st.title("⚙️ Quiz Settings")
    st.write("Configure your quiz.")

    question_count = st.slider(
        "Number of Questions",
        min_value=1,
        max_value=20,
        value=5
    )

    difficulty = st.selectbox(
        "Difficulty Level",
        ["Easy", "Medium", "Hard"]
    )

    question_type = st.selectbox(
        "Question Type",
        [
            "Multiple Choice",
            "True/False",
            "Mixed"
        ]
    )

    st.divider()

    st.caption(f"AI Model: {MODEL}")
    st.caption("Powered by Groq API")


# ----------------------------------
# Main Input Section
# ----------------------------------
st.subheader("Generate Your Quiz")

topic = st.text_input(
    "Enter Quiz Topic",
    placeholder="e.g. Introduction to Python Programming"
)

material = st.text_area(
    "Learning Material (Optional)",
    placeholder="Paste your notes, lesson content, or reading material here...",
    height=180
)

generate_button = st.button(
    "✨ Generate Quiz",
    use_container_width=True
)

# ----------------------------------
# Generate Quiz
# ----------------------------------
if generate_button:

    if not GROQ_API_KEY:
        st.error(
            "Groq API key not found. Please configure GROQ_API_KEY."
        )

    elif not topic.strip():
        st.warning("Please enter a quiz topic.")

    else:
        try:
            with st.spinner("AI is generating your quiz..."):

                quiz = generate_quiz(
                    topic,
                    material,
                    question_count,
                    difficulty,
                    question_type
                )

                st.session_state.quiz = quiz
                st.session_state.submitted = False

            st.success("Quiz generated successfully!")

        except json.JSONDecodeError:
            st.error("The AI returned an invalid quiz format. Please try again.")

        except Exception as e:
            st.error(f"An error occurred: {str(e)}")


# ----------------------------------
# Display Quiz
# ----------------------------------
if st.session_state.quiz:

    quiz = st.session_state.quiz

    st.divider()

    st.header(quiz.get("title", "Generated Quiz"))

    answers = {}

    for index, question in enumerate(
        quiz.get("questions", [])
    ):

        st.subheader(
            f"Question {index + 1}"
        )

        st.write(question["question"])

        options = question.get("options", [])

        answers[index] = st.radio(
            "Select your answer:",
            options,
            key=f"answer_{index}",
            index=None
        )

        st.divider()

    # ----------------------------------
    # Submit Answers
    # ----------------------------------
    if st.button("Submit Quiz"):

        unanswered = [
            i for i, answer in answers.items()
            if answer is None
        ]

        if unanswered:
            st.warning(
                f"Please answer all {len(unanswered)} unanswered question(s)."
            )

        else:
            st.session_state.submitted = True
            st.session_state.user_answers = answers
            st.rerun()

    # ----------------------------------
    # Results
    # ----------------------------------
    if st.session_state.submitted:

        st.header("📊 Quiz Results")

        score = 0
        questions = quiz.get("questions", [])

        for index, question in enumerate(questions):

            user_answer = st.session_state.user_answers[index]
            correct_answer = question["correct_answer"]

            if user_answer == correct_answer:
                score += 1
                st.success(f"Question {index + 1}: Correct!")
            else:
                st.error(
                    f"Question {index + 1}: Incorrect."
                )

            st.write(f"Your Answer: {user_answer}")
            st.write(f"Correct Answer: {correct_answer}")
            st.info(
                f"Explanation: {question.get('explanation', 'No explanation provided.')}"
            )

        percentage = (score / len(questions)) * 100

        st.divider()

        st.subheader("Final Score")

        st.metric(
            "Your Score",
            f"{score} / {len(questions)}"
        )

        st.progress(int(percentage))

        st.write(f"**Percentage: {percentage:.1f}%**")

        if percentage >= 80:
            st.success("Excellent performance!")
        elif percentage >= 50:
            st.info("Good effort! Keep learning.")
        else:
            st.warning("Keep practicing. You can improve!")

        # ----------------------------------
        # Download Quiz
        # ----------------------------------
        quiz_json = json.dumps(
            quiz,
            indent=4,
            ensure_ascii=False
        )

        st.download_button(
            "⬇️ Download Quiz (JSON)",
            data=quiz_json,
            file_name="generated_quiz.json",
            mime="application/json"
        )

        if st.button("Generate Another Quiz"):
            st.session_state.quiz = None
            st.session_state.submitted = False
            st.rerun()
