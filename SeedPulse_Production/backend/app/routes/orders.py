from flask import Blueprint, request, jsonify
from app.models import db, Order, MarketPrice, Farmer
from app.services.sms_service import send_sms_notification
from datetime import datetime

orders_bp = Blueprint('orders', __name__)

# Multilingual SMS templates for order confirmation
SMS_TEMPLATES = {
    'ENG': "SeedPulse: Hello {name}, your request for {qty} bags of {variety} has been sent to {depot}. Order ID: #{order_id}. Pay on collection.",
    'SHO': "SeedPulse: Kwaziwai {name}, chikumbiro chenyu chemabhegi {qty} embeu ye {variety} chatumirwa ku {depot}. Order ID: #{order_id}. Mubhadharo unoitwa pakutora.",
    'NDE': "SeedPulse: Sabona {name}, isicelo sakho samabhegi {qty} embeu ye {variety} sithunyelwe ku {depot}. Order ID: #{order_id}. Ubhadhala nxa uyithatha."
}

@orders_bp.route('/orders', methods=['POST'])
def place_order():
    data = request.json or {}
    phone = data.get('phone')
    variety_name = data.get('variety_name')
    quantity = data.get('quantity')
    depot_name = data.get('depot_name')
    
    if not phone or not variety_name or not quantity or not depot_name:
        return jsonify({"success": False, "message": "All fields are required."}), 400
        
    try:
        order = Order(
            farmer_phone=phone,
            variety_name=variety_name,
            quantity=int(quantity),
            depot_name=depot_name,
            status='Pending',
            created_at=datetime.utcnow()
        )
        db.session.add(order)
        db.session.commit()
        
        # Look up farmer to get language preference and name
        farmer = Farmer.query.filter_by(phone=phone).first()
        farmer_name = farmer.name if farmer else "Farmer"
        language = farmer.language if farmer else "ENG"
        
        # Send transactional SMS confirmation
        template = SMS_TEMPLATES.get(language, SMS_TEMPLATES['ENG'])
        sms_msg = template.format(
            name=farmer_name,
            qty=quantity,
            variety=variety_name,
            depot=depot_name,
            order_id=order.id
        )
        send_sms_notification(phone, sms_msg)
        
        return jsonify({"success": True, "message": "Order submitted.", "order": order.to_dict()})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

@orders_bp.route('/market-prices', methods=['GET'])
def get_prices():
    prices = MarketPrice.query.all()
    return jsonify({"success": True, "prices": [p.to_dict() for p in prices]})
