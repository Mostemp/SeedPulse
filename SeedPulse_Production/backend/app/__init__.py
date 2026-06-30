import os
import json
from flask import Flask
from flask_cors import CORS
from app.models import db, Variety, Depot, MarketPrice

def create_app():
    app = Flask(__name__, template_folder='templates', static_folder='static')
    
    # Load configurations
    app.config.from_object('config.Config')
    
    # Enable CORS
    CORS(app)
    
    # Initialize DB
    db.init_app(app)
    
    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.chat import chat_bp
    from app.routes.orders import orders_bp
    from app.routes.gateway import gateway_bp
    from app.routes.admin import admin_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(chat_bp, url_prefix='/api')
    app.register_blueprint(orders_bp, url_prefix='/api')
    app.register_blueprint(gateway_bp, url_prefix='/api/gateway')
    app.register_blueprint(admin_bp, url_prefix='/api')

    # Seed Database on initial setup
    with app.app_context():
        db.create_all()
        seed_production_data()
        
    return app

def seed_production_data():
    # 1. Varieties
    if Variety.query.count() == 0:
        varieties = [
            Variety(name="SC608", type="Maize", description="Very early maturing white maize hybrid. Excellent drought tolerance in dry regions.", days_to_maturity=110, yield_potential="5 - 7 t/ha", features=json.dumps(["Drought tolerant", "Early maturing", "Grey leaf spot resistant"])),
            Variety(name="SC727", type="Maize", description="Late maturing white maize hybrid. Outstanding yield potential. Requires high rainfall or irrigation.", days_to_maturity=140, yield_potential="10 - 15 t/ha", features=json.dumps(["Ultra-high yield", "Excellent standability", "Large cobs"])),
            Variety(name="SC513", type="Maize", description="Early maturing white maize hybrid. Popular and versatile crop across Zimbabwe.", days_to_maturity=120, yield_potential="6 - 8 t/ha", features=json.dumps(["Heat tolerant", "Versatile", "Fast dry-down"])),
            Variety(name="SC Saga", type="Soybean", description="Medium maturing soybean variety with high oil content and shattering resistance.", days_to_maturity=125, yield_potential="3.5 - 4.5 t/ha", features=json.dumps(["Shatter resistant", "Lodging resistant"])),
            Variety(name="SC Serena", type="Wheat", description="Winter bread wheat variety. Strong straw and rust resistance.", days_to_maturity=115, yield_potential="8 - 10 t/ha", features=json.dumps(["Disease resistant", "Baking quality"]))
        ]
        db.session.bulk_save_objects(varieties)
        db.session.commit()

    # 2. Depots
    if Depot.query.count() == 0:
        depots = [
            Depot(name="Harare Depot", location="1 Metcalfe Road, Stapleford, Harare", contact="+263 242 308041"),
            Depot(name="Bulawayo Depot", location="18 Steelworks Road, Bulawayo", contact="+263 9 78001"),
            Depot(name="Gweru Depot", location="24 Coventry Road, Light Industrial Sites, Gweru", contact="+263 54 221021"),
            Depot(name="Mutare Depot", location="12 Park Road, Mutare", contact="+263 20 64412"),
            Depot(name="Masvingo Depot", location="68 Industrial Road, Masvingo", contact="+263 39 262112")
        ]
        db.session.bulk_save_objects(depots)
        db.session.commit()

    # 3. Market Prices
    if MarketPrice.query.count() == 0:
        prices = [
            MarketPrice(commodity="White Maize", price_usd_tonne=335.0, trend="UP"),
            MarketPrice(commodity="Soybeans", price_usd_tonne=580.0, trend="UP"),
            MarketPrice(commodity="Wheat", price_usd_tonne=420.0, trend="STABLE"),
            MarketPrice(commodity="Sorghum", price_usd_tonne=280.0, trend="DOWN"),
            MarketPrice(commodity="Groundnuts", price_usd_tonne=720.0, trend="UP")
        ]
        db.session.bulk_save_objects(prices)
        db.session.commit()
