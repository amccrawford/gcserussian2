# Russian GCSE Oral Practice App (Project RussianV2)

## Project Overview
This project aims to build a web-based application to help students practice for the **Pearson Edexcel GCSE Russian oral exam**, specifically the **Picture-based task**.

The app simulates the exam experience by:
1.  Randomly selecting a topic from the official GCSE syllabus.
2.  Generating a unique image and relevant questions using Generative AI.
3.  Recording user responses (speech-to-text).
4.  Providing AI-driven feedback, scoring (0-10), and corrections based on GCSE criteria (Communication, Accuracy, Pronunciation).

## Technology Stack (Planned)
*   **Language:** Python
*   **Environment Management:** `uv`
*   **Web Framework:** Streamlit (for a lightweight, clean UI)
*   **AI Models:**
    *   **Gemini 2.5 Flash:** Text generation (prompts, questions) and Student Response Analysis.
    *   **Gemini 2.5 Flash Image:** Image generation for the visual task.
    *   **Gemini 2.5 Pro Preview TTS:** Text-to-Speech for reading questions to the student.

## Directory Structure

### `data/`
Contains the static datasets used to drive the application logic and content generation.
*   **`themes.json`**: Hierarchical list of official GCSE themes, topics, and subtopics. Also links topics to relevant vocabulary categories.
*   **`vocab.json`**: Comprehensive dictionary mapping English words to Russian, categorized for specific topic retrieval.
*   **`example_questions.txt`**: A reference file containing example questions for various topics to guide the AI in maintaining the correct difficulty level and style.

### `workplans/`
*   **`Brief.txt`**: The core requirements document outlining the user journey, technical requirements, and detailed analysis prompts.

## Development Status
**Current Phase: Planning & Initialization**
The project currently consists of the core data assets and the design brief. No application code or environment configuration has been initialized yet.

## Getting Started
1.  **Install Dependencies:**
    ```bash
    uv sync
    ```
2.  **Run the App:**
    ```bash
    uv run streamlit run app.py
    ```
3.  **Run Tests:**
    ```bash
    uv run pytest
    ```
