from rag.vector_store import VectorStoreManager

class RAGRetriever:
    """
    RAG retriever pipeline for matching queries against vector stores
    and constructing grounded context prompts.
    """
    def __init__(self, vector_store=None):
        self.vector_store = vector_store or VectorStoreManager()

    def retrieve_context(self, query, top_k=3):
        """Retrieve relevant context chunks for prompt synthesis."""
        results = self.vector_store.query(query, n_results=top_k)
        return results

    def format_prompt(self, query, retrieved_chunks, conversation_history=None):
        """Build augmented RAG prompt string."""
        context_str = ""
        if retrieved_chunks:
            context_str += "=== RETRIEVED ENTERPRISE DOCUMENT CONTEXT ===\n"
            for i, chunk in enumerate(retrieved_chunks, 1):
                context_str += f"[{i}] Source: {chunk['filename']} (Chunk {chunk['chunk_index']})\n"
                context_str += f"Content: {chunk['text']}\n\n"
        else:
            context_str += "=== NO DIRECT DOCUMENT CONTEXT FOUND ===\n\n"

        history_str = ""
        if conversation_history:
            history_str += "=== RECENT CONVERSATION HISTORY ===\n"
            for msg in conversation_history[-3:]:
                history_str += f"User: {msg.get('question', '')}\nAssistant: {msg.get('response', '')}\n"
            history_str += "\n"

        system_instruction = (
            "You are the Enterprise AI Knowledge Assistant. Use the provided enterprise document context "
            "and conversation history to accurately answer the user's question. If context is available, "
            "cite the source document names."
        )

        full_prompt = f"{system_instruction}\n\n{history_str}{context_str}=== USER QUESTION ===\n{query}\n\n=== ANSWER ==="
        return full_prompt
