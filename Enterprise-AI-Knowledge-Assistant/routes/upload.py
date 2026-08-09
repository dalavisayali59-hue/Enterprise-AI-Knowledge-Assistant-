import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, current_app, redirect, url_for, flash
from flask_login import login_required, current_user
from utils.helpers import allowed_file, json_response, format_file_size
from rag.document_loader import load_and_split_document
from rag.vector_store import VectorStoreManager
from database.crud import create_document, add_embedding_metadata, get_user_documents, delete_document, record_activity, log_event
from database.models import Document

upload_bp = Blueprint("upload", __name__)

vector_store_mgr = VectorStoreManager()

@upload_bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "POST":
        if "file" not in request.files:
            msg = "No file selected."
            return json_response(False, msg, status_code=400) if request.is_json else (flash(msg, "danger"), redirect(url_for("upload.upload")))[1]

        file = request.files["file"]
        if file.filename == "":
            msg = "No file selected."
            return json_response(False, msg, status_code=400) if request.is_json else (flash(msg, "danger"), redirect(url_for("upload.upload")))[1]

        if not allowed_file(file.filename):
            msg = "Invalid file format. Only PDF, DOCX, and TXT files are allowed."
            return json_response(False, msg, status_code=400) if request.is_json else (flash(msg, "danger"), redirect(url_for("upload.upload")))[1]

        filename = secure_filename(file.filename)
        upload_folder = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_folder, exist_ok=True)
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)

        file_size = os.path.getsize(filepath)
        file_ext = filename.rsplit(".", 1)[-1].lower()

        # 1. Parse & Chunk Document
        try:
            chunks = load_and_split_document(filepath, chunk_size=500, chunk_overlap=50)
        except Exception as e:
            msg = f"Failed to extract text from file: {str(e)}"
            return json_response(False, msg, status_code=500) if request.is_json else (flash(msg, "danger"), redirect(url_for("upload.upload")))[1]

        # 2. Add embeddings to ChromaDB
        stored_records = vector_store_mgr.add_documents(chunks)

        # 3. Store document metadata in MySQL
        doc = create_document(
            filename=filename,
            filepath=filepath,
            file_type=file_ext,
            file_size=file_size,
            user_id=current_user.id,
            chunk_count=len(chunks)
        )

        for rec in stored_records:
            add_embedding_metadata(
                document_id=doc.id,
                chunk_index=rec["chunk_index"],
                chunk_text=rec["text"],
                chroma_id=rec["chroma_id"]
            )

        log_event(current_user.id, "FILE_UPLOAD", "INFO", f"Uploaded file '{filename}' ({format_file_size(file_size)}), {len(chunks)} chunks indexed.")
        record_activity(current_user.id, "FILE_UPLOAD", f"Uploaded document: {filename}")

        data_res = doc.to_dict()
        data_res["formatted_size"] = format_file_size(file_size)

        if request.is_json:
            return json_response(True, f"File '{filename}' uploaded and indexed successfully into RAG Knowledge Base!", data=data_res)

        flash(f"File '{filename}' processed into ChromaDB with {len(chunks)} text chunks!", "success")
        return redirect(url_for("upload.upload"))

    # GET Request - view documents list
    user_docs = get_user_documents(current_user.id)
    formatted_docs = []
    for d in user_docs:
        d_dict = d.to_dict()
        d_dict["formatted_size"] = format_file_size(d.file_size)
        formatted_docs.append(d_dict)

    return render_template("upload.html", documents=formatted_docs)

@upload_bp.route("/upload/delete/<int:doc_id>", methods=["POST", "DELETE"])
@login_required
def delete_doc(doc_id):
    from database.crud import get_document_by_id
    doc = get_document_by_id(doc_id)
    if not doc:
        return json_response(False, "Document not found.", status_code=404)

    if doc.user_id != current_user.id and current_user.role != "admin":
        return json_response(False, "Unauthorized action.", status_code=403)

    filename = doc.filename
    vector_store_mgr.delete_by_filename(filename)
    
    if os.path.exists(doc.filepath):
        try:
            os.remove(doc.filepath)
        except Exception:
            pass

    delete_document(doc_id)
    log_event(current_user.id, "DOCUMENT_DELETE", "INFO", f"Deleted document '{filename}'.")
    record_activity(current_user.id, "DOCUMENT_DELETE", f"Deleted document: {filename}")

    return json_response(True, f"Document '{filename}' deleted successfully.")
