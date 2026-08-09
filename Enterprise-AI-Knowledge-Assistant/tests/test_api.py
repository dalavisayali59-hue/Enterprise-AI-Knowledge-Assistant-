import unittest
import json
from app import create_app
from database.db import db
from database.models import User

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.app = create_app("test")
        self.client = self.app.test_client()
        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_index_page(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_user_registration_and_login(self):
        # Register user
        reg_payload = {
            "username": "testuser",
            "email": "test@enterprise.com",
            "password": "password123"
        }
        res_reg = self.client.post("/register", data=json.dumps(reg_payload), content_type="application/json")
        self.assertEqual(res_reg.status_code, 200)

        # Login user
        login_payload = {
            "username": "testuser",
            "password": "password123"
        }
        res_login = self.client.post("/login", data=json.dumps(login_payload), content_type="application/json")
        self.assertEqual(res_login.status_code, 200)

    def test_predict_churn_endpoint(self):
        # Authenticate first
        reg_payload = {"username": "mluser", "email": "ml@enterprise.com", "password": "password123"}
        self.client.post("/register", data=json.dumps(reg_payload), content_type="application/json")
        self.client.post("/login", data=json.dumps({"username": "mluser", "password": "password123"}), content_type="application/json")

        churn_payload = {
            "credit_score": 650,
            "geography": "France",
            "gender": "Female",
            "age": 42,
            "tenure": 5,
            "balance": 85000.0,
            "num_of_products": 1,
            "has_cr_card": 1,
            "is_active_member": 1,
            "estimated_salary": 95000.0
        }
        response = self.client.post("/predict-churn", data=json.dumps(churn_payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])
        self.assertIn("prediction", data["data"])

    def test_predict_fraud_endpoint(self):
        # Authenticate first
        reg_payload = {"username": "annuser", "email": "ann@enterprise.com", "password": "password123"}
        self.client.post("/register", data=json.dumps(reg_payload), content_type="application/json")
        self.client.post("/login", data=json.dumps({"username": "annuser", "password": "password123"}), content_type="application/json")

        fraud_payload = {
            "amount": 500.0,
            "transaction_hour": 14,
            "distance_from_home": 10.5,
            "distance_from_last_transaction": 1.2,
            "ratio_to_median_purchase_price": 2.1,
            "repeat_retailer": 1,
            "used_chip": 1,
            "used_pin_number": 0,
            "online_order": 0
        }
        response = self.client.post("/predict-fraud", data=json.dumps(fraud_payload), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertTrue(data["success"])

if __name__ == "__main__":
    unittest.main()
