from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Farmer(db.Model):
    __tablename__ = 'farmers'
    
    id = db.Column(db.Integer, primary_key=True)
    phone = db.Column(db.String(30), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    seed_variety = db.Column(db.String(50), nullable=True)
    language = db.Column(db.String(10), nullable=False, default='ENG') # ENG, SHO, NDE
    registered_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'phone': self.phone,
            'name': self.name,
            'location': self.location,
            'seed_variety': self.seed_variety,
            'language': self.language,
            'registered_at': self.registered_at.strftime("%Y-%m-%d %H:%M:%S")
        }

class Variety(db.Model):
    __tablename__ = 'varieties'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    type = db.Column(db.String(50), nullable=False) # Maize, Soybean, Wheat, etc.
    description = db.Column(db.Text, nullable=False)
    days_to_maturity = db.Column(db.Integer, nullable=True)
    yield_potential = db.Column(db.String(50), nullable=True)
    features = db.Column(db.Text, nullable=False) # JSON list serialized as string

    def to_dict(self):
        import json
        try:
            feats = json.loads(self.features)
        except Exception:
            feats = []
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'description': self.description,
            'days_to_maturity': self.days_to_maturity,
            'yield_potential': self.yield_potential,
            'features': feats
        }

class Depot(db.Model):
    __tablename__ = 'depots'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    location = db.Column(db.String(250), nullable=False)
    contact = db.Column(db.String(50), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'location': self.location,
            'contact': self.contact
        }

class DepotStock(db.Model):
    __tablename__ = 'depot_stock'
    
    id = db.Column(db.Integer, primary_key=True)
    depot_id = db.Column(db.Integer, db.ForeignKey('depots.id'), nullable=False)
    variety_id = db.Column(db.Integer, db.ForeignKey('varieties.id'), nullable=False)
    quantity_bags = db.Column(db.Integer, nullable=False, default=0)
    
    db.UniqueConstraint('depot_id', 'variety_id', name='unique_depot_variety')

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    farmer_phone = db.Column(db.String(30), nullable=False, index=True)
    variety_name = db.Column(db.String(50), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    depot_name = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='Pending') # Pending, Approved, Completed, Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'farmer_phone': self.farmer_phone,
            'variety_name': self.variety_name,
            'quantity': self.quantity,
            'depot_name': self.depot_name,
            'status': self.status,
            'created_at': self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }

class ChatQuery(db.Model):
    __tablename__ = 'chat_queries'
    
    id = db.Column(db.Integer, primary_key=True)
    farmer_phone = db.Column(db.String(30), nullable=True, index=True)
    variety_name = db.Column(db.String(50), nullable=True)
    query_text = db.Column(db.Text, nullable=False)
    response_text = db.Column(db.Text, nullable=False)
    topic = db.Column(db.String(30), nullable=False, default='General') # Planting, Disease, Fertilization, Harvesting, General
    language = db.Column(db.String(10), nullable=False, default='ENG')
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'farmer_phone': self.farmer_phone,
            'variety_name': self.variety_name,
            'query_text': self.query_text,
            'response_text': self.response_text,
            'topic': self.topic,
            'language': self.language,
            'timestamp': self.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        }

class MarketPrice(db.Model):
    __tablename__ = 'market_prices'
    
    id = db.Column(db.Integer, primary_key=True)
    commodity = db.Column(db.String(50), unique=True, nullable=False)
    price_usd_tonne = db.Column(db.Float, nullable=False)
    trend = db.Column(db.String(10), nullable=False, default='STABLE') # UP, DOWN, STABLE
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'commodity': self.commodity,
            'price_usd_tonne': self.price_usd_tonne,
            'trend': self.trend,
            'updated_at': self.updated_at.strftime("%Y-%m-%d")
        }

class CallbackRequest(db.Model):
    __tablename__ = 'callback_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    farmer_phone = db.Column(db.String(30), nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False) # e.g. Germination Issue, Disease Report, Call Request
    details = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default='Pending') # Pending, Resolved
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'farmer_phone': self.farmer_phone,
            'category': self.category,
            'details': self.details,
            'status': self.status,
            'created_at': self.created_at.strftime("%Y-%m-%d %H:%M:%S")
        }
