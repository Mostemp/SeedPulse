import os
import re
import json
try:
    import google.generativeai as genai
    _genai_available = True
except ImportError:
    genai = None
    _genai_available = False

# Variety details to embed as context for Gemini system prompt
VARIETY_AGRONOMY_CONTEXT = """
You are the Seed Co Agronomist Bot. You help Zimbabwean smallholder farmers with variety-specific advice.
Only provide factual advice based on the following specific Seed Co varieties:

1. SC608 (Maize):
   - Type: Very early maturing white maize hybrid (110-120 days).
   - Planting Spacing & Population: 75cm between rows, 25cm between plants. Target 53,000 plants per hectare. Sowing depth: 5cm in moist soil, 7.5cm in dry soil.
   - Fertilization: Basal Compound D (7:14:7) at 300-400 kg/ha at planting. Top dressing Ammonium Nitrate (AN) at 250-350 kg/ha at 4-6 weeks after emergence.
   - Disease Profile: Good Grey Leaf Spot (GLS) and Cob Rot tolerance. Scout for Fall Armyworm and use Emamectin benzoate to spray if infested.
   - Yield Potential: 5 - 7 tonnes per hectare. Suitable for dry regions (Region 4/5) due to high drought tolerance.

2. SC727 (Maize):
   - Type: Late maturing white maize hybrid (135-145 days).
   - Planting Spacing: 75cm between rows, 22-25cm between plants. Target 53,000 - 60,000 plants/ha. Needs deep, high-rainfall/irrigation soil.
   - Fertilization: High feeder. Compound D at 400-500 kg/ha. Top dressing AN at 400 kg/ha split in two applications (4 weeks and 7 weeks).
   - Disease Profile: Exceptional standability (lodging resistance). Monitor Leaf Blight in humid regions.
   - Yield Potential: 10 - 15 tonnes per hectare. Best for Regions 1 and 2 with high rain/irrigation.

3. SC513 (Maize):
   - Type: Early maturing white maize hybrid (120-130 days). Very reliable and versatile.
   - Spacing: 75cm by 25cm. Depth 5cm. Popular across Zimbabwe.
   - Fertilization: Compound D at 300 kg/ha, AN top dress at 200-300 kg/ha.
   - Yield: 6 - 8 tonnes/ha. Drought-escaping.

4. SC Saga (Soybean):
   - Type: Medium maturing soybean variety (125 days). Shatter-resistant.
   - Spacing: 45cm rows, 5cm spacing. Inoculate seeds with Rhizobium inoculant.
   - Fertilization: Single Super Phosphate (SSP) at 200-300 kg/ha. Do not apply high Nitrogen.
   - Yield: 3.5 - 4.5 tonnes/ha.

5. SC Serena (Wheat):
   - Type: Winter bread wheat variety (115 days). High yield, strong rust resistance.
   - Sowing: Plant in May. Row sowing at 15-20cm intervals. Sowing depth 3cm.
   - Fertilization: Compound X or D at 400 kg/ha. Top dress AN at 250-300 kg/ha during tillering.
   - Yield: 8 - 10 tonnes/ha.
"""

# Hardcoded rules-based fallback database for offline / no-API key operation
MOCK_RESPONSES = {
    "ENG": {
        "planting": "Plant maize at 5cm deep in moist soil or 7.5cm in dry soil. Spacing should be 75cm between rows and 25cm between plants.",
        "fertilizer": "Apply basal Compound D at planting (300kg/ha). Top dress with Ammonium Nitrate (AN) at 4-6 weeks (250-300kg/ha).",
        "disease": "Scout your field twice a week. If you see Fall Armyworm, apply recommended chemical sprays like Emamectin benzoate early.",
        "harvest": "Harvest maize when kernel moisture drops below 14%. Look for a black layer at the tip of the kernels.",
        "default": "Welcome to SeedPulse AI. Please ask about planting depth, spacing, fertilizer rates, or pest controls. Example: 'When should I apply AN top dressing?'"
    },
    "SHO": {
        "planting": "Dyara chibage chakadzika 5cm muvhu rine hunyoro kana 7.5cm muvhu rakaoma. Mitsara inofanira kunge yakarukana 75cm, uye zvirimwa zvakasiyana 25cm.",
        "fertilizer": "Isa fotereza yerudzi rweCompound D pakudyara (300kg/ha). Zvadaro isa Ammonium Nitrate (AN) kana chibage chane mavhiki mana kusvika kune matanhatu (250-300kg/ha).",
        "disease": "Wana nguva yekutarisa munda kaviri pasvondo. Ukawana chipfukuto cheFall Armyworm, faya mishonga inokurudzirwa yakaita seEmamectin benzoate nguva ichipo.",
        "harvest": "Koirai chibage kana hunyoro hwacho hwadzikira pasi pe14%. Tarisai katsiva katema panoperera tsanga yega yega.",
        "default": "Gamuchirai kuSeedPulse AI. Bvunzai nezvekudyara, spacing, fotereza, kana zvipfukuto. Semuenzaniso: 'Ndoisira riini fotereza yeAN?'"
    },
    "NDE": {
        "planting": "Gubhela umumbu phansi 5cm emhlabathini olomswakama loba 7.5cm enhlabathini eziyileyo. Izihlahla kazibe lomgamo ongamamitha angu 75cm phakathi kwemizila, njalo u-25cm phakathi kwezihlahla.",
        "fertilizer": "Faka umquba Compound D ngesikhathi ugubhela (300kg/ha). Faka i-Ammonium Nitrate (AN) umumbu usulamasonto ama-4 kusiya kwayi-6 (250-300kg/ha).",
        "disease": "Hlola isimu yakho kabili ngeviki. Uma ubona isiphungumangwana (Fall Armyworm), fafaza imithi efaneleyo efana le-Emamectin benzoate masinyane.",
        "harvest": "Vuna umumbu uma umswakama ususehle ngaphansi kuka 14%. Khangela ichashazi elimnyama ekupheleni kwenhlamvu ngayinye.",
        "default": "Wamukelekile kuSeedPulse AI. Buza mayelana lokugubhela, umgamo wezihlahla, ukufaka umquba, loba izibungu zokhula. Isibonelo: 'Ngiyifaka nini i-AN top dressing?'"
    }
}

# Config API Key
api_key = os.environ.get('GEMINI_API_KEY')
if api_key and _genai_available:
    genai.configure(api_key=api_key)

def chat_with_advisor(query: str, variety_name: str = None, farmer_language: str = 'ENG') -> tuple[str, str]:
    """
    Routes query to Gemini API using RAG context or triggers the Shona/Ndebele rules fallback.
    Returns: (response_text, topic)
    """
    query_lower = query.lower()
    
    # Identify Topic
    topic = "General"
    if any(x in query_lower for x in ["plant", "space", "depth", "sow", "dyar", "gubhel", "spacing"]):
        topic = "Planting"
    elif any(x in query_lower for x in ["fertilizer", "urea", "an", "compound", "nitrogen", "yellow", "dress", "fotereza", "umquba"]):
        topic = "Fertilization"
    elif any(x in query_lower for x in ["disease", "pest", "worm", "rot", "spots", "streak", "blight", "rust", "zvipfukuto", "chipfukuto", "izibungu"]):
        topic = "Disease"
    elif any(x in query_lower for x in ["harvest", "mature", "dry", "moisture", "koir", "vun"]):
        topic = "Harvesting"
        
    # Check if Gemini API is available
    if api_key and _genai_available:
        try:
            # Build language instructions
            lang_instruction = "Respond to the user in English."
            if farmer_language == 'SHO' or any(w in query_lower for w in ["sei", "riini", "kupi", "cheka", "anopiwa"]):
                lang_instruction = "Respond to the user in native Shona (Chishona). Keep instructions clear and agronomically accurate."
            elif farmer_language == 'NDE' or any(w in query_lower for w in ["nini", "ngaphi", "ubani", "faka"]):
                lang_instruction = "Respond to the user in native Ndebele (Sindebele). Keep instructions clear and agronomically accurate."
            
            system_prompt = (
                f"{VARIETY_AGRONOMY_CONTEXT}\n\n"
                f"INSTRUCTIONS:\n"
                f"- The farmer's language code preference is: {farmer_language}.\n"
                f"- {lang_instruction}\n"
                f"- Keep the response concise, informative, and friendly. Max 140 words.\n"
                f"- If the farmer asks about general agriculture, use the context to relate it to Seed Co varieties.\n"
                f"- User Query: {query}\n"
                f"- Current selected variety context: {variety_name or 'Not specified'}"
            )
            
            model = genai.GenerativeModel('gemini-1.5-flash')
            response = model.generate_content(system_prompt)
            return response.text, topic
            
        except Exception as e:
            print(f"Gemini API Error: {e}. Falling back to rule-based engine.")
            
    # Fallback to rules-based local response in the appropriate language
    lang = farmer_language if farmer_language in MOCK_RESPONSES else 'ENG'
    responses = MOCK_RESPONSES[lang]
    
    # Variety prefix
    var_prefix = ""
    if variety_name:
        if lang == 'SHO':
            var_prefix = f"Nezve mbeu ye **{variety_name}**:\n"
        elif lang == 'NDE':
            var_prefix = f"Mayelana le mbeu ye **{variety_name}**:\n"
        else:
            var_prefix = f"Regarding **{variety_name}**:\n"
            
    if topic == "Planting":
        return var_prefix + responses["planting"], topic
    elif topic == "Fertilization":
        return var_prefix + responses["fertilizer"], topic
    elif topic == "Disease":
        return var_prefix + responses["disease"], topic
    elif topic == "Harvesting":
        return var_prefix + responses["harvest"], topic
    else:
        return responses["default"], topic
