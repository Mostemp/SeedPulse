from flask import Blueprint, request, jsonify
from app.models import db, Farmer, Variety, Depot, CallbackRequest
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json or {}
    phone = data.get('phone')
    name = data.get('name')
    location = data.get('location')
    seed_variety = data.get('seed_variety')
    language = data.get('language', 'ENG') # ENG, SHO, NDE
    
    if not phone or not name or not location:
        return jsonify({"success": False, "message": "Phone, name, and location are required."}), 400
        
    try:
        farmer = Farmer.query.filter_by(phone=phone).first()
        if farmer:
            farmer.name = name
            farmer.location = location
            farmer.seed_variety = seed_variety
            farmer.language = language
        else:
            farmer = Farmer(
                phone=phone,
                name=name,
                location=location,
                seed_variety=seed_variety,
                language=language,
                registered_at=datetime.utcnow()
            )
            db.session.add(farmer)
            
        db.session.commit()
        return jsonify({"success": True, "message": "Farmer registered successfully.", "farmer": farmer.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

@auth_bp.route('/farmer/<phone>', methods=['GET'])
def get_farmer(phone):
    farmer = Farmer.query.filter_by(phone=phone).first()
    if farmer:
        return jsonify({"success": True, "farmer": farmer.to_dict()})
    return jsonify({"success": False, "message": "Farmer not found."}), 404

@auth_bp.route('/varieties', methods=['GET'])
def get_varieties():
    rows = Variety.query.all()
    return jsonify({"success": True, "varieties": [r.to_dict() for r in rows]})

@auth_bp.route('/depots', methods=['GET'])
def get_depots():
    rows = Depot.query.all()
    return jsonify({"success": True, "depots": [r.to_dict() for r in rows]})

@auth_bp.route('/callback', methods=['POST'])
def request_callback():
    data = request.json or {}
    phone = data.get('phone')
    category = data.get('category')
    details = data.get('details')
    
    if not phone or not category:
        return jsonify({"success": False, "message": "Phone and category are required."}), 400
        
    try:
        req = CallbackRequest(
            farmer_phone=phone,
            category=category,
            details=details,
            status='Pending',
            created_at=datetime.utcnow()
        )
        db.session.add(req)
        db.session.commit()
        return jsonify({"success": True, "message": "Callback request submitted.", "callback": req.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
