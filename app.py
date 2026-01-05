import streamlit as st
import time
from modules import database, auth

# Page Config
st.set_page_config(page_title="Summarization Platform", layout="wide")

# Initialize DB
if 'db_initialized' not in st.session_state:
    database.init_db()
    st.session_state['db_initialized'] = True

# Session State for User
if 'user' not in st.session_state:
    st.session_state['user'] = None

def main():
    if st.session_state['user']:
        show_dashboard()
    else:
        show_auth_page()

def show_auth_page():
    st.title("📚 Intelligent Book Summarization")
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        st.subheader("Login")
        login_user = st.text_input("Username", key="login_user")
        login_pass = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login"):
            user = auth.login_user(login_user, login_pass)
            if user:
                st.session_state['user'] = user
                st.success(f"Welcome back, {user['username']}!")
                time.sleep(1)
                st.rerun()
            else:
                st.error("Invalid username or password")

    with tab2:
        st.subheader("Sign Up")
        new_user = st.text_input("Username", key="new_user")
        new_pass = st.text_input("Password", type="password", key="new_pass")
        confirm_pass = st.text_input("Confirm Password", type="password", key="confirm_pass")
        
        if st.button("Create Account"):
            if new_pass != confirm_pass:
                st.error("Passwords do not match")
            elif len(new_pass) < 6:
                st.error("Password must be at least 6 characters")
            else:
                if auth.register_user(new_user, new_pass):
                    st.success("Account created! Please login.")
                else:
                    st.error("Username already exists.")

def show_dashboard():
    user = st.session_state['user']
    
    # Sidebar
    st.sidebar.title(f"User: {user['username']}")
    if st.sidebar.button("Logout"):
        st.session_state['user'] = None
        st.rerun()
    
    st.sidebar.divider()
    page = st.sidebar.radio("Navigation", ["My Books", "Upload New Book", "Search"])
    
    st.title("Dashboard")
    
    if page == "My Books":
        show_my_books(user['id'])
    elif page == "Upload New Book":
        show_upload_page(user['id'])
    elif page == "Search":
        show_search_page(user['id'])

def show_my_books(user_id):
    st.subheader("My Library")
    books = database.get_user_books(user_id)
    if not books:
        st.info("No books uploaded yet. Go to 'Upload New Book' to get started.")
    else:
        for book in books:
            col1, col2 = st.columns([0.9, 0.1])
            with col1:
                with st.expander(f"{book['title']} by {book['author'] or 'Unknown'}"):
                    st.write(f"Uploaded: {book['upload_date']}")
                    
                    # Check for existing summary
                    summary = database.get_summary_for_book(book['id'])
                    
                    if summary:
                        st.success("Summary Available!")
                        st.text_area("Summary", summary['summary_text'], height=200, disabled=True, key=f"summary_view_{book['id']}")
                        st.download_button("Download Summary", summary['summary_text'], file_name=f"{book['title']}_summary.txt", key=f"dn_btn_{book['id']}")
                    else:
                        st.warning("No summary yet.")
                        if st.button("Generate Summary", key=f"gen_{book['id']}"):
                            with st.spinner("Generating summary... This may take a while for large books."):
                                try:
                                    from modules import summarizer
                                    full_summary = summarizer.summarize_text(book['content'])
                                    database.save_summary(book['id'], full_summary, summarizer.MODEL_NAME)
                                    st.success("Summary Generated!")
                                    time.sleep(1)
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error during summarization: {e}")
            with col2:
                if st.button("🗑️", key=f"del_{book['id']}", help="Delete Book"):
                    database.delete_book(book['id'])
                    st.success("Deleted!")
                    time.sleep(0.5)
                    st.rerun()

def show_search_page(user_id):
    st.subheader("Search Library")
    query = st.text_input("Search by Title or Author")
    if query:
        books = database.search_books(user_id, query)
        if books:
            for book in books:
                 st.write(f"**{book['title']}** by {book['author']}")
                 # Minimal view for search results, could duplicate the expander logic or just link
                 with st.expander("View Content Snippet"):
                     st.text(book['content'][:500] + "...")
        else:
            st.info("No matches found.")

def show_upload_page(user_id):
    st.subheader("Upload a Book")
    uploaded_file = st.file_uploader("Choose a TXT or PDF file", type=["txt", "pdf"])
    
    title = st.text_input("Book Title")
    author = st.text_input("Author")
    
    if st.button("Upload & Process"):
        if uploaded_file and title:
            content = ""
            try:
                if uploaded_file.type == "text/plain":
                    content = uploaded_file.read().decode("utf-8")
                elif uploaded_file.type == "application/pdf":
                    from modules import utils
                    # Read bytes
                    file_bytes = uploaded_file.read()
                    content = utils.extract_text_from_pdf(file_bytes)
                
                if not content:
                    st.error("Could not extract text from file. Please try a different file.")
                    return

                # Clean text
                from modules import utils
                content = utils.clean_text(content)
                
                # Check for duplicate
                existing_books = database.get_user_books(user_id)
                if any(b['title'] == title for b in existing_books):
                    st.error(f"A book with the title '{title}' already exists.")
                else:
                    database.save_book(user_id, title, author, content)
                    st.success(f"Book '{title}' uploaded successfully!")
                    time.sleep(1)
                    st.rerun()
            except Exception as e:
                st.error(f"Error processing file: {e}")
        else:
            st.warning("Please upload a file and provide a title.")

if __name__ == "__main__":
    main()
