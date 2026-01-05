import bcrypt
import streamlit as st
from modules import database

def hash_password(password):
    """Hashes a password using bcrypt."""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password, hashed_password):
    """Checks a password against its hash."""
    return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))

def login_user(username, password):
    """Verifies credentials and returns user object if valid."""
    user = database.get_user_by_username(username)
    if user and check_password(password, user['password_hash']):
        return user
    return None

def register_user(username, password):
    """Registers a new user."""
    hashed = hash_password(password)
    return database.add_user(username, hashed)
