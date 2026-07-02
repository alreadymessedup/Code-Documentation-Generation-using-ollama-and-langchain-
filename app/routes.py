from flask import Blueprint, request, jsonify
from .rag import generate_docs
from .ingestion import ingest_codebase
import os

bp = Blueprint("docs", __name__)

@bp.route("/ingest", methods=["POST"])
def ingest():
    data = request.get_json()
    
    # Add this debug line temporarily
    print("Received data:", data)
    
    path = data.get("path") if data else None
    if not path or not os.path.isdir(path):
        return jsonify({"error": f"Invalid path: '{path}'"}), 400
    
    ingest_codebase(path)
    return jsonify({"status": "ok", "message": f"Indexed {path}"})

@bp.route("/generate", methods=["POST"])
def generate():
    """Generate documentation of a given type."""
    data = request.get_json()
    doc_type = data.get("type", "readme")  # readme | docstring | api_reference | usage_guide
    query    = data.get("query")           # optional custom focus

    if doc_type not in ("readme", "docstring", "api_reference", "usage_guide"):
        return jsonify({"error": "Unknown doc type"}), 400

    result = generate_docs(doc_type, query)
    return jsonify({"type": doc_type, "content": result})