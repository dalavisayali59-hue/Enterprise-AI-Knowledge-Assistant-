# Enterprise AI Knowledge Assistant

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Framework-Flask_3.0-green.svg)](https://flask.palletsprojects.com/)
[![RAG](https://img.shields.io/badge/RAG-LangChain_%2B_ChromaDB-orange.svg)](https://www.langchain.com/)
[![ANN](https://img.shields.io/badge/Deep_Learning-TensorFlow_Keras-red.svg)](https://www.tensorflow.org/)
[![MySQL](https://img.shields.io/badge/Database-MySQL_8.0-blue.svg)](https://www.mysql.com/)

Production-ready full-stack Enterprise AI Knowledge Assistant featuring:
1. **Retrieval-Augmented Generation (RAG)**: Answers questions grounded in uploaded company policy PDFs, DOCX, and TXT files using ChromaDB vector database and SentenceTransformers embeddings.
2. **Machine Learning (Customer Churn Prediction)**: Predicts customer churn probability using Scikit-learn Random Forest, Decision Trees, and Gradient Boosting.
3. **Deep Learning (ANN Fraud Detection)**: Real-time credit card transaction fraud evaluation using Keras Artificial Neural Networks (Dense 128 -> 64 -> Dropout 0.3 -> 32 -> Sigmoid).
4. **MySQL Database Backend**: SQLAlchemy ORM with foreign keys, indexes, user session authentication (Flask-Login), and audit logs.
5. **Interactive Enterprise Dashboard**: Responsive Bootstrap 5 interface with dark/light themes, Chart.js analytics graphs, and Admin panel.

---

## 🏗️ Architecture Diagram

```mermaid
graph TD
    User([User / Browser]) -->|HTTP / JSON| Flask[Flask 3.0 Backend Application]
    
    subgraph Auth & Database Layer
        Flask -->|SQLAlchemy ORM| MySQL[(MySQL / SQLite DB)]
        MySQL --> Users[users]
        MySQL --> Docs[documents]
        MySQL --> Embeddings[embeddings]
        MySQL --> ChatHist[chat_history]
        MySQL --> ChurnPred[customer_predictions]
        MySQL --> FraudPred[fraud_predictions]
        MySQL --> SystemLogs[logs & activity]
    end
    
    subgraph RAG Module
        Flask -->|PDF / DOCX Upload| Loader[document_loader.py]
        Loader -->|Split Chunks| Embedder[embeddings.py]
        Embedder -->|Vector Embeddings| ChromaDB[(ChromaDB Vector Store)]
        ChromaDB -->|Top-K Context Retrieval| Chatbot[chatbot.py RAG Engine]
    end
    
    subgraph Predictive AI Engines
        Flask -->|Tabular Features| ChurnML[ml/predict_customer_churn.py]
        ChurnML -->|model.pkl| RF[Scikit-learn Random Forest]
        
        Flask -->|Transaction Vectors| FraudANN[ann/predict_fraud.py]
        FraudANN -->|fraud_model.h5| KerasANN[Keras ANN Deep Learning Network]
    end
```

---

## 📁 Folder Structure

```text
Enterprise-AI-Knowledge-Assistant/
│
├── app.py                      # Application Factory & Blueprint Entrypoint
├── config.py                   # Environment & Database Configuration
├── requirements.txt            # Python Package Dependencies
├── README.md                   # System Manual & Setup Documentation
├── .env.example                # Environment Variables Blueprint
├── .gitignore                  # Git Exclusion Rules
├── database.sql                # Complete MySQL DDL Schema & Seed Script
│
├── dataset/                    # Synthetic CSV Training & Test Datasets
│   ├── customer_churn.csv      # Customer Churn Dataset
│   ├── fraud_detection.csv     # Transaction Fraud Dataset
│   └── employee_data.csv       # HR Employee Records
│
├── sample_documents/           # Sample PDF Policy Files
│   ├── company_policy.pdf      # Corporate Conduct & Remote Work Policy
│   ├── leave_policy.pdf        # HR Annual PTO & Sick Leave Rules
│   └── hr_manual.pdf           # Employee Onboarding & Benefits Manual
│
├── database/                   # Database ORM & CRUD Package
│   ├── db.py                   # SQLAlchemy Instance Initialization
│   ├── models.py               # SQLAlchemy ORM Entities (User, Document, Chat, Predictions, Logs)
│   └── crud.py                 # Data Access Helper Functions
│
├── utils/                      # Utilities Package
│   ├── helpers.py              # Security, Extensions & Formatting Utilities
│   ├── pdf_reader.py           # Multi-Format Text Extractor (PDF, DOCX, TXT)
│   ├── logger.py               # System Audit Logger
│   └── generate_sample_pdfs.py # PDF Sample Generator Script
│
├── ml/                         # Machine Learning Module
│   ├── preprocessing.py        # Scaler & Feature Encoders
│   ├── train_customer_churn.py # Scikit-Learn Model Training Pipeline
│   ├── predict_customer_churn.py # Inference Engine for Churn Risk
│   ├── model.pkl               # Trained Model Binary
│   └── scaler.pkl              # Fitted Standard Scaler
│
├── ann/                        # ANN Deep Learning Module
│   ├── train_ann.py            # Keras Artificial Neural Network Trainer
│   ├── predict_fraud.py        # ANN Inference Engine
│   ├── fraud_model.h5          # Trained Keras Model Artifact
│   └── scaler.pkl              # Transaction Scaler Artifact
│
├── rag/                        # RAG Document Search Package
│   ├── document_loader.py      # Text Chunking & Splitting
│   ├── embeddings.py           # SentenceTransformers Embeddings Manager
│   ├── vector_store.py         # ChromaDB Vector Database Manager
│   ├── retriever.py            # Prompt Formulation & Context Search
│   └── chatbot.py              # Conversational RAG Engine
│
├── routes/                     # Application Blueprints & Endpoints
│   ├── auth.py                 # User Login, Register, Logout
│   ├── dashboard.py            # Main Dashboard & Summary Stats
│   ├── chat.py                 # RAG Chat Engine & Q&A History API
│   ├── upload.py               # Document Upload & Processing API
│   ├── prediction.py           # ML Churn & ANN Fraud API
│   ├── analytics.py            # Chart Analytics Metrics API
│   └── admin.py                # System Management & Audit Log API
│
├── templates/                  # Jinja2 HTML5 Templates
│   ├── layout.html             # Base Template with Navbar, Sidebar & Dark Mode
│   ├── index.html              # Landing Page
│   ├── login.html              # Login Screen
│   ├── register.html           # User Registration Screen
│   ├── dashboard.html          # Main Executive Dashboard
│   ├── chat.html               # Interactive RAG Chatbot Page
│   ├── upload.html             # Multi-File Dropzone & Document Repository
│   ├── prediction.html         # ML Churn & ANN Fraud Portal
│   ├── analytics.html          # Interactive Chart.js Graphs Page
│   └── admin.html              # Admin User & Log Portal
│
├── static/                     # Frontend Assets
│   ├── css/                    # Custom Stylesheets (style.css, dashboard.css)
│   └── js/                     # Client Scripts (chat.js, dashboard.js, charts.js)
│
└── tests/                      # Pytest & Unittest Suite
    ├── test_api.py             # Route & Endpoint Integration Tests
    ├── test_database.py        # Database ORM & CRUD Tests
    └── test_chatbot.py         # Vector Store & RAG Pipeline Tests
```

---

## 🚀 Quick Setup & Installation

### 1. Prerequisites
- **Python 3.12+**
- **MySQL 8.0+** (Optional: SQLite zero-config fallback included)

### 2. Create Virtual Environment & Install Dependencies
```bash
# Create virtual environment
python -m venv venv

# Activate environment (Windows)
venv\Scripts\activate

# Activate environment (Linux/macOS)
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Database Setup (MySQL)
Create the MySQL schema using `database.sql`:
```bash
mysql -u root -p < database.sql
```
*(If MySQL is not running, the application will automatically fall back to local `enterprise_ai.db` SQLite database).*

### 4. Train Models
Execute the training scripts to fit scalers and output pre-trained model files (`model.pkl` and `fraud_model.h5`):
```bash
# Train ML Customer Churn model
python ml/train_customer_churn.py

# Train Keras ANN Fraud Detection model
python ann/train_ann.py
```

### 5. Launch Application
```bash
python app.py
```
Open your browser and navigate to `http://localhost:5000`.

---

## 🔑 Default Credentials

- **Admin Account**: Username: `admin` | Password: `admin123`
- **User Account**: Username: `john_doe` | Password: `user123`

---

## 🔌 API Endpoints Summary

| Endpoint | Method | Description |
|---|---|---|
| `/register` | POST | Register new user account |
| `/login` | POST | Authenticate user & open session |
| `/logout` | GET/POST | Terminate user session |
| `/upload` | POST | Upload PDF/DOCX/TXT and index into ChromaDB |
| `/chat` | POST | Query RAG engine grounded in vector docs |
| `/predict-churn` | POST | Run ML customer churn inference |
| `/predict-fraud` | POST | Run Keras ANN transaction fraud check |
| `/dashboard` | GET | Render executive dashboard metrics |
| `/analytics` | GET | Render analytics & Chart.js visualizations |
| `/history` | GET | Fetch chat Q&A history |
| `/admin` | GET | Render admin portal (users, docs, audit logs) |

---

## 🧪 Running Automated Unit Tests

Execute pytest suite:
```bash
pytest tests/
```

---

## 🔮 Future Enhancements
- Integration with external LLM APIs (OpenAI GPT-4, Anthropic Claude, Ollama local LLMs).
- Advanced chunking strategies (Hierarchical Node Parser & Hybrid Sparse/Dense Search).
- Real-time WebSockets streaming responses for RAG chat interface.
