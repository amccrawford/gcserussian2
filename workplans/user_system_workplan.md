# Workplan: Lightweight User System & Exam History

## Objective
Implement a secure, lightweight user authentication system and a persistent, detailed exam history feature using SQLite. This will allow users to register, log in, and review past exam sessions in granular detail.

## Phase 1: Data Persistence Layer (SQLite)
**Goal:** Establish the database schema and connection logic.
1.  **Dependency Management:**
    *   No external database server required (using Python's built-in `sqlite3`).
    *   Add `bcrypt` to `pyproject.toml` for secure password hashing.
2.  **Database Module (`db_manager.py`):**
    *   Create a new module to handle all database interactions.
    *   **`init_db()`**: Function to create the database file (`app.db`) and tables.
    *   **Table `users`**:
        *   `id` (PK, Integer)
        *   `username` (Text, Unique, Not Null)
        *   `password_hash` (Text, Not Null)
        *   `created_at` (Timestamp)
    *   **Table `exam_sessions`** (The main record for a practice session):
        *   `id` (PK, Integer)
        *   `user_id` (FK to `users.id`)
        *   `topic` (Text)
        *   `timestamp` (Timestamp)
        *   `image_prompt` (Text) - The prompt used to generate the stimulus image.
        *   `total_score` (Integer) - Optional, aggregate score for easy sorting.
    *   **Table `exam_interactions`** (The details for each question):
        *   `id` (PK, Integer)
        *   `session_id` (FK to `exam_sessions.id`)
        *   `question_index` (Integer) - Order of the question (1-5).
        *   `question_ru` (Text) - Original question in Russian.
        *   `question_en` (Text) - English translation.
        *   `response_ru` (Text) - Transcript of student's response.
        *   `response_en` (Text) - English translation of response.
        *   `score` (Integer) - Score out of 10.
        *   `feedback` (Text) - Detailed feedback for this specific answer.

## Phase 2: Authentication Logic (Backend)
**Goal:** Implement secure user creation and verification functions.
1.  **Hashing:**
    *   Use `bcrypt` to hash passwords before storing them.
2.  **User Functions in `db_manager.py`:**
    *   **`register_user(username, password)`**: Hashes password, inserts into `users` table. Handles "username already exists" errors.
    *   **`authenticate_user(username, password)`**: Retrieves user by username, verifies password hash. Returns `user_id` (or User object) on success.

## Phase 3: User Interface Integration (Frontend)
**Goal:** Update Streamlit UI to handle login states.
1.  **Session State:**
    *   Initialize `st.session_state['user']` (default `None`) and `st.session_state['auth_status']` (default `False`).
2.  **Login/Register Views:**
    *   Modify `app.py` (or create `auth_ui.py`):
    *   If `st.session_state['auth_status']` is `False`:
        *   Display a clean container with tabs: **Login** | **Register**.
        *   **Login Tab**: Username/Password inputs -> Call `authenticate_user`. On success, update session state and rerun app.
        *   **Register Tab**: Username/Password inputs -> Call `register_user`. On success, auto-login or ask to login.
    *   If `st.session_state['auth_status']` is `True`:
        *   Show the main application.
        *   Add a **Sidebar User Widget**: "Welcome, {username}" with a **Logout** button.

## Phase 4: Exam History Feature
**Goal:** Save full details and allow users to review them.
1.  **Saving Results:**
    *   In `db_manager.py`, add `save_exam_session(...)`. This will perform a transaction:
        *   Insert into `exam_sessions` first to get the `session_id`.
        *   Loop through the questions and insert 5 rows into `exam_interactions`.
    *   In `app.py`, ensure all data (prompts, translations, etc.) is captured in `st.session_state` during the exam flow so it can be passed to the save function at the end.
2.  **Viewing History:**
    *   Add a new navigation mode: **"My History"**.
    *   **Master View**: List of sessions (Date | Topic | Score).
    *   **Detail View**: Clicking a session expands it to show the Image Prompt and a table/list of the 5 Q&A interactions with full translations and feedback.

## Phase 5: Testing & Refinement
1.  **Unit Tests:**
    *   Test DB relational integrity (cascades, FKs).
    *   Test detailed data saving/retrieval.
2.  **UI Polish:**
    *   Ensure the detailed history view is readable (expanders for long feedback).

## Next Steps
1.  Approve this workplan.
2.  Begin with Phase 1 & 2 (Database & Auth Backend).