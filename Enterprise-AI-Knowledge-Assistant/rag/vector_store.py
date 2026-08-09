import os
import uuid
import numpy as np
from rag.embeddings import EmbeddingManager

class VectorStoreManager:
    """
    ChromaDB persistent vector store manager with in-memory similarity fallback.
    """
    def __init__(self, persist_directory="rag/chroma_db", collection_name="enterprise_docs"):
        self.persist_directory = persist_directory
        self.collection_name = collection_name
        self.embedding_manager = EmbeddingManager()
        self.chroma_client = None
        self.collection = None
        self.fallback_storage = []
        self._init_chroma()

    def _init_chroma(self):
        os.makedirs(self.persist_directory, exist_ok=True)
        try:
            import chromadb
            from chromadb.config import Settings
            
            self.chroma_client = chromadb.PersistentClient(path=self.persist_directory)
            self.collection = self.chroma_client.get_or_create_collection(
                name=self.collection_name,
                metadata={"hnsw:space": "cosine"}
            )
        except Exception as e:
            print(f"[INFO] ChromaDB initialization info: {e}. Using persistent vector store fallback.")
            self.chroma_client = None
            self.collection = None

    def add_documents(self, chunks):
        """
        Embed and insert document chunks into vector store.
        Returns list of metadata records with generated IDs.
        """
        if not chunks:
            return []

        texts = [c["text"] for c in chunks]
        embeddings = self.embedding_manager.embed_documents(texts)
        
        ids = [f"doc_{uuid.uuid4().hex[:12]}_{i}" for i in range(len(chunks))]
        metadatas = [
            {
                "filename": c.get("filename", "unknown"),
                "filepath": c.get("filepath", ""),
                "chunk_index": c.get("chunk_index", 0)
            }
            for c in chunks
        ]

        if self.collection is not None:
            self.collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas
            )
        else:
            for i, text, emb, meta in zip(ids, texts, embeddings, metadatas):
                self.fallback_storage.append({
                    "id": i,
                    "document": text,
                    "embedding": emb,
                    "metadata": meta
                })

        stored_records = []
        for i, text, meta in zip(ids, texts, metadatas):
            stored_records.append({
                "chroma_id": i,
                "text": text,
                "filename": meta["filename"],
                "chunk_index": meta["chunk_index"]
            })
            
        return stored_records

    def query(self, query_text, n_results=3):
        """
        Search vector store for top-K relevant text chunks given a user prompt.
        """
        if not query_text.strip():
            return []

        query_embedding = self.embedding_manager.embed_query(query_text)

        if self.collection is not None:
            try:
                results = self.collection.query(
                    query_embeddings=[query_embedding],
                    n_results=n_results
                )
                
                retrieved = []
                if results and "documents" in results and results["documents"]:
                    docs = results["documents"][0]
                    metas = results["metadatas"][0] if "metadatas" in results else [{}] * len(docs)
                    distances = results["distances"][0] if "distances" in results else [0.0] * len(docs)
                    
                    for doc, meta, dist in zip(docs, metas, distances):
                        retrieved.append({
                            "text": doc,
                            "filename": meta.get("filename", "Document"),
                            "chunk_index": meta.get("chunk_index", 0),
                            "score": float(1.0 - dist) if dist <= 1.0 else float(dist)
                        })
                return retrieved
            except Exception as e:
                print(f"[ERROR] Chroma query error: {e}")

        # Fallback cosine similarity search
        if not self.fallback_storage:
            return []

        q_vec = np.array(query_embedding, dtype=np.float32)
        scores = []
        for item in self.fallback_storage:
            d_vec = np.array(item["embedding"], dtype=np.float32)
            dot = np.dot(q_vec, d_vec)
            norm = (np.linalg.norm(q_vec) * np.linalg.norm(d_vec)) + 1e-9
            sim = float(dot / norm)
            scores.append((sim, item))

        scores.sort(key=lambda x: x[0], reverse=True)
        top_k = scores[:n_results]
        
        return [
            {
                "text": item["document"],
                "filename": item["metadata"]["filename"],
                "chunk_index": item["metadata"]["chunk_index"],
                "score": round(sim, 4)
            }
            for sim, item in top_k
        ]

    def delete_by_filename(self, filename):
        """Remove document chunks matching filename."""
        if self.collection is not None:
            try:
                self.collection.delete(where={"filename": filename})
            except Exception as e:
                print(f"Chroma delete warning: {e}")
        self.fallback_storage = [item for item in self.fallback_storage if item["metadata"].get("filename") != filename]
