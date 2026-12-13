import streamlit as st
from google import genai
from google.genai import types
import json

# Page Configuration
st.set_page_config(
    page_title="StudyBloom AI",
    page_icon="🌸",
    layout="wide"
)

# Gemini API Connection
client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"],
    http_options=types.HttpOptions(timeout=15000)
)

# Main Heading
st.title("🌸 Welcome to StudyBloom AI")

st.subheader("Your Personal AI Study Assistant")

st.write(
    "Study smarter, stay organized, "
    "and achieve your learning goals with AI."
)

# Syllabus Analyzer
st.divider()

st.header("📚 Syllabus Analyzer")

subject = st.text_input("Enter your subject name")

syllabus = st.text_area(
    "Paste your syllabus here",
    placeholder="Enter your syllabus topics..."
)

if st.button("Analyze Syllabus"):
    if subject and syllabus:
        with st.spinner("Gemini is analyzing your syllabus..."):
            st.write("Step 1: Gemini request started...")

            prompt = f"""
Analyze this syllabus briefly.

Subject: {subject}
Syllabus: {syllabus}

Provide:
1. Main topics.
2. Important topics.
3. Difficulty level.
4. Estimated study time.

Use simple language and bullet points.
Keep the response concise.
"""

            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )
    
                st.write("Step 2: Gemini response received!")

                st.subheader("📖 Syllabus Analysis")
                st.markdown(response.text)

            except Exception as e:
                st.error(f"Analysis failed: {e}")

    else:
        st.warning("Please enter both subject and syllabus.")

# Daily Study Timetable Generator

st.divider()

st.header("📅 Daily Study Timetable Generator")

timetable_subject = st.text_input(
    "Enter subject for timetable",
    key="timetable_subject"
)

timetable_syllabus = st.text_area(
    "Enter your syllabus",
    key="timetable_syllabus"
)

exam_date = st.date_input(
    "Select your exam date",
    key="exam_date"
)

study_hours = st.slider(
    "How many hours can you study daily?",
    min_value=1,
    max_value=12,
    value=4
)

if st.button("Generate Timetable"):

    if timetable_subject and timetable_syllabus:

        with st.spinner("Creating your personalized timetable..."):

            prompt = f"""
Create a daily study timetable for a student.

Subject: {timetable_subject}
Syllabus: {timetable_syllabus}
Exam Date: {exam_date}
Daily Study Hours: {study_hours}

Divide the syllabus into manageable study sessions.

Include:
1. Time slots.
2. Topics to study.
3. Short breaks.
4. Revision time.
5. Practice questions.

Use a simple table format.
Make the timetable realistic and easy to follow.
"""

            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

                st.subheader("📚 Your Daily Study Timetable")
                st.markdown(response.text)

            except Exception as e:
                st.error(f"Timetable generation failed: {e}")

    else:
        st.warning("Please enter subject and syllabus.")

# AI Quiz Generator

st.divider()

st.header("📝 AI Quiz Generator")

quiz_subject = st.text_input(
    "Enter subject",
    key="quiz_subject"
)

quiz_topic = st.text_input(
    "Enter topic for quiz",
    key="quiz_topic"
)

if st.button("Generate Quiz"):

    if quiz_subject and quiz_topic:

        prompt = f"""
Create exactly 5 multiple-choice questions.
Assign a suitable topic name to every question.

Subject: {quiz_subject}
Topic: {quiz_topic}

Return ONLY valid JSON in this format:
{{
    "questions": [
        {{
            "question": "Question text",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "answer": "Option A",
            "explanation": "Short explanation",
            "topic": "Topic name"
        }}
    ]
}}
"""

        with st.spinner("Generating your quiz..."):

            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt
                )

                quiz_data = json.loads(response.text)

                st.session_state.quiz_data = quiz_data
                st.session_state.quiz_submitted = False
                st.session_state.quiz_answers = {}

            except Exception as e:
                st.error(f"Quiz generation failed: {e}")

    else:
        st.warning("Please enter both subject and topic.")

# Display Quiz

if "quiz_data" in st.session_state:

    st.subheader("📚 Your Quiz")

    for i, question in enumerate(
        st.session_state.quiz_data["questions"]
    ):

        st.write(f"**Q{i+1}. {question['question']}**")

        selected = st.radio(
            "Choose your answer:",
            question["options"],
            key=f"quiz_question_{i}"
        )

        st.session_state.quiz_answers[i] = selected

    
if st.button("Submit Quiz"):

    score = 0
    topic_scores = {}

    for i, question in enumerate(
        st.session_state.quiz_data["questions"]
    ):

        topic = question["topic"]

        if topic not in topic_scores:
            topic_scores[topic] = {"correct": 0, "wrong": 0}

        if st.session_state.quiz_answers.get(i) == question["answer"]:
            score += 1
            topic_scores[topic]["correct"] += 1
        else:
            topic_scores[topic]["wrong"] += 1

    st.session_state.quiz_submitted = True
    st.session_state.quiz_score = score
    st.session_state.quiz_total = len(st.session_state.quiz_data["questions"])
    st.session_state.topic_scores = topic_scores


        
    if st.session_state.get("quiz_submitted", False):

        st.subheader("🎯 Your Quiz Result")

        score = st.session_state.quiz_score

        st.success(f"Your Score: {score}/5")

        for i, question in enumerate(
            st.session_state.quiz_data["questions"]
        ):

            st.write(f"**Q{i+1}. {question['question']}**")
            st.write(f"Correct Answer: {question['answer']}")
            st.write(f"Explanation: {question['explanation']}")


# Performance Analyzer

st.divider()

st.header("📊 Performance Analyzer")

st.write(
    "Analyze your quiz performance and discover "
    "your strengths and weaknesses."
)

if "quiz_score" in st.session_state:

    score = st.session_state.quiz_score
    total = st.session_state.quiz_total

    percentage = (score / total) * 100

    st.subheader("📈 Overall Quiz Performance")

    col1, col2, col3 = st.columns(3)

    col1.metric("Score", f"{score}/{total}")
    col2.metric("Percentage", f"{percentage:.1f}%")
    col3.metric("Accuracy", f"{percentage:.1f}%")

    st.subheader("📚 Topic-wise Performance")

    topic_scores = st.session_state.get("topic_scores", {})

    for topic, result in topic_scores.items():

        st.write(f"**{topic}**")
        st.write(f"Correct Answers: {result['correct']}")
        st.write(f"Wrong Answers: {result['wrong']}")

    weak_topics = []
    strong_topics = []

    for topic, result in topic_scores.items():

        if result["correct"] > result["wrong"]:
            strong_topics.append(topic)
        else:
            weak_topics.append(topic)

    
    st.subheader("💪 Strong Topics")

    if strong_topics:
        for topic in strong_topics:
            st.success(topic)
    else:
        st.info("No strong topics identified yet.")

    st.subheader("📌 Weak Topics")

    if weak_topics:
        for topic in weak_topics:
            st.warning(topic)
    else:
        st.info("No weak topics identified.")

    st.subheader("💡 AI Improvement Suggestions")

    if weak_topics:

        prompt = f"""
        A student has completed a quiz.

        Weak Topics: {weak_topics}
        Strong Topics: {strong_topics}
        Score: {score}/{total}

        Give:
        1. Improvement suggestions for weak topics.
        2. Simple ways to practice.
        3. Study tips to improve performance.

        Use simple language and bullet points.
        """

        if st.button("Generate Improvement Suggestions"):

            with st.spinner("Analyzing your performance..."):

                try:
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                    st.markdown(response.text)

                except Exception as e:
                    st.error(f"Suggestion generation failed: {e}")

        else:
            st.success("Great! No weak topics found. Keep practicing!")

    st.subheader("📅 Next Study Session Recommendations")

    if weak_topics:

        next_prompt = f"""
        A student has completed a quiz.

        Weak Topics: {weak_topics}
        Strong Topics: {strong_topics}
        Quiz Score: {score}/{total}

        Create a plan for the student's next study session.

        Include:
        1. Which topics to study first.
        2. How much time to spend on each topic.
        3. Practice activities.
        4. A short revision task.

        Use simple language and bullet points.
        """

    else:
        next_prompt = f"""
        A student scored {score}/{total} in a quiz.

        Create a short next study session plan
        to help the student improve further.

        Include revision and practice activities.
        Use simple bullet points.
        """

    if st.button("Generate Next Study Plan"):

        with st.spinner("Creating your next study plan..."):

            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=next_prompt
                )

                st.markdown(response.text)

            except Exception as e:
                st.error(f"Study plan generation failed: {e}")

else:
    st.info("Please generate and submit a quiz first.")