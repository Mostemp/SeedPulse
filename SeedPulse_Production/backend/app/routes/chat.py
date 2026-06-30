from flask import Blueprint, request, jsonify
from app.models import db, Farmer, ChatQuery
from app.services.ai_service import chat_with_advisor
from datetime import datetime

chat_bp = Blueprint('chat', __name__)

@chat_bp.route('/chat', methods=['POST'])
def chat():
    data = request.json or {}
    phone = data.get('phone')
    query_text = data.get('query')
    variety_name = data.get('variety_name')
    
    if not query_text:
        return jsonify({"success": False, "message": "Query text is required."}), 400
        
    language = 'ENG'
    if phone:
        farmer = Farmer.query.filter_by(phone=phone).first()
        if farmer:
            language = farmer.language
            if not variety_name:
                variety_name = farmer.seed_variety

    try:
        # Call Google Gemini / RAG pipeline
        response_text, topic = chat_with_advisor(query_text, variety_name, language)
        
        # Log query
        query_log = ChatQuery(
            farmer_phone=phone,
            variety_name=variety_name,
            query_text=query_text,
            response_text=response_text,
            topic=topic,
            language=language,
            timestamp=datetime.utcnow()
        )
        db.session.add(query_log)
        db.session.commit()
        
        return jsonify({
            "success": True,
            "response": response_text,
            "topic": topic,
            "language": language
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
