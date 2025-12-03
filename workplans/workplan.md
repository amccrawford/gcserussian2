
# Phased Workplan: Russian GCSE Oral Practice App

This document outlines the phased development plan for the Russian GCSE Oral Practice App. The project uses **Python**, **Streamlit**, **uv**, and **Google Gemini Models** (Flash, Flash Image, Pro Preview TTS).

**Goal:** Create a web-based tool that simulates the Pearson Edexcel Picture-based task.

---

## Phase 1: Project Setup & Core Architecture
**Objective:** Initialize the development environment, set up the project structure, and prove the basic application flow.

**Tasks:**
1.  **Environment Initialization:**
    *   Initialize project with `uv`.
    *   Create virtual environment and install dependencies: `streamlit`, `google-generativeai`, `python-dotenv`.
    *   Set up `.env` for API keys.
2.  **Data Layer:**
    *   Create a Python module `data_manager.py` to load and parse `data/themes.json`, `data/vocab.json`, and `data/example_questions.txt`.
    *   Implement a function to randomly select a `Topic` and `Subtopic`.
3.  **Basic UI Skeleton (Streamlit):**
    *   Create `app.py` with a multi-page or multi-step layout (using `st.session_state` to manage progress).
    *   **Step 1:** Display the selected "Topic" and "Subtopic".
    *   **Step 2:** Placeholder for "Image Display".
    *   **Step 3:** Placeholder for "Audio/Questions".
4.  **Testing:**
    *   Unit test for `data_manager.py` (ensure random selection works and data loads correctly).
    *   Verify Streamlit app runs and navigates between empty states.

**Deliverable:** A running Streamlit app that loads local data and displays a selected topic.

---

## Phase 2: Content Generation Engine
**Objective:** Integrate Gemini 2.5 Flash to generate the exam content (image prompts and questions).

**Tasks:**
1.  **Gemini Client Setup:**
    *   Create `ai_service.py` to handle Gemini API interactions.
2.  **Image Description & Question Generation:**
    *   Create a prompt in `ai_service.py` that takes the selected *Topic/Subtopic*.
    *   **Input:** Topic/Subtopic, relevant vocabulary list (from `vocab.json`), and reference styles (from `example_questions.txt`).
    *   **Output:** A JSON object containing:
        *   `image_description`: A detailed visual description for the image generator.
        *   `questions`: A list of 3-4 Russian questions (first one being "Describe this photo").
        *   `helper_phrases`: 3-4 relevant Russian phrases to help the student.
3.  **Integration:**
    *   Update `app.py` to call this generation function when a session starts.
    *   Display the generated text (questions and phrases) in the UI for debugging purposes.
4.  **Testing:**
    *   Verify the AI returns valid JSON with all required fields.
    *   Manual review of generated Russian questions for relevance and difficulty.

**Deliverable:** App that generates and displays unique text content (prompts/questions) for a random topic.

---

## Phase 3: Visuals (Image Generation)
**Objective:** Generate the visual stimulus using Gemini 2.5 Flash Image.

**Tasks:**
1.  **Image Generation Integration:**
    *   Add function to `ai_service.py` to call Gemini 2.5 Flash Image (example code from Gemini developer docs included in image_gen.py).
    *   Pass the `image_description` generated in Phase 2.
    *   Request size: 1024x1024.
2.  **UI Integration:**
    *   Update `app.py` to display the generated image prominently.
    *   Show the `helper_phrases` below/beside the image.
3.  **Testing:**
    *   Verify image load times and quality.
    *   Ensure the image matches the text description (visual consistency check).

**Deliverable:** App that displays a custom AI-generated image relevant to the chosen topic.

---

## Phase 4: Audio & Interactive Questions
**Objective:** Implement Text-to-Speech (TTS) for questions and basic audio interactions.

**Tasks:**
1.  **TTS Integration:**
    *   Add function to `ai_service.py` using **Gemini 2.5 Pro Preview TTS**.
    *   Generate audio files for each of the additional questions generated in Phase 2.
    *   Implement "Random Voice" selection if supported, or cycle through available Russian voices.
2.  **UI Interaction Design:**
    *   **Picture Task:** Add "Start Recording" button for the main picture description.
    *   **Follow-up Questions:**
        *   Hide text of the question by default.
        *   Add "Play Audio" button.
        *   Add "Reveal Text" toggle (for help).
        *   Add "Start Recording" button for the answer.
3.  **Testing:**
    *   Verify audio plays correctly in the browser.
    *   Verify UI flows (Play -> Listen -> Record).

**Deliverable:** Full interaction loop where students can see the image, hear questions, and reveal text.

---

## Phase 5: Recording & Analysis (The "Examiner")
**Objective:** Implement audio recording, transcription, and AI assessment.

**Tasks:**
1.  **Audio Recording Implementation:**
    *   Integrate a Streamlit audio recorder component (e.g., `st-audiorec` or similar library compatible with modern Streamlit).
    *   Ensure audio data is captured in a format compatible with Gemini (e.g., WAV/MP3).
2.  **The Analyser Function:**
    *   Create the `analyse_response` function in `ai_service.py`.
    *   **Inputs:** Image Prompt, Original Question (Russian), Student Audio File.
    *   **Prompt Engineering:** Instruct Gemini 2.5 Flash to act as an examiner.
    *   **Outputs (JSON):**
        *   `question_translation`: English translation of the question.
        *   `transcription`: Verbatim Russian transcription of student audio.
        *   `student_translation`: English translation of student response.
        *   `score`: Integer (0-10).
        *   `feedback`: Constructive paragraph.
3.  **Result Display:**
    *   After recording stops, send data to Analyser.
    *   Display a "Report Card" for that specific question immediately:
        *   Transcription vs. Translation.
        *   Score & Feedback.
4.  **Testing:**
    *   Test with various microphone inputs.
    *   Test with "bad" answers to ensure scoring is accurate (not always 10/10).

**Deliverable:** Fully functional practice loop with real-time feedback.

---

## Phase 6: Review & Polish
**Objective:** Save session data and refine the user experience.

**Tasks:**
1.  **Session Review:**
    *   Store all Q&A pairs, scores, and feedback in `st.session_state` (or a local JSON file for persistence).
    *   Create a "Summary" page at the end of the session displaying the image and all Q&A history.
2.  **UI/UX Polish:**
    *   Apply a clean design (Streamlit columns, containers, perhaps custom CSS).
    *   Add loading spinners/progress bars for AI generation steps.
3.  **End-to-End Testing:**
    *   Run through a full mock exam session.
    *   Verify API cost/latency handling (add caching where appropriate).

**Deliverable:** Final MVP ready for user testing.
