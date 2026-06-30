from flask import Blueprint, request, Response
from app.models import db, Farmer, Order, MarketPrice, CallbackRequest, ChatQuery
from app.services.sms_service import send_sms_notification
from app.services.ai_service import chat_with_advisor
from datetime import datetime, timedelta

gateway_bp = Blueprint('gateway', __name__)

# --- RATE LIMIT CONFIGURATION ---
SMS_QUERY_LIMIT_7_DAYS = 3

# --- MULTILINGUAL DICTIONARIES ---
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
        'callback_success': "END Isicelo sakho samukelwe. Umlingisi wezokulima uzakufonela masinyane.",
        'invalid_option': "END Ukhethe okungasiyo. Ndapota zama njalo.",
        'reg_prompt': "CON Ndapota bhalisa nge-Mobile App loba uthumele u-REGISTER ku 14000 ukuze usebenzise i-SeedPulse.",
        'sms_redirect': "SeedPulse: Nxa ufuna ukukhangela intengo loba ukoda imbeu, thayipha *140# (kumahhala). Nxa ufuna ukubuza i-AI, thayipha ADVICE: [umbuzo].",
        'sms_limit_exceeded': "SeedPulse: Ufinyelele isilinganiso sakho sokubuza kabili {limit} ngeviki. Ndapota sebenzisa i-Android App yethu ukuze ubuze loba nini.",
        'sms_prefix_error': "SeedPulse: Ndapota qala umbuzo wakho ngo 'ADVICE:'. Isibonelo: 'ADVICE: ngiyidyara njani i-SC608?'"
    }
}

# --- 1. USSD GATEWAY ENDPOINT ---
@gateway_bp.route('/ussd', methods=['POST'])
def ussd_callback():
    """
    USSD Hook. Handles stateful USSD sessions with language selection.
    Twilio/Africa's Talking pass parameters:
    - phoneNumber: Client phone number
    - text: accumulated inputs separated by *
    """
    # Get parameters
    phone = request.form.get('phoneNumber') or request.json.get('phone')
    text = request.form.get('text') or request.json.get('text') or ""
    
    if not phone:
        return "END Error: Mobile number missing.", 200

    # Look up registered farmer
    farmer = Farmer.query.filter_by(phone=phone).first()
    
    # If farmer is not registered in the database, prompt them to select language first
    parts = text.split('*') if text else []
    level = len(parts) if text else 0
    
    if not farmer:
        if level == 0:
            return "CON Welcome to SeedPulse / Titambire / Wamukele\nSelect Language:\n1. English\n2. Shona\n3. Ndebele", 200
        elif level == 1:
            lang_opts = {'1': 'ENG', '2': 'SHO', '3': 'NDE'}
            chosen_lang = lang_opts.get(parts[0], 'ENG')
            
            # Create a basic registration row holding language choice
            try:
                new_farmer = Farmer(
                    phone=phone,
                    name="Anonymous USSD User",
                    location="Unassigned",
                    seed_variety=None,
                    language=chosen_lang
                )
                db.session.add(new_farmer)
                db.session.commit()
                
                # Fetch prompt in chosen language
                prompt = TRANSLATIONS[chosen_lang]['reg_prompt']
                return prompt, 200
            except Exception as e:
                db.session.rollback()
                return f"END Error: {str(e)}", 200
        else:
            return f"END Please register first.", 200

    # Read farmer's language choice
    lang = farmer.language if farmer.language in TRANSLATIONS else 'ENG'
    t = TRANSLATIONS[lang]

    # --- USSD MENU FLOW ROUTING ---
    if level == 0:
        return t['menu_main'], 200
        
    elif parts[0] == '1':
        # 1. AI Advisory instructions (tells them to send SMS)
        advice_instruction = (
            "END " + t['sms_prefix_error'] 
            if lang == 'ENG' else 
            "END " + t['sms_prefix_error']
        )
        return advice_instruction, 200
        
    elif parts[0] == '2':
        # 2. Market Prices
        prices_list = MarketPrice.query.limit(4).all()
        lines = [f"{p.commodity}: ${p.price_usd_tonne:.0f}/t" for p in prices_list]
        prices_str = "\n".join(lines)
        return t['menu_prices'].format(prices=prices_str), 200
        
    elif parts[0] == '3':
        # 3. Seed Ordering
        if level == 1:
            return t['menu_order_select'], 200
        elif level == 2:
            return t['menu_depot_select'], 200
        elif level == 3:
            return t['menu_qty_input'], 200
        elif level == 4:
            # Place Order
            qty_str = parts[3]
            try:
                qty = int(qty_str)
            except ValueError:
                return t['invalid_option'], 200
                
            var_opts = {'1': 'SC608', '2': 'SC727', '3': 'SC513'}
            dep_opts = {'1': 'Harare Depot', '2': 'Bulawayo Depot'}
            
            variety = var_opts.get(parts[1], 'SC608')
            depot = dep_opts.get(parts[2], 'Harare Depot')
            
            try:
                order = Order(
                    farmer_phone=phone,
                    variety_name=variety,
                    quantity=qty,
                    depot_name=depot,
                    status='Pending',
                    created_at=datetime.utcnow()
                )
                db.session.add(order)
                db.session.commit()
                
                # Send SMS receipt
                receipt_msg = t['order_success'].format(qty=qty, variety=variety, depot=depot, order_id=order.id)
                send_sms_notification(phone, receipt_msg)
                
                return receipt_msg, 200
            except Exception as e:
                db.session.rollback()
                return f"END Order failed: {str(e)}", 200

    elif parts[0] == '4':
        # 4. Request Callback
        if level == 1:
            return t['callback_options'], 200
        elif level == 2:
            cat_opts = {'1': 'Germination Failure', '2': 'Disease Outbreak', '3': 'General Feedback'}
            category = cat_opts.get(parts[1], 'General Inquiry')
            
            try:
                req = CallbackRequest(
                    farmer_phone=phone,
                    category=category,
                    details="USSD Request",
                    status='Pending',
                    created_at=datetime.utcnow()
                )
                db.session.add(req)
                db.session.commit()
                return t['callback_success'], 200
            except Exception as e:
                db.session.rollback()
                return f"END Request failed: {str(e)}", 200
                
    return t['invalid_option'], 200


# --- 2. SMS GATEWAY ENDPOINT ---
@gateway_bp.route('/sms', methods=['POST'])
def sms_callback():
    """
    Incoming SMS controller with:
    - Prefix checking (starts with ADVICE:)
    - Intent redirection (intercepts prices/ordering keywords -> redirects to USSD)
    - Rate Limiting (7 days query limit)
    """
    phone = request.form.get('From') or request.json.get('phone')
    text = request.form.get('Body') or request.json.get('text') or ""
    
    if not phone or not text:
        return "Missing phone or text", 400
        
    text_clean = text.strip()
    text_lower = text_clean.lower()
    
    # 1. Fetch farmer language
    farmer = Farmer.query.filter_by(phone=phone).first()
    lang = farmer.language if farmer and farmer.language in TRANSLATIONS else 'ENG'
    t = TRANSLATIONS[lang]
    
    # 2. Check prefix "ADVICE:" or "ASK:"
    if not (text_lower.startswith('advice:') or text_lower.startswith('ask:')):
        send_sms_notification(phone, t['sms_prefix_error'])
        return "Ignored - Missing prefix", 200

    # Clean the actual question text
    question = text_clean[7:].strip()
    question_lower = question.lower()
    
    # 3. INTENT REDIRECTION ENGINE (Intercept USSD scopes)
    ussd_triggers = ["price", "cost", "buy", "order", "depot", "shop", "stock", "mitengo", "tenga", "hodha", "intengo", "oda"]
    if any(trigger in question_lower for trigger in ussd_triggers):
        send_sms_notification(phone, t['sms_redirect'])
        return "Redirected to USSD", 200

    # 4. RATE LIMITING ENGINE (7 Days Check)
    one_week_ago = datetime.utcnow() - timedelta(days=7)
    recent_query_count = ChatQuery.query.filter(
        ChatQuery.farmer_phone == phone,
        ChatQuery.timestamp >= one_week_ago
    ).count()
    
    if recent_query_count >= SMS_QUERY_LIMIT_7_DAYS:
        send_sms_notification(phone, t['sms_limit_exceeded'].format(limit=SMS_QUERY_LIMIT_7_DAYS))
        return "Rate limited", 200

    # 5. Route to Multilingual AI Service
    variety = farmer.seed_variety if farmer else None
    try:
        response_text, topic = chat_with_advisor(question, variety, lang)
        
        # Save query log
        query_log = ChatQuery(
            farmer_phone=phone,
            variety_name=variety,
            query_text=question,
            response_text=response_text,
            topic=topic,
            language=lang,
            timestamp=datetime.utcnow()
        )
        db.session.add(query_log)
        db.session.commit()
        
        # Dispatch AI answer via SMS gateway
        send_sms_notification(phone, response_text)
        return "AI Answer dispatched via SMS", 200
        
    except Exception as e:
        db.session.rollback()
        send_sms_notification(phone, f"Service error: {str(e)}")
        return "Internal Error", 200
