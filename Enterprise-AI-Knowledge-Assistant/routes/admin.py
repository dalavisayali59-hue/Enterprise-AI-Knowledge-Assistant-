from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_required, current_user
from database.crud import (
    get_all_users, delete_user, get_all_documents, delete_document,
    get_system_logs, get_recent_predictions, get_all_chat_history, log_event
)
from utils.helpers import json_response, format_file_size

admin_bp = Blueprint("admin", __name__)

def admin_required(func):
    """Decorator to enforce admin role requirement."""
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "admin":
            flash("Admin privilege required to access this resource.", "danger")
            return redirect(url_for("dashboard.dashboard"))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@admin_bp.route("/admin")
@login_required
@admin_required
def admin_panel():
    page_users = request.args.get("page_users", 1, type=int)
    page_docs = request.args.get("page_docs", 1, type=int)
    page_logs = request.args.get("page_logs", 1, type=int)
    search_q = request.args.get("search", "", type=str)

    users_pagination = get_all_users(page=page_users, per_page=5, search=search_q)
    docs_pagination = get_all_documents(page=page_docs, per_page=5, search=search_q)
    logs_pagination = get_system_logs(page=page_logs, per_page=10, search=search_q)

    churn_preds, fraud_preds = get_recent_predictions(limit=10)

    return render_template(
        "admin.html",
        users=users_pagination.items,
        users_pagination=users_pagination,
        docs=docs_pagination.items,
        docs_pagination=docs_pagination,
        logs=logs_pagination.items,
        logs_pagination=logs_pagination,
        churn_preds=churn_preds,
        fraud_preds=fraud_preds,
        search_query=search_q,
        format_file_size=format_file_size
    )

@admin_bp.route("/admin/users/delete/<int:user_id>", methods=["POST", "DELETE"])
@login_required
@admin_required
def delete_user_route(user_id):
    if user_id == current_user.id:
        return json_response(False, "You cannot delete your own active admin account.", status_code=400)

    success = delete_user(user_id)
    if success:
        log_event(current_user.id, "ADMIN_USER_DELETE", "WARNING", f"Admin deleted user ID {user_id}.")
        return json_response(True, f"User ID {user_id} deleted successfully.")
    return json_response(False, "User not found.", status_code=404)

@admin_bp.route("/admin/docs/delete/<int:doc_id>", methods=["POST", "DELETE"])
@login_required
@admin_required
def delete_doc_route(doc_id):
    success = delete_document(doc_id)
    if success:
        log_event(current_user.id, "ADMIN_DOC_DELETE", "WARNING", f"Admin deleted document ID {doc_id}.")
        return json_response(True, f"Document ID {doc_id} deleted successfully.")
    return json_response(False, "Document not found.", status_code=404)
