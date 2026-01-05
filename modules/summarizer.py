from transformers import pipeline
import torch

from functools import lru_cache

# Initialize summarization pipeline
# Using a distilled model for speed on CPU/Standard Env
MODEL_NAME = "sshleifer/distilbart-cnn-12-6"

@lru_cache(maxsize=1)
def load_summarizer():
    """Lazy load the summarizer pipeline. Cached to avoid reloading."""
    return pipeline("summarization", model=MODEL_NAME)

def chunk_text(text, max_chunk_tokens=600, overlap=100):
    """
    Splits text into chunks to fit within model context window.
    Naively splits by words for simplicity, but could be token-based.
    """
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), max_chunk_tokens - overlap):
        chunk = " ".join(words[i : i + max_chunk_tokens])
        chunks.append(chunk)
    
    return chunks

def summarize_text(text, max_length=150, min_length=50):
    """
    Summarizes long text by chunking and summarizing each chunk.
    """
    summarizer = load_summarizer()
    
    # 1. Clean and Chunk
    chunks = chunk_text(text)
    
    # 2. Summarize each chunk
    chunk_summaries = []
    for chunk in chunks:
        # Avoid summarizing very short chunks
        if len(chunk.split()) < 50:
            continue
            
        try:
            # Adjust max_length for the chunk if it's small
            input_len = len(chunk.split())
            chunk_max = min(max_length, int(input_len * 0.6))
            chunk_min = min(min_length, int(input_len * 0.2))
            
            res = summarizer(chunk, max_length=chunk_max, min_length=chunk_min, do_sample=False)
            chunk_summaries.append(res[0]['summary_text'])
        except Exception as e:
            print(f"Error summarizing chunk: {e}")
            continue

    # 3. Combine summaries
    full_summary = " ".join(chunk_summaries)
    
    return full_summary
