import unittest
from app import create_app
from database.db import db
from database.models import User, Document, ChatHistory
from database.crud import create_user, create_document, add_chat_record, delete_user

class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("test")
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_user_creation_and_hashing(self):
        user = create_user("dbuser", "db@enterprise.com", "secretpass")
        self.assertIsNotNone(user.id)
        self.assertTrue(user.check_password("secretpass"))
        self.assertFalse(user.check_password("wrongpass"))

    def test_document_creation(self):
        user = create_user("docuser", "doc@enterprise.com", "secretpass")
        doc = create_document("policy.pdf", "/tmp/policy.pdf", "pdf", 1024, user.id, chunk_count=5)
        self.assertIsNotNone(doc.id)
        self.assertEqual(doc.filename, "policy.pdf")
        self.assertEqual(doc.chunk_count, 5)

    def test_chat_history_recording(self):
        user = create_user("chatuser", "chat@enterprise.com", "secretpass")
        chat = add_chat_record(user.id, "What is the PTO policy?", "20 days annual leave.")
        self.assertIsNotNone(chat.id)
        self.assertEqual(chat.user_id, user.id)

    def test_cascade_user_deletion(self):
        user = create_user("deluser", "del@enterprise.com", "secretpass")
        create_document("sample.pdf", "/tmp/sample.pdf", "pdf", 512, user.id)
        self.assertTrue(delete_user(user.id))
        self.assertIsNone(User.query.get(user.id))
        self.assertEqual(Document.query.filter_by(user_id=user.id).count(), 0)

if __name__ == "__main__":
    unittest.main()
