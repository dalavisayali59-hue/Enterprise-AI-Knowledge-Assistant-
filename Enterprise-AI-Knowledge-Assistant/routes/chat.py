from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from rag.chatbot import get_rag_chat_response
from database.crud import add_chat_record, get_user_chat_history, record_activity, log_event
from utils.helpers import json_response

chat_bp = Blueprint("chat", __name__)

@chat_bp.route("/chat", methods=["GET", "POST"])
@login_required
def chat():
    if request.method == "POST":
        data = request.get_json() if request.is_json else request.form
        question = data.get("question", "").strip()

        if not question:
            return json_response(False, "Please enter a valid question.", status_code=400)

        # Retrieve recent history for context
        user_history = get_user_chat_history(current_user.id, limit=5)
        history_dicts = [{"question": h.question, "response": h.response} for h in user_history]

        # Process through RAG engine
        result = get_rag_chat_response(question, history=history_dicts)

        retrieved_chunks_str = ", ".join([f"{c['filename']}#chunk{c['chunk_index']}" for c in result.get("retrieved_chunks", [])])

        # Save to database
        chat_record = add_chat_record(
            user_id=current_user.id,
            question=question,
            response=result["answer"],
            retrieved_chunks=retrieved_chunks_str
        )

        record_activity(current_user.id, "RAG_CHAT", f"Asked question: '{question[:40]}...'")
        log_event(current_user.id, "RAG_CHAT_QUERY", "INFO", f"Q: {question[:50]} | Sources: {result['sources']}")

        return json_response(True, "Response generated successfully.", data={
            "id": chat_record.id,
            "question": question,
            "response": result["answer"],
            "sources": result["sources"],
            "retrieved_chunks": result["retrieved_chunks"],
            "created_at": chat_record.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })

    # GET request - render page
    chat_history = get_user_chat_history(current_user.id, limit=20)
    return render_template("chat.html", chat_history=chat_history)

@chat_bp.route("/history", methods=["GET"])
@login_required
def history_api():
    chat_history = get_user_chat_history(current_user.id, limit=50)
    history_data = [c.to_dict() for c in chat_history]
    return json_response(True, "Chat history retrieved.", data={"history": history_data})
