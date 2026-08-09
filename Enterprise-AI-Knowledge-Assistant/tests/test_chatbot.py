import unittest
from rag.document_loader import DocumentChunker
from rag.vector_store import VectorStoreManager
from rag.chatbot import RAGChatbot

class TestChatbotRAG(unittest.TestCase):
    def test_document_chunker(self):
        chunker = DocumentChunker(chunk_size=100, chunk_overlap=20)
        sample_text = "Enterprise AI Corp provides cutting-edge RAG document search, ML churn prediction, and ANN fraud detection. " * 3
        chunks = chunker.split_text(sample_text)
        self.assertGreater(len(chunks), 1)

    def test_vector_store_indexing_and_query(self):
        vm = VectorStoreManager(persist_directory="rag/test_chroma_db", collection_name="test_collection")
        chunks = [
            {"text": "Employees receive 20 days of paid PTO per year.", "filename": "leave_policy.pdf", "chunk_index": 0},
            {"text": "Remote work requires corporate VPN connectivity.", "filename": "company_policy.pdf", "chunk_index": 1}
        ]
        vm.add_documents(chunks)

        results = vm.query("How many leave days do employees get?", n_results=1)
        self.assertGreaterEqual(len(results), 1)

    def test_rag_chatbot_engine(self):
        chatbot = RAGChatbot()
        res = chatbot.generate_response("Hello Assistant!")
        self.assertIsNotNone(res["answer"])
        self.assertIn("sources", res)

if __name__ == "__main__":
    unittest.main()
