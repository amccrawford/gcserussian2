# Workplan: Admin Roles & User Approval System

## Objective
Implement a role-based access control system with an approval workflow.
- **Roles:** 'admin' and 'user'.
- **Workflow:** New users register as 'user' with `is_approved=0`. An admin must approve them before they can log in.
- **Initial Admin:** Hardcoded creation of "alexander" with password "magicman43" if not exists.

## Phase 1: Database Schema Updates (`db_manager.py`)
1.  **Modify `users` Table**:
    - Add `role` (TEXT, default 'user').
    - Add `is_approved` (INTEGER, default 0).
    - **Migration Strategy**: Since we are using SQLite without a migration tool (like Alembic), we will update `init_db` to check for these columns and add them if missing, or simply recreate the table if data loss is acceptable (for this prototype, we'll try to ALTER TABLE to preserve data).
2.  **Seed Initial Admin**:
    - In `init_db`, check if user "alexander" exists.
    - If not, create him with `role='admin'` and `is_approved=1`.
3.  **Update `register_user`**:
    - Ensure new users get `role='user'` and `is_approved=0` by default.
4.  **Update `authenticate_user`**:
    - Return `role` and `is_approved` status along with ID.
    - **Logic Change**: Return specific error messages or codes if password is correct but account is not approved.
5.  **New Admin Functions**:
    - `get_pending_users()`: Returns list of unapproved users.
    - `approve_user(user_id)`: Sets `is_approved=1`.
    - `delete_user(user_id)`: Optional, but good for spam.

## Phase 2: Authentication UI Updates (`app.py`)
1.  **Update `init_session_state`**:
    - Add `st.session_state.role` (default None).
2.  **Update `render_login_form`**:
    - Handle the new return values from `authenticate_user`.
    - If `is_approved` is False, show an error: "Account pending approval. Please contact an administrator."
    - If success, store `role` in session state.

## Phase 3: Admin Interface (`app.py`)
1.  **Admin Dashboard**:
    - Create `render_admin_interface()` function.
    - List pending users in a table.
    - Add "Approve" button next to each.
2.  **Navigation**:
    - In `render_main_app_content` or Sidebar:
    - If `st.session_state.role == 'admin'`, add "Admin Panel" to the navigation (or `app_mode` radio).

## Phase 4: Testing
1.  Register a new user -> Verify login fails with "Pending".
2.  Login as "alexander" -> Verify admin panel visibility.
3.  Approve the new user -> Verify new user can now login.
