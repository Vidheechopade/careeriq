"""
Interview prep routes for CareerIQ.
"""

from flask import Blueprint, request, jsonify
from interview_engine import get_interview_questions, create_interview_session, evaluate_answer

interview_bp = Blueprint("interview", __name__)


@interview_bp.route("/api/interview/start", methods=["POST"])
def start():
    """Start a mock interview session."""
    data = request.get_json()
    if not data or not data.get("user_id") or not data.get("role"):
        return jsonify({"error": "user_id and role are required"}), 400

    questions = get_interview_questions(
        role=data["role"],
        category=data.get("category"),
        count=data.get("count", 5),
    )

    session = create_interview_session(
        user_id=data["user_id"],
        role=data["role"],
        questions=questions,
    )

    return jsonify({
        "session_id": session.id,
        "role": data["role"],
        "questions": questions,
        "total": len(questions),
    }), 200


@interview_bp.route("/api/interview/answer", methods=["POST"])
def answer():
    """Submit an answer for evaluation."""
    data = request.get_json()
    if not data or not data.get("question") or not data.get("answer"):
        return jsonify({"error": "question and answer are required"}), 400

    result = evaluate_answer(
        question=data["question"],
        user_answer=data["answer"],
        model_answer=data.get("model_answer", ""),
    )
    return jsonify(result), 200
