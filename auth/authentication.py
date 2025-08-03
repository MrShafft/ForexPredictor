"""
Authentication system for Forex Trading Simulator
Handles user registration, login, and session management
"""

import hashlib
import json
import os
from datetime import datetime, timedelta
import streamlit as st

class AuthenticationSystem:
    def __init__(self):
        self.users_file = "auth/users.json"
        self.sessions_file = "auth/sessions.json"
        self.ensure_auth_files()
    
    def ensure_auth_files(self):
        """Ensure authentication files exist"""
        os.makedirs("auth", exist_ok=True)
        
        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w') as f:
                json.dump({}, f)
        
        if not os.path.exists(self.sessions_file):
            with open(self.sessions_file, 'w') as f:
                json.dump({}, f)
    
    def hash_password(self, password):
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def load_users(self):
        """Load users from file"""
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def save_users(self, users):
        """Save users to file"""
        with open(self.users_file, 'w') as f:
            json.dump(users, f, indent=2)
    
    def load_sessions(self):
        """Load active sessions"""
        try:
            with open(self.sessions_file, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def save_sessions(self, sessions):
        """Save sessions to file"""
        with open(self.sessions_file, 'w') as f:
            json.dump(sessions, f, indent=2)
    
    def register_user(self, username, password, email, full_name):
        """Register a new user"""
        users = self.load_users()
        
        if username in users:
            return False, "Username already exists"
        
        # Check if email already exists
        for user_data in users.values():
            if user_data.get('email') == email:
                return False, "Email already registered"
        
        # Create new user
        users[username] = {
            'password_hash': self.hash_password(password),
            'email': email,
            'full_name': full_name,
            'created_at': datetime.now().isoformat(),
            'last_login': None,
            'is_active': True,
            'login_attempts': 0,
            'locked_until': None
        }
        
        self.save_users(users)
        return True, "User registered successfully"
    
    def authenticate_user(self, username, password):
        """Authenticate user login"""
        users = self.load_users()
        
        if username not in users:
            return False, "Invalid username or password"
        
        user = users[username]
        
        # Check if account is locked
        if user.get('locked_until'):
            lock_time = datetime.fromisoformat(user['locked_until'])
            if datetime.now() < lock_time:
                remaining = lock_time - datetime.now()
                return False, f"Account locked. Try again in {remaining.seconds // 60} minutes"
            else:
                # Unlock account
                user['locked_until'] = None
                user['login_attempts'] = 0
        
        # Check if account is active
        if not user.get('is_active', True):
            return False, "Account is deactivated"
        
        # Verify password
        if user['password_hash'] != self.hash_password(password):
            # Increment login attempts
            user['login_attempts'] = user.get('login_attempts', 0) + 1
            
            # Lock account after 5 failed attempts
            if user['login_attempts'] >= 5:
                user['locked_until'] = (datetime.now() + timedelta(minutes=30)).isoformat()
                self.save_users(users)
                return False, "Account locked due to multiple failed attempts. Try again in 30 minutes"
            
            self.save_users(users)
            return False, f"Invalid username or password. {5 - user['login_attempts']} attempts remaining"
        
        # Successful login
        user['last_login'] = datetime.now().isoformat()
        user['login_attempts'] = 0
        user['locked_until'] = None
        self.save_users(users)
        
        return True, "Login successful"
    
    def create_session(self, username):
        """Create a user session"""
        sessions = self.load_sessions()
        session_id = hashlib.md5(f"{username}{datetime.now()}".encode()).hexdigest()
        
        sessions[session_id] = {
            'username': username,
            'created_at': datetime.now().isoformat(),
            'last_activity': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(hours=24)).isoformat()
        }
        
        self.save_sessions(sessions)
        return session_id
    
    def validate_session(self, session_id):
        """Validate if session is still active"""
        if not session_id:
            return False, None
        
        sessions = self.load_sessions()
        
        if session_id not in sessions:
            return False, None
        
        session = sessions[session_id]
        expires_at = datetime.fromisoformat(session['expires_at'])
        
        if datetime.now() > expires_at:
            # Session expired
            del sessions[session_id]
            self.save_sessions(sessions)
            return False, None
        
        # Update last activity
        session['last_activity'] = datetime.now().isoformat()
        self.save_sessions(sessions)
        
        return True, session['username']
    
    def logout_user(self, session_id):
        """Logout user and invalidate session"""
        sessions = self.load_sessions()
        if session_id in sessions:
            del sessions[session_id]
            self.save_sessions(sessions)
        return True
    
    def get_user_info(self, username):
        """Get user information"""
        users = self.load_users()
        if username in users:
            user_info = users[username].copy()
            # Don't return password hash
            user_info.pop('password_hash', None)
            return user_info
        return None
    
    def change_password(self, username, old_password, new_password):
        """Change user password"""
        users = self.load_users()
        
        if username not in users:
            return False, "User not found"
        
        user = users[username]
        
        # Verify old password
        if user['password_hash'] != self.hash_password(old_password):
            return False, "Current password is incorrect"
        
        # Update password
        user['password_hash'] = self.hash_password(new_password)
        self.save_users(users)
        
        return True, "Password changed successfully"
    
    def update_user_profile(self, username, email=None, full_name=None):
        """Update user profile information"""
        users = self.load_users()
        
        if username not in users:
            return False, "User not found"
        
        user = users[username]
        
        if email:
            # Check if email is already used by another user
            for other_username, other_user in users.items():
                if other_username != username and other_user.get('email') == email:
                    return False, "Email already in use"
            user['email'] = email
        
        if full_name:
            user['full_name'] = full_name
        
        self.save_users(users)
        return True, "Profile updated successfully"
    
    def get_active_sessions_count(self, username):
        """Get number of active sessions for user"""
        sessions = self.load_sessions()
        count = 0
        
        for session in sessions.values():
            if session['username'] == username:
                expires_at = datetime.fromisoformat(session['expires_at'])
                if datetime.now() <= expires_at:
                    count += 1
        
        return count
    
    def cleanup_expired_sessions(self):
        """Remove expired sessions"""
        sessions = self.load_sessions()
        current_time = datetime.now()
        
        expired_sessions = []
        for session_id, session in sessions.items():
            expires_at = datetime.fromisoformat(session['expires_at'])
            if current_time > expires_at:
                expired_sessions.append(session_id)
        
        for session_id in expired_sessions:
            del sessions[session_id]
        
        if expired_sessions:
            self.save_sessions(sessions)
        
        return len(expired_sessions)

def show_login_page(auth_system):
    """Display login page"""
    st.title("🔐 Forex Trading Simulator - Login")
    
    # Create tabs for login and registration
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.subheader("Login to Your Account")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            remember_me = st.checkbox("Remember me")
            submit_button = st.form_submit_button("Login")
            
            if submit_button:
                if username and password:
                    success, message = auth_system.authenticate_user(username, password)
                    
                    if success:
                        session_id = auth_system.create_session(username)
                        st.session_state['session_id'] = session_id
                        st.session_state['username'] = username
                        st.session_state['authenticated'] = True
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)
                else:
                    st.error("Please enter both username and password")
    
    with tab2:
        st.subheader("Create New Account")
        
        with st.form("register_form"):
            new_username = st.text_input("Username", key="reg_username")
            new_email = st.text_input("Email", key="reg_email")
            new_full_name = st.text_input("Full Name", key="reg_full_name")
            new_password = st.text_input("Password", type="password", key="reg_password")
            confirm_password = st.text_input("Confirm Password", type="password", key="reg_confirm")
            agree_terms = st.checkbox("I agree to the terms and conditions")
            register_button = st.form_submit_button("Register")
            
            if register_button:
                if not all([new_username, new_email, new_full_name, new_password, confirm_password]):
                    st.error("Please fill in all fields")
                elif new_password != confirm_password:
                    st.error("Passwords do not match")
                elif len(new_password) < 8:
                    st.error("Password must be at least 8 characters long")
                elif not agree_terms:
                    st.error("Please agree to the terms and conditions")
                else:
                    success, message = auth_system.register_user(
                        new_username, new_password, new_email, new_full_name
                    )
                    
                    if success:
                        st.success(message)
                        st.info("You can now login with your new account")
                    else:
                        st.error(message)

def show_user_profile(auth_system, username):
    """Display user profile management"""
    st.subheader("👤 User Profile")
    
    user_info = auth_system.get_user_info(username)
    
    if user_info:
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Account Information:**")
            st.write(f"Username: {username}")
            st.write(f"Full Name: {user_info.get('full_name', 'Not set')}")
            st.write(f"Email: {user_info.get('email', 'Not set')}")
            st.write(f"Member since: {user_info.get('created_at', 'Unknown')[:10]}")
            if user_info.get('last_login'):
                st.write(f"Last login: {user_info.get('last_login')[:19]}")
        
        with col2:
            st.write("**Session Information:**")
            active_sessions = auth_system.get_active_sessions_count(username)
            st.write(f"Active sessions: {active_sessions}")
            
            if st.button("Logout", use_container_width=True):
                auth_system.logout_user(st.session_state.get('session_id'))
                st.session_state.clear()
                st.success("Logged out successfully")
                st.rerun()
        
        # Profile update form
        st.subheader("Update Profile")
        with st.form("profile_update"):
            new_email = st.text_input("Email", value=user_info.get('email', ''))
            new_full_name = st.text_input("Full Name", value=user_info.get('full_name', ''))
            update_profile = st.form_submit_button("Update Profile")
            
            if update_profile:
                success, message = auth_system.update_user_profile(username, new_email, new_full_name)
                if success:
                    st.success(message)
                    st.rerun()
                else:
                    st.error(message)
        
        # Password change form
        st.subheader("Change Password")
        with st.form("password_change"):
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_new_password = st.text_input("Confirm New Password", type="password")
            change_password = st.form_submit_button("Change Password")
            
            if change_password:
                if not all([current_password, new_password, confirm_new_password]):
                    st.error("Please fill in all password fields")
                elif new_password != confirm_new_password:
                    st.error("New passwords do not match")
                elif len(new_password) < 8:
                    st.error("New password must be at least 8 characters long")
                else:
                    success, message = auth_system.change_password(username, current_password, new_password)
                    if success:
                        st.success(message)
                    else:
                        st.error(message)

def require_authentication():
    """Decorator function to require authentication"""
    if 'auth_system' not in st.session_state:
        st.session_state.auth_system = AuthenticationSystem()
    
    auth_system = st.session_state.auth_system
    
    # Cleanup expired sessions
    auth_system.cleanup_expired_sessions()
    
    # Check if user is authenticated
    session_id = st.session_state.get('session_id')
    valid_session, username = auth_system.validate_session(session_id)
    
    if not valid_session:
        # Show login page
        show_login_page(auth_system)
        return False, None, None
    
    # Update session state
    st.session_state['authenticated'] = True
    st.session_state['username'] = username
    
    return True, username, auth_system