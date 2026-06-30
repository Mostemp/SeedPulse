import os
import json
import sqlite3
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, render_template

from database import init_db, get_db_connection
from ai_advisory import generate_advisory_response, generate_admin_advisory_response

app = Flask(__name__)

# Ensure DB is initialized
init_db()

# --- CONSTANTS & MULTILINGUAL UI ---
SMS_QUERY_LIMIT_7_DAYS = 3

TRANSLATIONS = {
    'ENG': {
        'menu_main': "CON SeedPulse Hub:\n1. AI Advisory\n2. Market Prices\n3. Seed Ordering\n4. Request Callback",
        'menu_prices': "END Live Prices:\n{prices}",
        'menu_order_select': "CON Order Seed:\n1. SC608\n2. SC727\n3. SC513",
        'menu_depot_select': "CON Select Depot:\n1. Harare Depot\n2. Bulawayo Depot",
        'menu_qty_input': "CON Enter Quantity (bags):",
        'order_success': "END Order of {qty} bags of {variety} sent to {depot}. Order ID: #{order_id}.",
        'callback_options': "CON Request Callback:\n1. Germination Issue\n2. Disease Report\n3. General Inquiry",
        'callback_success': "END Call request submitted. An agronomist will contact you shortly.",
        'invalid_option': "END Invalid option. Please try again.",
        'reg_prompt': "CON Please register via the Android App or text REGISTER to 14000 to use SeedPulse.",
        'sms_redirect': "SeedPulse: To check prices or order seeds, please dial *140# (free of data charges). For custom AI advice, reply with ADVICE: [your query].",
        'sms_limit_exceeded': "SeedPulse: You have reached your limit of {limit} queries per week. Please download our Android App for unlimited advisory.",
        'sms_prefix_error': "SeedPulse: Please start your question with 'ADVICE:'. Example: 'ADVICE: how do I plant SC608?'"
    },
    'SHO': {
        'menu_main': "CON SeedPulse Sarudza:\n1. Mazano eMbeu (AI)\n2. Mitengo yeZvirimwa\n3. Kuhodha Mbeu\n4. Kumbira Kufonerwa",
        'menu_prices': "END Mitengo yepamusika:\n{prices}",
        'menu_order_select': "CON Sarudza Mbeu:\n1. SC608\n2. SC727\n3. SC513",
        'menu_depot_select': "CON Sarudza Depot:\n1. Harare Depot\n2. Bulawayo Depot",
        'menu_qty_input': "CON Isa huwandu hwemabhegi:",
        'order_success': "END Chikumbiro chemabhegi {qty} embeu ye {variety} chatumirwa ku {depot}. Order ID: #{order_id}.",
        'callback_options': "CON Kumbira Kufonerwa:\n1. Mbeu isina kumera\n2. Zvirwere mumunda\n3. Zvimwe zvichemo",
        'callback_success': "END Chikumbiro chenyu chatambirwa. Mumiriri wezvekurima achakufonerai munguva pfupi.",
        'invalid_option': "END Sarudzo isiri iyo. Ndapota edzai zvakare.",
        'reg_prompt': "CON Ndapota nyoresai zita renyu pane Mobile App kana kutumira shoko rekuti REGISTER ku 14000 kuti mushandise SeedPulse.",
        'sms_redirect': "SeedPulse: Kuti uone mitengo kana kuhodha mbeu, ndapota dzvanya *140# (hazvibhadharwi). Kuti uwane mazano eAI, pinda nekuti ADVICE: [mubvunzo].",
        'sms_limit_exceeded': "SeedPulse: Masvika pamwero wekubvunza zvakapetwa ka {limit} pasvondo. Ndapota shandisai Android App yedu kuti mubvunze chero nguva.",
        'sms_prefix_error': "SeedPulse: Ndapota tangai mubvunzo wenyu nerekuti 'ADVICE:'. Semuenzaniso: 'ADVICE: ndodyara sei SC608?'"
    },
    'NDE': {
        'menu_main': "CON SeedPulse Wamukelekile:\n1. Abalondolozi Bembeu (AI)\n2. Intengo yezilimo\n3. Oda Imbeu\n4. Cela ucingo",
        'menu_prices': "END Intengo yezilimo:\n{prices}",
        'menu_order_select': "CON Khetha Imbeu:\n1. SC608\n2. SC727\n3. SC513",
        'menu_depot_select': "CON Khetha i-Depot:\n1. Harare Depot\n2. Bulawayo Depot",
        'menu_qty_input': "CON Faka inani lamabhegi:",
        'order_success': "END Isicelo sakho samabhegi {qty} embeu ye {variety} sithunyelwe ku {depot}. Order ID: #{order_id}.",
        'callback_options': "CON Cela Ucingo:\n1. Imbeu engamelanga\n2. Izilwanyana emasimini\n3. Ezinye izikhalazo",
        'callback_success': "END Isicelo sakho samukelwe. Umlondolozi wezokulima uzakufonela masinyane.",
        'invalid_option': "END Ukhethe okungasiyo. Ndapota zama njalo.",
        'reg_prompt': "CON Ndapota bhalisa nge-Mobile App loba uthumele u-REGISTER ku 14000 ukuze usebenzise i-SeedPulse.",
        'sms_redirect': "SeedPulse: Nxa ufuna ukukhangela intengo loba ukoda imbeu, thayipha *140# (kumahhala). Nxa ufuna ukubuza i-AI, thayipha ADVICE: [umbuzo].",
        'sms_limit_exceeded': "SeedPulse: Ufinyelele isilinganiso sakho sokubuza kabili {limit} ngeviki. Ndapota sebenzisa i-Android App yethu ukuze ubuze loba nini.",
        'sms_prefix_error': "SeedPulse: Ndapota qala umbuzo wakho ngo 'ADVICE:'. Isibonelo: 'ADVICE: ngiyidyara njani i-SC608?'"
    }
}

@app.route('/')
def index():
    return render_template('simulator.html')

# --- API ENDPOINTS FOR FARMER APP & SIMULATOR ---

@app.route('/api/register', methods=['POST'])
def register_farmer():
    data = request.json or {}
    phone = data.get('phone')
    name = data.get('name')
    location = data.get('location')
    seed_variety = data.get('seed_variety')
    language = data.get('language', 'ENG')
    
    if not phone or not name or not location:
        return jsonify({"success": False, "message": "Phone, name, and location are required."}), 400
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT OR REPLACE INTO farmers (phone, name, location, seed_variety, language, registered_at) VALUES (?, ?, ?, ?, ?, ?)",
            (phone, name, location, seed_variety, language, now)
        )
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "Farmer registered successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/farmer/<phone>', methods=['GET'])
def get_farmer(phone):
    conn = get_db_connection()
    farmer = conn.execute("SELECT * FROM farmers WHERE phone = ?", (phone,)).fetchone()
    conn.close()
    if farmer:
        return jsonify({"success": True, "farmer": dict(farmer)})
    return jsonify({"success": False, "message": "Farmer not found."}), 404

@app.route('/api/varieties', methods=['GET'])
def get_varieties():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM varieties").fetchall()
    conn.close()
    varieties = []
    for r in rows:
        d = dict(r)
        d['features'] = json.loads(d['features'])
        varieties.append(d)
    return jsonify({"success": True, "varieties": varieties})

@app.route('/api/depots', methods=['GET'])
def get_depots():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM depots").fetchall()
    depots = [dict(r) for r in rows]
    conn.close()
    return jsonify({"success": True, "depots": depots})

@app.route('/api/market-prices', methods=['GET'])
def get_market_prices():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM market_prices").fetchall()
    prices = [dict(r) for r in rows]
    conn.close()
    return jsonify({"success": True, "prices": prices})

@app.route('/api/orders', methods=['POST'])
def place_order():
    data = request.json or {}
    phone = data.get('phone')
    variety_name = data.get('variety_name')
    quantity = data.get('quantity')
    depot_name = data.get('depot_name')
    
    if not phone or not variety_name or not quantity or not depot_name:
        return jsonify({"success": False, "message": "All fields are required."}), 400
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO orders (farmer_phone, variety_name, quantity, depot_name, status, created_at) VALUES (?, ?, ?, ?, 'Pending', ?)",
            (phone, variety_name, int(quantity), depot_name, now)
        )
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "Order requested successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/callback', methods=['POST'])
def place_callback():
    data = request.json or {}
    phone = data.get('phone')
    category = data.get('category')
    details = data.get('details')
    
    if not phone or not category:
        return jsonify({"success": False, "message": "Phone and category are required."}), 400
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO callback_requests (farmer_phone, category, details, status, created_at) VALUES (?, ?, ?, 'Pending', ?)",
            (phone, category, details, now)
        )
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "Callback request submitted."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/chat', methods=['POST'])
def chat_advisory():
    data = request.json or {}
    phone = data.get('phone')
    query_text = data.get('query')
    variety_name = data.get('variety_name')
    
    if not query_text:
        return jsonify({"success": False, "message": "Query text is required."}), 400
        
    language = 'ENG'
    if phone:
        conn = get_db_connection()
        farmer = conn.execute("SELECT seed_variety, language FROM farmers WHERE phone = ?", (phone,)).fetchone()
        conn.close()
        if farmer:
            if not variety_name:
                variety_name = farmer['seed_variety']
            
    response_text, topic = generate_advisory_response(query_text, variety_name, language)
    
    # Log query
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO chat_queries (farmer_phone, variety_name, query_text, response_text, topic, language, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (phone, variety_name, query_text, response_text, topic, language, now)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error logging chat query: {e}")
        
    return jsonify({"success": True, "response": response_text, "topic": topic})

# --- ADMIN API ENDPOINTS (DASHBOARD METRICS) ---

@app.route('/api/admin/metrics', methods=['GET'])
def get_admin_metrics():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    total_farmers = cursor.execute("SELECT COUNT(*) FROM farmers").fetchone()[0]
    pending_orders = cursor.execute("SELECT COUNT(*) FROM orders WHERE status = 'Pending'").fetchone()[0]
    total_orders = cursor.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    total_queries = cursor.execute("SELECT COUNT(*) FROM chat_queries").fetchone()[0]
    pending_callbacks = cursor.execute("SELECT COUNT(*) FROM callback_requests WHERE status = 'Pending'").fetchone()[0]
    
    # Distributions
    regions_data = cursor.execute("SELECT location, COUNT(*) as count FROM farmers GROUP BY location").fetchall()
    regions = {r['location']: r['count'] for r in regions_data}
    
    variety_popularity_data = cursor.execute("SELECT variety_name, SUM(quantity) as qty FROM orders GROUP BY variety_name").fetchall()
    variety_popularity = {v['variety_name']: v['qty'] for v in variety_popularity_data if v['qty'] is not None}
    
    queries_by_topic_data = cursor.execute("SELECT topic, COUNT(*) as count FROM chat_queries GROUP BY topic").fetchall()
    queries_by_topic = {q['topic']: q['count'] for q in queries_by_topic_data}
    
    # Lists
    recent_farmers_data = cursor.execute("SELECT * FROM farmers ORDER BY registered_at DESC LIMIT 5").fetchall()
    recent_farmers = [dict(r) for r in recent_farmers_data]
    
    recent_orders_data = cursor.execute("SELECT * FROM orders ORDER BY created_at DESC LIMIT 5").fetchall()
    recent_orders = [dict(r) for r in recent_orders_data]
    
    recent_callbacks_data = cursor.execute("SELECT * FROM callback_requests ORDER BY created_at DESC LIMIT 5").fetchall()
    recent_callbacks = [dict(r) for r in recent_callbacks_data]
    
    # Needed for local sandbox SMS reflection
    recent_queries_data = cursor.execute("SELECT * FROM chat_queries ORDER BY timestamp DESC LIMIT 5").fetchall()
    recent_queries = [dict(r) for r in recent_queries_data]
    
    conn.close()
    
    return jsonify({
        "success": True,
        "metrics": {
            "total_farmers": total_farmers,
            "pending_orders": pending_orders,
            "total_orders": total_orders,
            "total_queries": total_queries,
            "pending_callbacks": pending_callbacks,
            "regions": regions,
            "variety_popularity": variety_popularity,
            "queries_by_topic": queries_by_topic,
            "recent_farmers": recent_farmers,
            "recent_orders": recent_orders,
            "recent_callbacks": recent_callbacks,
            "recent_queries": recent_queries
        }
    })

@app.route('/api/admin/order-update', methods=['POST'])
def update_order_status():
    data = request.json or {}
    order_id = data.get('order_id')
    status = data.get('status')
    
    if not order_id or not status:
        return jsonify({"success": False, "message": "Order ID and status are required."}), 400
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": f"Order status updated to {status}."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/callback-resolve', methods=['POST'])
def resolve_callback():
    data = request.json or {}
    callback_id = data.get('callback_id')
    
    if not callback_id:
        return jsonify({"success": False, "message": "Callback request ID is required."}), 400
        
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE callback_requests SET status = 'Resolved' WHERE id = ?", (callback_id,))
        conn.commit()
        conn.close()
        return jsonify({"success": True, "message": "Callback marked resolved."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/admin/chat', methods=['POST'])
def admin_chat_advisory():
    data = request.json or {}
    query_text = data.get('query')
    
    if not query_text:
        return jsonify({"success": False, "message": "Query text is required."}), 400
        
    try:
        conn = get_db_connection()
        prices_data = conn.execute("SELECT * FROM market_prices").fetchall()
        prices = [dict(r) for r in prices_data]
        
        varieties_data = conn.execute("SELECT name, type, yield_potential, days_to_maturity FROM varieties").fetchall()
        varieties = [dict(r) for r in varieties_data]
        
        conn.close()
        
        context_str = f"Market Prices: {json.dumps(prices)}\nSeed Varieties: {json.dumps(varieties)}"
        
        response_text = generate_admin_advisory_response(query_text, context_str)
        
        return jsonify({"success": True, "response": response_text})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# --- GATEWAYS (USSD & SMS SANDBOX MOCKS) ---

@app.route('/api/gateway/sms', methods=['POST'])
def gateway_sms():
    data = request.json or {}
    phone = data.get('phone')
    text = data.get('text', '')
    
    if not phone or not text:
        return "Missing parameters", 400
        
    text_clean = text.strip()
    text_lower = text_clean.lower()
    
    conn = get_db_connection()
    farmer = conn.execute("SELECT * FROM farmers WHERE phone = ?", (phone,)).fetchone()
    conn.close()
    
    lang = 'ENG'
    t = TRANSLATIONS['ENG']
    
    # 1. Prefix check
    if not (text_lower.startswith('advice:') or text_lower.startswith('ask:')):
        return t['sms_prefix_error']
        
    question = text_clean[7:].strip()
    question_lower = question.lower()
    
    # 2. Intent redirect
    ussd_triggers = ["price", "cost", "buy", "order", "depot", "shop", "stock", "mitengo", "tenga", "hodha", "intengo", "oda"]
    if any(trig in question_lower for trig in ussd_triggers):
        return t['sms_redirect']
        
    # 3. Rate limiting (last 7 days query count)
    try:
        conn = get_db_connection()
        one_week_ago = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
        count = conn.execute("SELECT COUNT(*) FROM chat_queries WHERE farmer_phone = ? AND timestamp >= ?", (phone, one_week_ago)).fetchone()[0]
        conn.close()
        
        if count >= SMS_QUERY_LIMIT_7_DAYS:
            return t['sms_limit_exceeded'].format(limit=SMS_QUERY_LIMIT_7_DAYS)
    except Exception as e:
        print(f"Error checking rate limit: {e}")
        
    # 4. Generate AI advisory and Log
    variety = farmer['seed_variety'] if farmer else None
    response_text, topic = generate_advisory_response(question, variety, lang)
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO chat_queries (farmer_phone, variety_name, query_text, response_text, topic, language, timestamp) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (phone, variety, question, response_text, topic, lang, now)
        )
        conn.commit()
        conn.close()
    except Exception as e:
         print(f"Error logging SMS: {e}")
         
    return response_text

@app.route('/api/gateway/ussd', methods=['POST'])
def gateway_ussd():
    data = request.json or {}
    phone = data.get('phone')
    text = data.get('text', '')
    
    if not phone:
        return "END Phone parameter missing.", 200
        
    conn = get_db_connection()
    farmer = conn.execute("SELECT * FROM farmers WHERE phone = ?", (phone,)).fetchone()
    conn.close()
    
    parts = text.split('*') if text else []
    level = len(parts) if text else 0
    
    # 1. Unregistered User -> Select Language
    if not farmer:
        if level == 0:
            return "CON Welcome to SeedPulse / Titambire / Wamukele\nSelect Language:\n1. English\n2. Shona\n3. Ndebele"
        elif level == 1:
            lang_opts = {'1': 'ENG', '2': 'SHO', '3': 'NDE'}
            chosen_lang = lang_opts.get(parts[0], 'ENG')
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute(
                    "INSERT INTO farmers (phone, name, location, seed_variety, language, registered_at) VALUES (?, 'Anonymous USSD User', 'Unassigned', NULL, ?, ?)",
                    (phone, chosen_lang, now)
                )
                conn.commit()
                conn.close()
                return TRANSLATIONS['ENG']['reg_prompt']
            except Exception as e:
                return f"END Registration failed: {str(e)}"
        else:
            return "END Please register first."

    # 2. Registered Menu Routing
    t = TRANSLATIONS['ENG']
    
    if level == 0:
        return t['menu_main']
        
    elif parts[0] == '1':
        # AI instructions
        return "END " + t['sms_prefix_error']
        
    elif parts[0] == '2':
        # Live Prices
        conn = get_db_connection()
        prices = conn.execute("SELECT * FROM market_prices LIMIT 4").fetchall()
        conn.close()
        price_lines = [f"{p['commodity']}: ${p['price_usd_tonne']:.0f}/t" for p in prices]
        return t['menu_prices'].format(prices="\n".join(price_lines))
        
    elif parts[0] == '3':
        # Seed Ordering
        if level == 1:
            return t['menu_order_select']
        elif level == 2:
            return t['menu_depot_select']
        elif level == 3:
            return t['menu_qty_input']
        elif level == 4:
            qty_str = parts[3]
            try:
                qty = int(qty_str)
            except ValueError:
                return t['invalid_option']
                
            var_opts = {'1': 'SC608', '2': 'SC727', '3': 'SC513'}
            dep_opts = {'1': 'Harare Depot', '2': 'Bulawayo Depot'}
            
            variety = var_opts.get(parts[1], 'SC608')
            depot = dep_opts.get(parts[2], 'Harare Depot')
            
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute(
                    "INSERT INTO orders (farmer_phone, variety_name, quantity, depot_name, status, created_at) VALUES (?, ?, ?, ?, 'Pending', ?)",
                    (phone, variety, qty, depot, now)
                )
                order_id = cursor.lastrowid
                conn.commit()
                conn.close()
                return t['order_success'].format(qty=qty, variety=variety, depot=depot, order_id=order_id)
            except Exception as e:
                return f"END Order failed: {str(e)}"
                
    elif parts[0] == '4':
        # Request Callback
        if level == 1:
            return t['callback_options']
        elif level == 2:
            cat_opts = {'1': 'Germination Failure', '2': 'Disease Outbreak', '3': 'General Inquiry'}
            category = cat_opts.get(parts[1], 'General Inquiry')
            try:
                conn = get_db_connection()
                cursor = conn.cursor()
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute(
                    "INSERT INTO callback_requests (farmer_phone, category, details, status, created_at) VALUES (?, ?, 'USSD Session Request', 'Pending', ?)",
                    (phone, category, now)
                )
                conn.commit()
                conn.close()
                return t['callback_success']
            except Exception as e:
                return f"END Request failed: {str(e)}"
                
    return t['invalid_option']

# Backwards compatibility endpoints mapping USSD simulations
@app.route('/api/ussd', methods=['POST'])
def ussd_compatibility():
    # Maps phone mockup dials directly
    phone = request.form.get('phoneNumber') or request.json.get('phone')
    text = request.form.get('text') or request.json.get('text') or ""
    return gateway_ussd()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
