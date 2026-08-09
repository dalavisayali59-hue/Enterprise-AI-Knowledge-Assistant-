from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import db

class User(db.Model, UserMixin):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    documents = db.relationship("Document", backref="owner", lazy=True, cascade="all, delete-orphan")
    chat_histories = db.relationship("ChatHistory", backref="user", lazy=True, cascade="all, delete-orphan")
    customer_predictions = db.relationship("CustomerPrediction", backref="user", lazy=True, cascade="all, delete-orphan")
    fraud_predictions = db.relationship("FraudPrediction", backref="user", lazy=True, cascade="all, delete-orphan")
    logs = db.relationship("SystemLog", backref="user", lazy=True)
    activities = db.relationship("UserActivity", backref="user", lazy=True, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None
        }

class Document(db.Model):
    __tablename__ = "documents"

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(512), nullable=False)
    file_type = db.Column(db.String(10), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    chunk_count = db.Column(db.Integer, default=0)
    status = db.Column(db.String(50), default="processed")

    # Relationship
    embeddings = db.relationship("EmbeddingMetadata", backref="document", lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "filename": self.filename,
            "filepath": self.filepath,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "user_id": self.user_id,
            "uploaded_at": self.uploaded_at.strftime("%Y-%m-%d %H:%M:%S") if self.uploaded_at else None,
            "chunk_count": self.chunk_count,
            "status": self.status,
            "owner": self.owner.username if self.owner else "Unknown"
        }

class EmbeddingMetadata(db.Model):
    __tablename__ = "embeddings"

    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    chunk_index = db.Column(db.Integer, nullable=False)
    chunk_text = db.Column(db.Text, nullable=False)
    chroma_id = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "document_id": self.document_id,
            "chunk_index": self.chunk_index,
            "chroma_id": self.chroma_id,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None
        }

class ChatHistory(db.Model):
    __tablename__ = "chat_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    question = db.Column(db.Text, nullable=False)
    response = db.Column(db.Text, nullable=False)
    retrieved_chunks = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.user.username if self.user else "Unknown",
            "question": self.question,
            "response": self.response,
            "retrieved_chunks": self.retrieved_chunks,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None
        }

class CustomerPrediction(db.Model):
    __tablename__ = "customer_predictions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    credit_score = db.Column(db.Integer, nullable=False)
    geography = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    tenure = db.Column(db.Integer, nullable=False)
    balance = db.Column(db.Float, nullable=False)
    num_of_products = db.Column(db.Integer, nullable=False)
    has_cr_card = db.Column(db.Integer, nullable=False)
    is_active_member = db.Column(db.Integer, nullable=False)
    estimated_salary = db.Column(db.Float, nullable=False)
    churn_prediction = db.Column(db.Integer, nullable=False)
    churn_probability = db.Column(db.Float, nullable=False)
    model_used = db.Column(db.String(50), default="Random Forest")
    predicted_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.user.username if self.user else "Unknown",
            "credit_score": self.credit_score,
            "geography": self.geography,
            "gender": self.gender,
            "age": self.age,
            "tenure": self.tenure,
            "balance": self.balance,
            "num_of_products": self.num_of_products,
            "has_cr_card": self.has_cr_card,
            "is_active_member": self.is_active_member,
            "estimated_salary": self.estimated_salary,
            "churn_prediction": self.churn_prediction,
            "churn_probability": round(self.churn_probability, 4),
            "model_used": self.model_used,
            "predicted_at": self.predicted_at.strftime("%Y-%m-%d %H:%M:%S") if self.predicted_at else None
        }

class FraudPrediction(db.Model):
    __tablename__ = "fraud_predictions"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    amount = db.Column(db.Float, nullable=False)
    transaction_hour = db.Column(db.Integer, nullable=False)
    distance_from_home = db.Column(db.Float, nullable=False)
    distance_from_last_transaction = db.Column(db.Float, nullable=False)
    ratio_to_median_purchase_price = db.Column(db.Float, nullable=False)
    repeat_retailer = db.Column(db.Integer, nullable=False)
    used_chip = db.Column(db.Integer, nullable=False)
    used_pin_number = db.Column(db.Integer, nullable=False)
    online_order = db.Column(db.Integer, nullable=False)
    fraud_prediction = db.Column(db.Integer, nullable=False)
    fraud_probability = db.Column(db.Float, nullable=False)
    model_used = db.Column(db.String(50), default="ANN Deep Learning")
    predicted_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.user.username if self.user else "Unknown",
            "amount": self.amount,
            "transaction_hour": self.transaction_hour,
            "distance_from_home": self.distance_from_home,
            "distance_from_last_transaction": self.distance_from_last_transaction,
            "ratio_to_median_purchase_price": self.ratio_to_median_purchase_price,
            "repeat_retailer": self.repeat_retailer,
            "used_chip": self.used_chip,
            "used_pin_number": self.used_pin_number,
            "online_order": self.online_order,
            "fraud_prediction": self.fraud_prediction,
            "fraud_probability": round(self.fraud_probability, 4),
            "model_used": self.model_used,
            "predicted_at": self.predicted_at.strftime("%Y-%m-%d %H:%M:%S") if self.predicted_at else None
        }

class SystemLog(db.Model):
    __tablename__ = "logs"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action = db.Column(db.String(100), nullable=False)
    level = db.Column(db.String(20), default="INFO", index=True)
    details = db.Column(db.Text, nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.user.username if self.user else "System",
            "action": self.action,
            "level": self.level,
            "details": self.details,
            "ip_address": self.ip_address,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None
        }

class UserActivity(db.Model):
    __tablename__ = "activity"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    activity_type = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.user.username if self.user else "Unknown",
            "activity_type": self.activity_type,
            "description": self.description,
            "created_at": self.created_at.strftime("%Y-%m-%d %H:%M:%S") if self.created_at else None
        }
