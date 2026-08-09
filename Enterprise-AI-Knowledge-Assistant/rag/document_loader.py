import os
from utils.pdf_reader import extract_text_from_file

class DocumentChunker:
    """
    Splits extracted document text into overlapping token/character chunks.
    """
    def __init__(self, chunk_size=500, chunk_overlap=50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_text(self, text):
        if not text:
            return []
            
        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:
            end = start + self.chunk_size
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            start += self.chunk_size - self.chunk_overlap

        return chunks

def load_and_split_document(filepath, chunk_size=500, chunk_overlap=50):
    """
    Extract text from file and split into chunks with metadata.
    """
    text = extract_text_from_file(filepath)
    chunker = DocumentChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    chunks = chunker.split_text(text)
    
    filename = os.path.basename(filepath)
    document_chunks = []
    
    for idx, chunk_text in enumerate(chunks):
        document_chunks.append({
            "chunk_index": idx,
            "text": chunk_text,
            "filename": filename,
            "filepath": filepath
        })
        
    return document_chunks
