import db_manager 

# Call init_db once at the start of the application
db_manager.init_db()

import streamlit as st
import data_manager
import ai_service
from streamlit_mic_recorder import mic_recorder
import random
import statistics

# Import disabled for now to ensure stability
# from st_audiorec import st_audiorec 

def init_session_state():
    if 'session_status' not in st.session_state:
        st.session_state.session_status = 'setup' # setup, active, review
    if 'current_task' not in st.session_state:
        st.session_state.current_task = None
    if 'generated_content' not in st.session_state:
        st.session_state.generated_content = None
    if 'audio_map' not in st.session_state:
        st.session_state.audio_map = {}
    if 'generated_image' not in st.session_state: 
        st.session_state.generated_image = None
    if 'analysis_map' not in st.session_state:
        st.session_state.analysis_map = {}
    if 'current_voice_id' not in st.session_state:
        st.session_state.current_voice_id = None
    
    # --- Authentication State ---
    if 'auth_status' not in st.session_state:
        st.session_state.auth_status = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'exam_saved' not in st.session_state:
        st.session_state.exam_saved = False
    if 'app_mode' not in st.session_state: # New session state for navigation
        st.session_state.app_mode = 'Practice'
    if 'analyzing_indices' not in st.session_state:
        st.session_state.analyzing_indices = set()

def reset_exam():
    st.session_state.current_task = None
    st.session_state.generated_content = None
    st.session_state.audio_map = {}
    st.session_state.generated_image = None
    st.session_state.analysis_map = {}
    st.session_state.session_status = 'setup'
    st.session_state.exam_saved = False # Reset exam_saved on full exam reset

def generate_new_task():
    try:
        with st.status("Preparing new exam task...", expanded=True) as status:
            # 1. Select Topic/Subtopic
            st.write("🎲 Selecting random topic from syllabus...")
            selection = data_manager.get_random_selection()
            st.session_state.current_task = selection
            st.session_state.analysis_map = {} # Reset analysis
            st.session_state.audio_map = {} # Reset audio
            st.session_state.current_voice_id = random.choice(ai_service.VOICE_IDS)
            st.session_state.exam_saved = False # Ensure exam_saved is False for new task
            st.write(f"✅ Selected: **{selection['topic']}**")
            
            # 2. Get Vocab
            vocab = data_manager.get_vocab_for_categories(selection['vocab_categories'])
            
            # 3. Generate Content via AI
            st.write("🤖 Calling **Gemini 2.5 Flash** for questions & helper phrases...")
            content = ai_service.generate_exam_content(
                selection['topic'], 
                selection['subtopic'], 
                vocab
            )
            st.session_state.generated_content = content
            st.write("✅ Exam content generated.")
            
            # 4. Generate Image via AI
            st.write("🎨 Calling **Replicate (Flux Schnell)** for image generation...")
            generated_image = ai_service.generate_image(content['image_description'])
            st.session_state.generated_image = generated_image
            if generated_image:
                st.write("✅ Image received.")
            else:
                st.warning("⚠️ Image generation failed (check logs/credits).")

            status.update(label="Task Ready!", state="complete", expanded=False)

        st.session_state.session_status = 'active'
        st.rerun()
    except Exception as e:
        st.error(f"Error generating task: {e}")

def render_exam_interface():
    task = st.session_state.current_task
    content = st.session_state.generated_content
    image = st.session_state.generated_image
    selected_voice = st.session_state.current_voice_id
    
    # Header
    st.info(f"**Theme:** {task['theme']} | **Topic:** {task['topic']} | **Subtopic:** {task['subtopic']}")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("📸 Image")
        if image:
            st.image(image, caption="Generated Image", width='stretch')
        else:
            st.warning("Image could not be generated.")
        
        with st.expander("Show Description Prompt"):
            st.markdown(f"_{content.get('image_description', 'No description available')}_")
        
        phrases = content.get('helper_phrases', [])
        if phrases:
            st.markdown("#### 💡 Helper Phrases")
            for phrase in phrases:
                st.markdown(f"- {phrase}")

    with col2:
        st.subheader("🗣️ Oral Exam Interaction")
        questions = content.get('questions', [])
        
        # Loop through questions
        for i, q in enumerate(questions):
            idx = i + 1
            
            # Container for each question
            with st.container(border=True):
                st.markdown(f"**Question {idx}**")
                
                if idx == 1:
                    # Question 1: Text only, NO Audio
                    st.markdown(f"**{q['ru']}**")
                else:
                    # Questions 2-5: Audio, Text Hidden
                    
                    # Check if previous question was analyzed (or skipped, though skipping isn't really supported yet)
                    previous_analyzed = (i - 1) in st.session_state.analysis_map
                    
                    if previous_analyzed:
                        # Audio Generation Logic
                        if i not in st.session_state.audio_map:
                             with st.spinner(f"Examiner is preparing Question {idx}..."):
                                audio_bytes = ai_service.generate_audio(q['ru'], selected_voice)
                                if audio_bytes:
                                    st.session_state.audio_map[i] = audio_bytes
                        
                        # Display Audio Player
                        audio_bytes = st.session_state.audio_map.get(i)
                        if audio_bytes:
                            st.audio(audio_bytes, format='audio/mp3')
                        else:
                            st.warning("Audio could not be generated.")

                        # Reveal Text Logic
                        if st.toggle(f"Reveal Text (Q{idx})", key=f"reveal_{i}"):
                            st.markdown(f"**{q['ru']}**")
                        else:
                            st.markdown("*[Text Hidden - Listen to the audio]*")
                            
                    else:
                        st.info("Complete the previous question to proceed.")
                        continue # Stop rendering further questions

                st.markdown("---")
                
                # Recorder
                audio_key = f"rec_{i}"
                audio_data = mic_recorder(
                    start_prompt="🎤 Record Answer",
                    stop_prompt="⏹️ Stop Recording",
                    key=audio_key
                )
                
                # Analysis Logic
                # We check if audio_data exists and if it's new (or not yet analyzed)
                if audio_data:
                    current_audio_len = len(audio_data['bytes'])
                    # Check if we already analyzed this specific audio length for this question
                    prev_len = st.session_state.analysis_map.get(f"len_{i}", 0)
                    
                    # Trigger analysis ONLY if:
                    # 1. We have new audio (length changed)
                    # 2. AND we are not currently analyzing this specific question (avoid re-entry during spinner rerun)
                    if current_audio_len != prev_len and i not in st.session_state.analyzing_indices:
                         
                         # Mark as analyzing to prevent duplicate triggers
                         st.session_state.analyzing_indices.add(i)
                         
                         # Force a rerun to show the spinner immediately and block other logic
                         st.rerun()

                    # If we are marked as analyzing, do the work
                    if i in st.session_state.analyzing_indices:
                        with st.spinner("Analyzing your response..."):
                            try:
                                result = ai_service.analyse_response(q['ru'], audio_data['bytes'])
                                st.session_state.analysis_map[i] = result
                                st.session_state.analysis_map[f"len_{i}"] = current_audio_len
                            finally:
                                # Always clean up state
                                st.session_state.analyzing_indices.discard(i)
                                st.rerun()

                # Display Analysis
                if i in st.session_state.analysis_map and i not in st.session_state.analyzing_indices:
                    res = st.session_state.analysis_map[i]
                    
                    if 'error' in res and res['error']:
                         st.error(res['feedback'])
                    else:
                        score = res.get('score', 0)
                        score_color = "green" if score >= 7 else "orange" if score >= 4 else "red"
                        st.markdown(f"**Score:** :{score_color}[**{score}/10**]")
                        
                        with st.expander("See Analysis", expanded=True):
                            st.markdown(f"**🗣️ You said:** _{res.get('transcription', '')}_")
                            st.markdown(f"**🇬🇧 Meaning:** {res.get('translation', '')}")
                            st.info(f"**🤖 Examiner Feedback:** {res.get('feedback', '')}")

        # End Exam Button
        st.divider()
        # Only show Finish button if at least one question is answered
        if len(st.session_state.analysis_map) > 0:
            if st.button("🏁 Finish Exam & Review", type="primary", width='stretch'):
                st.session_state.session_status = 'review'
                st.rerun()

def render_summary_interface():
    st.balloons()
    st.header("📝 Exam Summary")
    
    task = st.session_state.current_task
    image = st.session_state.generated_image
    analysis_map = st.session_state.analysis_map
    questions = st.session_state.generated_content.get('questions', []) # These are now dicts {ru: "", en: ""}
    
    # Calculate Overall Score
    scores = [res['score'] for k, res in analysis_map.items() if isinstance(k, int) and 'score' in res]
    avg_score = statistics.mean(scores) if scores else 0
    
    col1, col2 = st.columns([1, 3])
    
    with col1:
        if image:
            st.image(image, caption="Exam Image", width='stretch')
        st.metric("Overall Score", f"{avg_score:.1f}/10")
        
        # --- Exam Saving Logic ---
        if st.session_state.auth_status and not st.session_state.exam_saved:
            if st.session_state.user_id:
                try:
                    # Prepare interactions data
                    interactions_to_save = []
                    for i, q_dict in enumerate(questions):
                        res = analysis_map.get(i, {}) # Get analysis result, or empty dict if not answered
                        interactions_to_save.append({
                            "question_index": i + 1,
                            "question_ru": q_dict['ru'],
                            "question_en": q_dict['en'],
                            "response_ru": res.get('transcription', ''),
                            "response_en": res.get('translation', ''),
                            "score": res.get('score', 0),
                            "feedback": res.get('feedback', 'Not answered') # Default feedback if not answered
                        })
                    
                    success, message = db_manager.save_exam_session(
                        user_id=st.session_state.user_id,
                        topic=task['topic'],
                        image_prompt=st.session_state.generated_content.get('image_description', ''),
                        total_score=int(avg_score), # Cast to int for DB
                        interactions=interactions_to_save
                    )
                    if success:
                        st.success("Exam results saved to your history!")
                        st.session_state.exam_saved = True
                    else:
                        st.error(f"Failed to save exam results: {message}")
                except Exception as e:
                    st.error(f"An unexpected error occurred while saving exam: {e}")
            else:
                st.warning("Log in to save your exam results.")
        elif st.session_state.auth_status and st.session_state.exam_saved:
            st.info("Exam results already saved.")
        
        # Reset exam_saved status when starting a new exam
        if st.button("🔄 Start New Exam"):
            st.session_state.exam_saved = False # Reset for new exam
            reset_exam()
            st.rerun()

    with col2:
        st.subheader("Question Breakdown")
        
        for i, q in enumerate(questions):
            if i in analysis_map:
                res = analysis_map[i]
                with st.container(border=True):
                    st.markdown(f"**Q{i+1}: {q['ru']}**")
                    st.markdown(f"**Your Answer:** _{res.get('transcription', 'N/A')}_")
                    st.markdown(f"**Feedback:** {res.get('feedback', 'N/A')}")
                    st.markdown(f"**Score:** {res.get('score', 0)}/10")
            else:
                 with st.container(border=True):
                    st.markdown(f"**Q{i+1}: {q['ru']}**")
                    st.markdown("*Not answered*")

# --- New Authentication UI Functions ---
def render_login_form():
    with st.form("login_form"):
        st.subheader("Login")
        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        if st.form_submit_button("Login"):
            user_id, username_returned, role, is_approved = db_manager.authenticate_user(username, password)
            if user_id:
                if is_approved == 1:
                    st.session_state.auth_status = True
                    st.session_state.user_id = user_id
                    st.session_state.username = username_returned
                    st.session_state.role = role
                    st.success(f"Welcome back, {username_returned}!")
                    st.rerun()
                else:
                    st.warning("Your account is pending approval. Please contact an administrator.")
            else:
                st.error("Invalid username or password.")

def render_registration_form():
    with st.form("registration_form"):
        st.subheader("Register")
        new_username = st.text_input("Choose a Username", key="register_username")
        new_password = st.text_input("Choose a Password", type="password", key="register_password")
        confirm_password = st.text_input("Confirm Password", type="password", key="confirm_password")
        if st.form_submit_button("Register"):
            if new_password != confirm_password:
                st.error("Passwords do not match.")
            elif not new_username or not new_password:
                st.error("Username and password cannot be empty.")
            else:
                success, message = db_manager.register_user(new_username, new_password)
                if success:
                    st.success(message + " Please log in.")
                    # Optionally, auto-login after successful registration
                    # user_id, username_returned = db_manager.authenticate_user(new_username, new_password)
                    # if user_id:
                    #     st.session_state.auth_status = True
                    #     st.session_state.user_id = user_id
                    #     st.session_state.username = username_returned
                    #     st.rerun()
                else:
                    st.error(message)

def render_admin_interface():
    st.header("🛠️ Admin Panel")
    st.subheader("Pending User Approvals")
    
    pending_users = db_manager.get_pending_users()
    
    if not pending_users:
        st.info("No users pending approval.")
    else:
        for user in pending_users:
            col1, col2, col3 = st.columns([2, 2, 1])
            with col1:
                st.write(f"**Username:** {user['username']}")
            with col2:
                st.write(f"**Joined:** {user['created_at']}")
            with col3:
                if st.button("Approve", key=f"approve_{user['id']}"):
                    if db_manager.approve_user(user['id']):
                        st.success(f"User '{user['username']}' approved.")
                        st.rerun()
                    else:
                        st.error("Failed to approve user.")
            st.divider()

def render_history_interface():
    st.header(f"📚 Exam History for {st.session_state.username}")

    user_history = db_manager.get_user_history(st.session_state.user_id)

    if not user_history:
        st.info("No exam history found. Start a practice session to save your results!")
        return

    for i, session_data in enumerate(user_history):
        session = session_data['session']
        interactions = session_data['interactions']

        with st.expander(f"**{session['timestamp']}** - **{session['topic']}** (Score: {session['total_score']:.1f}/10)", expanded=False):
            st.subheader("Session Details")
            st.markdown(f"**Image Prompt:** _{session['image_prompt']}_")
            st.markdown(f"**Overall Score:** {session['total_score']:.1f}/10") 
            
            st.markdown("---")
            st.subheader("Questions & Responses")
            
            for interaction in interactions:
                with st.container(border=True):
                    st.markdown(f"**Question {interaction['question_index']}**")
                    st.markdown(f"**Русский:** {interaction['question_ru']}")
                    st.markdown(f"**English:** {interaction['question_en']}")
                    st.markdown(f"**Your Response (Русский):** _{interaction['response_ru']}_")
                    st.markdown(f"**Your Response (English):** {interaction['response_en']}")
                    st.markdown(f"**Score:** {interaction['score']}/10")
                    st.info(f"**Feedback:** {interaction['feedback']}")
                    st.markdown("---")

def render_main_app_content():
    # Main Routing
    if st.session_state.app_mode == 'Practice':
        if st.session_state.session_status == 'setup':
            st.markdown(
                """
                ### Welcome to Russian GCSE V2 🇷🇺
                
                **Instructions:**
                1. Click **Generate New Task** in the sidebar to begin.
                2. A random topic will be selected from the GCSE syllabus.
                3. An AI-generated image will appear.
                4. Answer the questions as if you are in the real exam.
                """
            )
        
        elif st.session_state.session_status == 'active':
            render_exam_interface()
            
        elif st.session_state.session_status == 'review':
            render_summary_interface()
    
    elif st.session_state.app_mode == 'History':
        render_history_interface()
        
    elif st.session_state.app_mode == 'Admin':
        render_admin_interface()

def main():
    st.set_page_config(page_title="Russian GCSE Oral Practice", page_icon="🇷🇺", layout="wide")
    
    st.title("🇷🇺 Russian GCSE Oral Practice")

    init_session_state()

    # Sidebar
    with st.sidebar:
        st.header("Control Panel")
        if st.session_state.auth_status:
            st.write(f"Logged in as: **{st.session_state.username}**")
            if st.session_state.role == 'admin':
                 st.badge("Admin")
            
            # App Mode selection
            # Determine available modes based on role
            modes = ['Practice', 'History']
            if st.session_state.role == 'admin':
                modes.append('Admin')
            
            app_mode = st.radio(
                "Choose a mode:",
                modes,
                key="app_mode_radio"
            )
            st.session_state.app_mode = app_mode # Update session state

            if st.session_state.app_mode == 'Practice':
                if st.button("🆕 Generate New Task", type="primary"):
                    generate_new_task()
            
            if st.button("🚪 Logout"):
                st.session_state.auth_status = False
                st.session_state.user_id = None
                st.session_state.username = None
                st.session_state.role = None # Reset role
                st.session_state.session_status = 'setup' # Reset app state
                st.session_state.app_mode = 'Practice' # Reset to practice mode
                st.rerun()
        else:
            st.info("Please Login or Register to use the app.")
        

    # Main Content Area
    if st.session_state.auth_status:
        render_main_app_content()
    else:
        # Show login/registration forms
        tab1, tab2 = st.tabs(["Login", "Register"])
        with tab1:
            render_login_form()
        with tab2:
            render_registration_form()

if __name__ == "__main__":
    main()
