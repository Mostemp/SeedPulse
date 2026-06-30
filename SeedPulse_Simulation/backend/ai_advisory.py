import os
import re

try:
    import google.generativeai as genai
except ImportError:
    genai = None

api_key = os.environ.get('GEMINI_API_KEY')
if api_key and genai:
    genai.configure(api_key=api_key)

VARIETY_KNOWLEDGE = {
    "SC608": {
        "description": "Very early maturing white maize hybrid. Highly drought tolerant.",
        "planting": "Plant at 5cm depth in moist soil, or 7.5cm in dry soil. Spacing is 75cm between rows and 25cm between plants (approx. 53,000 plants/ha).",
        "fertilization": "Apply Compound D at 300-400 kg/ha at planting. Top dress with Ammonium Nitrate (AN) at 250-350 kg/ha at 4-6 weeks.",
        "disease": "Good Grey Leaf Spot (GLS) and Cob Rot resistance. Scout for Fall Armyworm and apply Emamectin benzoate early.",
        "harvest": "Matures in 110 days. Ready when black layer forms at kernel tip or moisture drops below 14%.",
        "yield": "Yield potential: 5 to 7 tonnes per hectare in dry to medium-rainfall areas."
    },
    "SC727": {
        "description": "Late maturing white maize hybrid. Highest yield potential.",
        "planting": "Requires deep fertile soil. Spacing: 75cm rows, 22-25cm between plants (53,000-60,000 plants/ha).",
        "fertilization": "High feeder. Compound D at 400-500 kg/ha. Top dress AN at 400 kg/ha split (4 weeks & 7 weeks).",
        "disease": "Outstanding standability (lodging resistance). Monitor Leaf Blight in humid regions.",
        "harvest": "Matures in 140 days. Harvest on time to prevent termite damage.",
        "yield": "Yield potential: 10 to 15 tonnes per hectare."
    },
    "SC513": {
        "description": "Early maturing white maize hybrid. Reliable under dry spells.",
        "planting": "Spacing: 75cm by 25cm. Depth 5cm. Highly versatile.",
        "fertilization": "Compound D at 300 kg/ha. AN top dressing at 200-300 kg/ha.",
        "disease": "Strong tolerance to Maize Streak Virus (MSV) and Cob Rot.",
        "harvest": "Matures in 120 days. Fast dry-down rate.",
        "yield": "Yield potential: 6 to 8 tonnes per hectare."
    },
    "SC Saga": {
        "description": "Medium maturing soybean variety. Shatter-resistant.",
        "planting": "Spacing: 45cm rows, 5cm spacing. Sowing depth 3-4cm. Inoculate seeds with Rhizobium strain.",
        "fertilization": "SSP at 200-300 kg/ha. Avoid high nitrogen.",
        "disease": "Excellent resistance to Frogeye leaf spot and Soybean Rust.",
        "harvest": "Harvest when pods turn brown and seeds rattle inside.",
        "yield": "Yield potential: 3.5 to 4.5 tonnes per hectare."
    },
    "SC Serena": {
        "description": "High yielding bread wheat variety with rust resistance.",
        "planting": "Winter wheat. Plant in May. Spacing: 15-20cm rows. Depth 3cm.",
        "fertilization": "Compound X or D at 400 kg/ha. Top dress AN at 250-300 kg/ha during tillering.",
        "disease": "Strong rust resistance. Monitor for powdery mildew.",
        "harvest": "Harvest when grain is hard and dry (moisture < 12.5%).",
        "yield": "Yield potential: 8 to 10 tonnes per hectare."
    }
}

MOCK_RESPONSES = {
    "ENG": {
        "planting": "Plant seeds at 5cm deep in moist soil, or 7.5cm in dry soil. Spacing is 75cm between rows and 25cm between plants.",
        "fertilizer": "Apply basal Compound D at planting (300kg/ha) and AN top dressing at 4-6 weeks (250kg/ha).",
        "disease": "Scout twice weekly. If Fall Armyworm is detected, apply Emamectin benzoate early to prevent crop damage.",
        "harvest": "Harvest when moisture drops below 14%. Check for a black layer at the tip of the kernels.",
        "default": "Welcome to SeedPulse AI. Please ask about planting depth, spacing, fertilizer rates, or pest controls."
    },
    "SHO": {
        "planting": "Dyara chibage chakadzika 5cm muvhu rine hunyoro kana 7.5cm muvhu rakaoma. Mitsara inofanira kunge yakarukana 75cm, chibage chakasimwa 25cm.",
        "fertilizer": "Isa fotereza yerudzi rweCompound D pakudyara (300kg/ha). Isa Ammonium Nitrate (AN) chibage chane mavhiki mana kusvika kune matanhatu (250kg/ha).",
        "disease": "Tarisa munda kaviri pasvondo. Ukawana chipfukuto cheFall Armyworm, faya mishonga yakaita seEmamectin benzoate nguva ichipo.",
        "harvest": "Koirai chibage kana hunyoro hwacho hwadzikira pasi pe14%. Tarisai katsiva katema panoperera tsanga yega yega.",
        "default": "Gamuchirai kuSeedPulse AI. Bvunzai nezvekudyara, spacing, fotereza, kana zvipfukuto."
    },
    "NDE": {
        "planting": "Gubhela umumbu phansi 5cm emhlabathini olomswakama loba 7.5cm enhlabathini eziyileyo. Izihlahla kazibe lomgamo ongamamitha angu 75cm phakathi kwemizila, njalo u-25cm phakathi kwezihlahla.",
        "fertilizer": "Faka umquba Compound D ngesikhathi ugubhela (300kg/ha). Faka i-Ammonium Nitrate (AN) umumbu usulamasonto ama-4 kusiya kwayi-6 (250kg/ha).",
        "disease": "Hlola isimu yakho kabili ngeviki. Uma ubona isiphungumangwana (Fall Armyworm), fafaza imithi efaneleyo efana le-Emamectin benzoate.",
        "harvest": "Vuna umumbu uma umswakama ususehle ngaphansi kuka 14%. Khangela ichashazi elimnyama ekupheleni kwenhlamvu ngayinye.",
        "default": "Wamukelekile kuSeedPulse AI. Buza mayelana lokugubhela, umgamo wezihlahla, ukufaka umquba, loba izibungu zokhula."
    }
}

def generate_advisory_response(query: str, variety_name: str = None, farmer_language: str = 'ENG') -> tuple[str, str]:
    query_lower = query.lower()
    
    # Identify Topic
    topic = "General"
    if any(x in query_lower for x in ["plant", "space", "depth", "sow", "dyar", "spacing", "gubhel"]):
        topic = "Planting"
    elif any(x in query_lower for x in ["fertilizer", "urea", "an", "compound", "nitrogen", "yellow", "fotereza", "umquba"]):
        topic = "Fertilization"
    elif any(x in query_lower for x in ["disease", "pest", "worm", "rot", "spots", "streak", "zvipfukuto", "chipfukuto", "izibungu"]):
        topic = "Disease"
    elif any(x in query_lower for x in ["harvest", "mature", "dry", "moisture", "koir", "vun"]):
        topic = "Harvesting"
        
    # Auto-detect language if not explicitly mapped
    lang = farmer_language if farmer_language in MOCK_RESPONSES else 'ENG'
    if lang == 'ENG':
        if any(w in query_lower for w in ["sei", "riini", "kupi", "cheka", "anopiwa"]):
            lang = 'SHO'
        elif any(w in query_lower for w in ["nini", "ngaphi", "ubani", "faka"]):
            lang = 'NDE'

    # Try Gemini API if available
    if api_key and genai:
        try:
            lang_instruction = "Respond to the user in English."
            if lang == 'SHO':
                lang_instruction = "Respond to the user in native Shona (Chishona). Keep instructions clear and agronomically accurate."
            elif lang == 'NDE':
                lang_instruction = "Respond to the user in native Ndebele (Sindebele). Keep instructions clear and agronomically accurate."
            
            system_prompt = (
                f"You are the Seed Co Agronomist Bot. You help Zimbabwean smallholder farmers with variety-specific advice.\n"
                f"Knowledge Base: {str(VARIETY_KNOWLEDGE)}\n\n"
                f"INSTRUCTIONS:\n"
                f"- The farmer's language code preference is: {lang}.\n"
                f"- {lang_instruction}\n"
                f"- Keep the response concise, informative, and friendly. Max 140 words.\n"
                f"- User Query: {query}\n"
                f"- Current selected variety context: {variety_name or 'Not specified'}"
            )
            
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content(system_prompt)
            return response.text, topic
            
        except Exception as e:
            print(f"Gemini API Error: {e}. Falling back to rule-based engine.")

    # Retrieve Response
    variety = None
    if variety_name and variety_name in VARIETY_KNOWLEDGE:
        variety = variety_name
    else:
        for key in VARIETY_KNOWLEDGE.keys():
            if key.lower() in query_lower:
                variety = key
                break
                
    if variety:
        info = VARIETY_KNOWLEDGE[variety]
        intro = f"Regarding **{variety}** ({info['description']}):\n\n"
        if lang == 'SHO':
            intro = f"Nezve mbeu ye **{variety}**:\n\n"
        elif lang == 'NDE':
            intro = f"Mayelana le mbeu ye **{variety}**:\n\n"
            
        if topic == "Planting":
            response = intro + info["planting"]
        elif topic == "Fertilization":
            response = intro + info["fertilization"]
        elif topic == "Disease":
            response = intro + info["disease"]
        elif topic == "Harvesting":
            response = intro + info["harvest"]
        else:
            response = (
                f"SeedPulse ({variety}):\n"
                f"- Description: {info['description']}\n"
                f"- Spacing: {info['planting']}\n"
                f"- Fertilizer: {info['fertilization']}"
            )
    else:
        # Fallback to rules tables
        responses = MOCK_RESPONSES[lang]
        if topic == "Planting":
            response = responses["planting"]
        elif topic == "Fertilization":
            response = responses["fertilizer"]
        elif topic == "Disease":
            response = responses["disease"]
        elif topic == "Harvesting":
            response = responses["harvest"]
        else:
            response = responses["default"]
            
    return response, topic

def generate_admin_advisory_response(query: str, context_str: str) -> str:
    if not (api_key and genai):
        return "AI Advisor is currently unavailable. Please check your GEMINI_API_KEY configuration."
        
    try:
        system_prompt = (
            "You are the Seed Co Strategic AI Advisor, providing insights directly to Seed Co Administrators. "
            "Your role is to analyze market trends, advise on when to buy what and where, interpret current market prices, "
            "understand climatic conditions for various places in Zimbabwe, advise which seed type is most preferable for a region, "
            "and guide in formulating new seed varieties if existing ones do not meet a region's climatic needs.\n\n"
            f"Here is the current live Seed Co Context (Prices, Varieties, etc.):\n{context_str}\n\n"
            "Climatic Reference for Zimbabwe:\n"
            "- Region I (e.g., Eastern Highlands): High rainfall (>1000mm), cool temps. Best for late-maturing maize (SC727).\n"
            "- Region II (e.g., Mashonaland, Harare, Mazowe): Intensive farming, reliable rainfall (750-1000mm). Good for SC727, SC608, soybeans.\n"
            "- Region III (e.g., Midlands, Gweru): Semi-intensive, moderate rainfall (650-800mm), prone to mid-season dry spells. SC513 or SC608 recommended.\n"
            "- Region IV & V (e.g., Masvingo, Matabeleland, Bulawayo): Low and erratic rainfall (<650mm), hot. Requires drought-tolerant crops (Sorghum, SC608).\n\n"
            "INSTRUCTIONS:\n"
            "- Provide highly professional, data-driven, and strategic advice.\n"
            "- Format your response using markdown. Keep it concise but deeply analytical.\n"
            "- Use the provided context to anchor your prices and variety recommendations.\n"
            f"- Admin Query: {query}"
        )
        
        model = genai.GenerativeModel('gemini-1.5-pro')
        response = model.generate_content(system_prompt)
        return response.text
    except Exception as e:
        print(f"Admin Gemini API Error: {e}")
        return f"I encountered an error while processing your request: {str(e)}"
