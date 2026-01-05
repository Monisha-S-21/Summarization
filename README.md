# Intelligent Book Summarization Platform

An AI-powered application to summarize books using NLP and Hugging Face Transformers.

## Features
- **User Authentication**: Secure Login/Signup.
- **Book Upload**: Support for PDF and TXT files.
- **AI Summarization**: Automatic summarization using `distilbart-cnn`.
- **Search & Management**: Search library and delete books.

## Setup
1. Clone the repository.
2. Run `run_app.bat` to automatically set up the environment and start the app.
   - OR manually:
     ```bash
     pip install -r requirements.txt
     streamlit run app.py
     ```

## Tech Stack
- **Frontend**: Streamlit
- **Backend**: Python (SQLite, Hugging Face Transformers)
