from database.db import db
from database.models import User, Document, EmbeddingMetadata, ChatHistory, CustomerPrediction, FraudPrediction, SystemLog, UserActivity

# User CRUD
def create_user(username, email, password, role="user"):
    user = User(username=username, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user

def get_user_by_id(user_id):
    return User.query.get(int(user_id))

def get_user_by_username(username):
    return User.query.filter_by(username=username).first()

def get_user_by_email(email):
    return User.query.filter_by(email=email).first()

def get_all_users(page=1, per_page=10, search=""):
    query = User.query
    if search:
        query = query.filter(User.username.ilike(f"%{search}%") | User.email.ilike(f"%{search}%"))
    return query.order_by(User.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)

def delete_user(user_id):
    user = User.query.get(int(user_id))
    if user:
        db.session.delete(user)
        db.session.commit()
        return True
    return False

# Document CRUD
def create_document(filename, filepath, file_type, file_size, user_id, chunk_count=0):
    doc = Document(
        filename=filename,
        filepath=filepath,
        file_type=file_type,
        file_size=file_size,
        user_id=user_id,
        chunk_count=chunk_count,
        status="processed"
    )
    db.session.add(doc)
    db.session.commit()
    return doc

def get_user_documents(user_id):
    return Document.query.filter_by(user_id=user_id).order_by(Document.uploaded_at.desc()).all()

def get_all_documents(page=1, per_page=10, search=""):
    query = Document.query
    if search:
        query = query.filter(Document.filename.ilike(f"%{search}%"))
    return query.order_by(Document.uploaded_at.desc()).paginate(page=page, per_page=per_page, error_out=False)

def get_document_by_id(doc_id):
    return Document.query.get(int(doc_id))

def delete_document(doc_id):
    doc = Document.query.get(int(doc_id))
    if doc:
        db.session.delete(doc)
        db.session.commit()
        return True
    return False

# Embedding Metadata CRUD
def add_embedding_metadata(document_id, chunk_index, chunk_text, chroma_id):
    emb = EmbeddingMetadata(
        document_id=document_id,
        chunk_index=chunk_index,
        chunk_text=chunk_text,
        chroma_id=chroma_id
    )
    db.session.add(emb)
    db.session.commit()
    return emb

# Chat History CRUD
def add_chat_record(user_id, question, response, retrieved_chunks=None):
    chat = ChatHistory(
        user_id=user_id,
        question=question,
        response=response,
        retrieved_chunks=retrieved_chunks
    )
    db.session.add(chat)
    db.session.commit()
    return chat

def get_user_chat_history(user_id, limit=50):
    return ChatHistory.query.filter_by(user_id=user_id).order_by(ChatHistory.created_at.asc()).limit(limit).all()

def get_all_chat_history(page=1, per_page=20):
    return ChatHistory.query.order_by(ChatHistory.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)

# Prediction CRUD
def save_customer_prediction(user_id, data, prediction, probability):
    pred = CustomerPrediction(
        user_id=user_id,
        credit_score=int(data["credit_score"]),
        geography=str(data["geography"]),
        gender=str(data["gender"]),
        age=int(data["age"]),
        tenure=int(data["tenure"]),
        balance=float(data["balance"]),
        num_of_products=int(data["num_of_products"]),
        has_cr_card=int(data["has_cr_card"]),
        is_active_member=int(data["is_active_member"]),
        estimated_salary=float(data["estimated_salary"]),
        churn_prediction=int(prediction),
        churn_probability=float(probability),
        model_used=data.get("model_used", "Random Forest")
    )
    db.session.add(pred)
    db.session.commit()
    return pred

def save_fraud_prediction(user_id, data, prediction, probability):
    pred = FraudPrediction(
        user_id=user_id,
        amount=float(data["amount"]),
        transaction_hour=int(data["transaction_hour"]),
        distance_from_home=float(data["distance_from_home"]),
        distance_from_last_transaction=float(data["distance_from_last_transaction"]),
        ratio_to_median_purchase_price=float(data["ratio_to_median_purchase_price"]),
        repeat_retailer=int(data["repeat_retailer"]),
        used_chip=int(data["used_chip"]),
        used_pin_number=int(data["used_pin_number"]),
        online_order=int(data["online_order"]),
        fraud_prediction=int(prediction),
        fraud_probability=float(probability),
        model_used=data.get("model_used", "ANN Deep Learning")
    )
    db.session.add(pred)
    db.session.commit()
    return pred

def get_recent_predictions(limit=10):
    churn = CustomerPrediction.query.order_by(CustomerPrediction.predicted_at.desc()).limit(limit).all()
    fraud = FraudPrediction.query.order_by(FraudPrediction.predicted_at.desc()).limit(limit).all()
    return churn, fraud

# Logging & Activity CRUD
def log_event(user_id, action, level="INFO", details="", ip_address="127.0.0.1"):
    log = SystemLog(
        user_id=user_id,
        action=action,
        level=level,
        details=details,
        ip_address=ip_address
    )
    db.session.add(log)
    db.session.commit()
    return log

def record_activity(user_id, activity_type, description):
    act = UserActivity(
        user_id=user_id,
        activity_type=activity_type,
        description=description
    )
    db.session.add(act)
    db.session.commit()
    return act

def get_system_logs(page=1, per_page=15, search=""):
    query = SystemLog.query
    if search:
        query = query.filter(SystemLog.action.ilike(f"%{search}%") | SystemLog.details.ilike(f"%{search}%"))
    return query.order_by(SystemLog.created_at.desc()).paginate(page=page, per_page=per_page, error_out=False)

def get_dashboard_counts():
    return {
        "total_users": User.query.count(),
        "total_documents": Document.query.count(),
        "total_questions": ChatHistory.query.count(),
        "total_predictions": CustomerPrediction.query.count() + FraudPrediction.query.count(),
        "total_fraud_detected": FraudPrediction.query.filter_by(fraud_prediction=1).count(),
        "total_churn_risk": CustomerPrediction.query.filter_by(churn_prediction=1).count()
    }
