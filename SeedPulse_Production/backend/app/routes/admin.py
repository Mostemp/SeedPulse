from flask import Blueprint, request, jsonify, render_template
from app.models import db, Farmer, Order, ChatQuery, CallbackRequest, MarketPrice
from datetime import datetime

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/')
def index():
    return render_template('dashboard.html')

@admin_bp.route('/admin/metrics', methods=['GET'])
def get_metrics():
    try:
        # Card Counts
        total_farmers = Farmer.query.count()
        pending_orders = Order.query.filter_by(status='Pending').count()
        total_orders = Order.query.count()
        pending_callbacks = CallbackRequest.query.filter_by(status='Pending').count()
        total_queries = ChatQuery.query.count()
        
        # Regional planting distribution
        regions_data = db.session.query(Farmer.location, db.func.count(Farmer.id)).group_by(Farmer.location).all()
        regions = {r[0]: r[1] for r in regions_data}
        
        # Variety Popularity Index (Sum quantities requested)
        variety_data = db.session.query(Order.variety_name, db.func.sum(Order.quantity)).group_by(Order.variety_name).all()
        variety_popularity = {v[0]: int(v[1]) for v in variety_data if v[1] is not None}
        
        # AI Topic Breakdown
        topic_data = db.session.query(ChatQuery.topic, db.func.count(ChatQuery.id)).group_by(ChatQuery.topic).all()
        queries_by_topic = {t[0]: t[1] for t in topic_data}
        
        # Lists (farmers, orders, callbacks, chat logs)
        recent_farmers = Farmer.query.order_by(Farmer.registered_at.desc()).limit(10).all()
        recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
        recent_callbacks = CallbackRequest.query.order_by(CallbackRequest.created_at.desc()).limit(10).all()
        recent_queries = ChatQuery.query.order_by(ChatQuery.timestamp.desc()).limit(20).all()
        
        return jsonify({
            "success": True,
            "metrics": {
                "total_farmers": total_farmers,
                "pending_orders": pending_orders,
                "total_orders": total_orders,
                "pending_callbacks": pending_callbacks,
                "total_queries": total_queries,
                "regions": regions,
                "variety_popularity": variety_popularity,
                "queries_by_topic": queries_by_topic,
                "recent_farmers": [f.to_dict() for f in recent_farmers],
                "recent_orders": [o.to_dict() for o in recent_orders],
                "recent_callbacks": [c.to_dict() for c in recent_callbacks],
                "recent_queries": [q.to_dict() for q in recent_queries]
            }
        })
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@admin_bp.route('/admin/order-update', methods=['POST'])
def update_order_status():
    data = request.json or {}
    order_id = data.get('order_id')
    status = data.get('status')
    
    if not order_id or not status:
        return jsonify({"success": False, "message": "Order ID and status are required."}), 400
        
    try:
        order = Order.query.get(order_id)
        if not order:
            return jsonify({"success": False, "message": "Order not found."}), 404
            
        order.status = status
        db.session.commit()
        return jsonify({"success": True, "message": f"Order status updated to {status}."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500

@admin_bp.route('/admin/callback-resolve', methods=['POST'])
def resolve_callback():
    data = request.json or {}
    callback_id = data.get('callback_id')
    status = data.get('status', 'Resolved')
    
    if not callback_id:
        return jsonify({"success": False, "message": "Callback request ID is required."}), 400
        
    try:
        req = CallbackRequest.query.get(callback_id)
        if not req:
            return jsonify({"success": False, "message": "Callback request not found."}), 404
            
        req.status = status
        db.session.commit()
        return jsonify({"success": True, "message": f"Callback request marked as {status}."})
    except Exception as e:
        db.session.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
