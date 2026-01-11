import re
from typing import List
from src.config.settings import settings


def chunk_text(text: str, chunk_size: int = None, overlap: int = None) -> List[str]:
    """
    Split text into chunks of approximately the specified size with overlap
    """
    if chunk_size is None:
        chunk_size = settings.chunk_size
    if overlap is None:
        overlap = settings.chunk_overlap
    
    # Simple approach: split by sentences while maintaining chunk size
    sentences = re.split(r'[.!?]+\s+', text)
    chunks = []
    current_chunk = ""
    
    for sentence in sentences:
        # If adding the next sentence would exceed the chunk size
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            
            # Add overlap by taking the end of the current chunk
            if overlap > 0:
                # Find a reasonable break point for overlap
                overlap_start = max(0, len(current_chunk) - overlap)
                current_chunk = current_chunk[overlap_start:] + " " + sentence
            else:
                current_chunk = sentence
        else:
            current_chunk += " " + sentence
    
    # Add the last chunk if it has content
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    # Handle any remaining text that might still be too large
    final_chunks = []
    for chunk in chunks:
        if len(chunk) <= chunk_size:
            final_chunks.append(chunk)
        else:
            # If a chunk is still too big, split by words
            sub_chunks = chunk_by_words(chunk, chunk_size, overlap)
            final_chunks.extend(sub_chunks)
    
    return final_chunks


def chunk_by_words(text: str, chunk_size: int, overlap: int) -> List[str]:
    """
    Split text into chunks by words while maintaining approximate size
    """
    words = text.split()
    chunks = []
    start_idx = 0
    
    while start_idx < len(words):
        # Take a chunk of the desired size
        end_idx = start_idx + chunk_size
        chunk = " ".join(words[start_idx:end_idx])
        
        # If this chunk is still too large, reduce the size
        while len(chunk) > chunk_size and end_idx > start_idx:
            end_idx -= 10  # Reduce by 10 words at a time
            chunk = " ".join(words[start_idx:end_idx])
        
        chunks.append(chunk)
        
        # Move start index forward, accounting for overlap
        overlap_words = min(overlap // 10, len(words) - end_idx)  # Approximate overlap
        start_idx = end_idx - overlap_words if overlap_words > 0 else end_idx
    
    return chunks


def estimate_token_count(text: str) -> int:
    """
    Estimate the number of tokens in a text (rough approximation)
    """
    # A common approximation is 1 token ~ 4 characters in English
    # Or 1 token ~ 0.75 words
    word_count = len(text.split())
    return int(word_count * 1.3)  # Slightly higher to account for subwords


def clean_text(text: str) -> str:
    """
    Clean text by removing extra whitespace and normalizing
    """
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters that might interfere with processing
    text = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F-\x9F]', '', text)
    return text.strip()