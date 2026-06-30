// SeedPulse Simulation Mobile Client & USSD/SMS Sandbox Script

// Localized Client UI COPY (Matching Production constants)
const LOCALIZED_COPY = {
    'ENG': {
        'welcome': 'Welcome Farmer!',
        'intro': 'Connect directly to Seed Co to receive AI crop advisory, live prices, and seeds ordering.',
        'btn_reg': 'Register & Enter App',
        'label_phone': 'Phone Number (E.164)',
        'label_name': 'Full Name',
        'label_location': 'Location / District',
        'label_variety': 'Planted Seed Variety',
        'label_lang': 'Preferred Language',
        'menu_chat': 'AI Advisor',
        'menu_chat_sub': 'Crop advisory & pest tips',
        'menu_order': 'Seed Shop',
        'menu_order_sub': 'Browse & request stock',
        'menu_prices': 'Market Prices',
        'menu_prices_sub': 'Live crop commodities',
        'menu_callback': 'Request Call',
        'menu_callback_sub': 'Agronomist Callback',
        'bulletin_title': 'Seed Co Bulletin',
        'chat_welcome': 'Hello! Ask me any agronomic questions regarding your crop or seed variety. How can I help you today?',
        'shop_desc': 'Select your variety and nearest depot to request seed bags. You\'ll pay and pick up at the depot.',
        'shop_label_variety': 'Select Seed Variety',
        'shop_label_qty': 'Quantity (Bags - 25kg)',
        'shop_label_depot': 'Nearest Depot',
        'shop_btn': 'Submit Seed Request',
        'prices_desc': 'Current market prices per Metric Tonne (USD). Refreshed daily.',
        'callback_desc': 'Request an expert Extension Officer to call you. Please select your category and briefly describe your issue.',
        'callback_label_cat': 'Select Category',
        'callback_label_det': 'Detailed Description of Issue',
        'callback_btn': 'Submit Call Request',
        'categories': ['General Inquiry', 'Germination Failure', 'Disease Outbreak', 'Feedback']
    },
    'SHO': {
        'welcome': 'Tikugamuchirai Murimi!',
        'intro': 'Batanidzwai neSeed Co kuti muwane mazano eAI, mitengo yeZvirimwa, uye kuhodha mbeu.',
        'btn_reg': 'Nyoresa Zita Rako',
        'label_phone': 'Nhamba yeRunhare (E.164)',
        'label_name': 'Zita reMurimi',
        'label_location': 'Dunhu / Ruwa',
        'label_variety': 'Mbeu Yakadyarwa',
        'label_lang': 'Mutauro waunoda',
        'menu_chat': 'Mazano (AI)',
        'menu_chat_sub': 'Bvunza Nyanzvi yezvekurima',
        'menu_order': 'Kuhodha Mbeu',
        'menu_order_sub': 'Hodha muDepot riri pedyo',
        'menu_prices': 'Mitengo yezvirimwa',
        'menu_prices_sub': 'Tarisa mitengo yepamusika',
        'menu_callback': 'Kumbira Runhare',
        'menu_callback_sub': 'Kufonerwa neMupurisa',
        'bulletin_title': 'CHIZIVISO CHE SEED CO',
        'chat_welcome': 'Kwaziwai! Bvunzai mibvunzo yose nezvekudyara, fotereza, kana zvipfukuto zvembeu dzenyu.',
        'shop_desc': 'Sarudzai mbeu neDepot pedyo nemi kuti mugone kuhodha. Mubhadharo unoitwa pakutora mbeu.',
        'shop_label_variety': 'Sarudzai Mbeu',
        'shop_label_qty': 'Huwandu hweMabhegi',
        'shop_label_depot': 'Depot riri pedyo',
        'shop_btn': 'Tumira Chikumbiro CheMbeu',
        'prices_desc': 'Mitengo yepamusika parizvino yetani yega yega (USD). Inovandudzwa zuva nezuva.',
        'callback_desc': 'Kumbirai Nyanzvi yeSeed Co kuti ikufonerai. Ndapota sarudzai chikamu chemubvunzo wenyu.',
        'callback_label_cat': 'Sarudzai Chikamu',
        'callback_label_det': 'Tsananguro Yakazara yeDambudziko',
        'callback_btn': 'Tumira Chikumbiro',
        'categories': ['Mibvunzo Yakawandisa', 'Mbeu isina kumera', 'Zvirwere mumunda', 'Kupa Mafungiro']
    },
    'NDE': {
        'welcome': 'Wamukelekile Umlimi!',
        'intro': 'Xhumana leSeed Co ukuze uthole amathiphu weAI, intengo yezilimo, lokoda imbeu.',
        'btn_reg': 'Bhalisa Lapha',
        'label_phone': 'Inombolo yocingo (E.164)',
        'label_name': 'Ibizo lakho',
        'label_location': 'Isigaba / Indawo',
        'label_variety': 'Imbeu oyigubheleyo',
        'label_lang': 'Ulimi olukhethayo',
        'menu_chat': 'AI Advisory',
        'menu_chat_sub': 'Xoxa lempurisa yezokulima',
        'menu_order': 'Oda Imbeu',
        'menu_order_sub': 'Oda kuDepot eseduze',
        'menu_prices': 'Intengo yezilimo',
        'menu_prices_sub': 'Khangela intengo emakethe',
        'menu_callback': 'Cela Ucingo',
        'menu_callback_sub': 'Ucingo lomlondolozi',
        'bulletin_title': 'UMBIKO WE SEED CO',
        'chat_welcome': 'Sabona! Buza chero imibuzo mayelana lokugubhela, umquba loba izilwanyana zezilimo zakho.',
        'shop_desc': 'Khetha imbeu le-depot eseduze kwakho ukuze u-ode. Ubhadhala ekupheleni nxa uyithatha.',
        'shop_label_variety': 'Khetha Imbeu',
        'shop_label_qty': 'Inani lamabhegi',
        'shop_label_depot': 'Depot eseduze',
        'shop_btn': 'Thumela Isicelo Sembeu',
        'prices_desc': 'Intengo yezilimo emakethe ngetani (USD). Ivuselelwa nsuku zonke.',
        'callback_desc': 'Cela ingcweti yeSeed Co ukuthi ikufonele. Ndapota khetha uhlobo lombuzo wakho.',
        'callback_label_cat': 'Khetha Uhlobo',
        'callback_label_det': 'Uhlaziyo Lwenkinga Yakho',
        'callback_btn': 'Thumela Isicelo sokufonelwa',
        'categories': ['Imibuzo Enengi', 'Imbeu engamelanga', 'Izilwanyana emasimini', 'Ukubuyisela Umbono']
    }
};

document.addEventListener('DOMContentLoaded', () => {
    let currentFarmer = null;
    let registeredDepots = [];
    
    // USSD & SMS Sandbox Session variables
    let ussdSessionText = "";
    let mockPhone = "+263777123456";

    // Navigation Screens elements
    const screenReg = document.getElementById('mobile-reg-screen');
    const screenHome = document.getElementById('mobile-home-screen');
    const screenChat = document.getElementById('mobile-chat-screen');
    const screenOrder = document.getElementById('mobile-order-screen');
    const screenPrices = document.getElementById('mobile-prices-screen');
    const screenCallback = document.getElementById('mobile-callback-screen');

    const screens = [screenReg, screenHome, screenChat, screenOrder, screenPrices, screenCallback];

    function showScreen(screenId) {
        screens.forEach(s => s.classList.remove('active'));
        document.getElementById(screenId).classList.add('active');
    }

    // Dynamic phone clock update
    function updatePhoneTime() {
        const timeEl = document.getElementById('simulator-time');
        const now = new Date();
        let hours = now.getHours();
        let minutes = now.getMinutes();
        hours = hours < 10 ? '0' + hours : hours;
        minutes = minutes < 10 ? '0' + minutes : minutes;
        timeEl.textContent = `${hours}:${minutes}`;
    }
    setInterval(updatePhoneTime, 1000);
    updatePhoneTime();

    // TRANSLATE REGISTRATION FORM ON LANG TOGGLE
    const langSelect = document.getElementById('farmer-lang');
    function applyRegistrationTranslations(lang) {
        const copy = LOCALIZED_COPY['ENG'];
        document.getElementById('reg-welcome-text').textContent = copy.welcome;
        document.getElementById('reg-intro-text').textContent = copy.intro;
        document.getElementById('reg-lang-label').textContent = copy.label_lang;
        document.getElementById('reg-phone-label').textContent = copy.label_phone;
        document.getElementById('reg-name-label').textContent = copy.label_name;
        document.getElementById('reg-loc-label').textContent = copy.label_location;
        document.getElementById('reg-variety-label').textContent = copy.label_variety;
        document.getElementById('btn-submit-reg').querySelector('span').textContent = copy.btn_reg;
    }
    langSelect.addEventListener('change', (e) => applyRegistrationTranslations(e.target.value));
    applyRegistrationTranslations('ENG'); // Initial

    // 1. REGISTER FARMER
    const regForm = document.getElementById('farmer-reg-form');
    regForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const phone = document.getElementById('farmer-phone').value;
        const name = document.getElementById('farmer-name').value;
        const location = document.getElementById('farmer-location').value;
        const seed_variety = document.getElementById('farmer-variety').value;
        const language = langSelect.value;

        const payload = { phone, name, location, seed_variety, language };

        try {
            const res = await fetch('/api/register', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (data.success) {
                currentFarmer = payload;
                mockPhone = phone; // Sync sandbox sender with registered profile
                document.getElementById('sms-sandbox-sender').value = phone;
                
                // Load localized home view
                applyHomeTranslations(language);
                
                document.getElementById('display-farmer-name').textContent = name;
                document.getElementById('display-farmer-phone').textContent = phone;
                document.getElementById('display-farmer-variety').textContent = seed_variety || "None selected";
                document.getElementById('display-farmer-district').textContent = "Zimbabwe, " + location;
                
                loadShopData();
                loadMarketPrices();
                
                // Welcome message chatbot bubble
                resetChat(seed_variety, language);

                showScreen('mobile-home-screen');
                
                if (window.refreshDashboard) window.refreshDashboard();
            } else {
                alert("Registration failed: " + data.message);
            }
        } catch (error) {
            console.error(error);
            alert("Error connecting to server.");
        }
    });

    // Translate Home Dashboard labels
    function applyHomeTranslations(lang) {
        const copy = LOCALIZED_COPY['ENG'];
        document.getElementById('home-seed-tag').textContent = copy.label_variety;
        
        document.getElementById('menu-chat-title').textContent = copy.menu_chat;
        document.getElementById('menu-chat-sub').textContent = copy.menu_chat_sub;
        
        document.getElementById('menu-order-title').textContent = copy.menu_order;
        document.getElementById('menu-order-sub').textContent = copy.menu_order_sub;
        
        document.getElementById('menu-prices-title').textContent = copy.menu_prices;
        document.getElementById('menu-prices-sub').textContent = copy.menu_prices_sub;
        
        document.getElementById('menu-callback-title').textContent = copy.menu_callback;
        document.getElementById('menu-callback-sub').textContent = copy.menu_callback_sub;
        
        document.getElementById('announcement-header').innerHTML = `<i class="fa-solid fa-bullhorn"></i> ${copy.bulletin_title}`;
    }

    // Logout
    document.getElementById('btn-logout-farmer').addEventListener('click', () => {
        currentFarmer = null;
        regForm.reset();
        applyRegistrationTranslations('ENG');
        showScreen('mobile-reg-screen');
    });

    // Back triggers
    document.querySelectorAll('.back-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            showScreen(btn.getAttribute('data-target'));
        });
    });

    // Mobile grid redirects
    document.getElementById('btn-go-chat').addEventListener('click', () => showScreen('mobile-chat-screen'));
    document.getElementById('btn-go-order').addEventListener('click', () => showScreen('mobile-order-screen'));
    document.getElementById('btn-go-prices').addEventListener('click', () => showScreen('mobile-prices-screen'));
    
    // Callback Screen Navigation
    document.getElementById('btn-go-callback').addEventListener('click', () => {
        const lang = currentFarmer ? currentFarmer.language : 'ENG';
        const copy = LOCALIZED_COPY['ENG'];
        
        // Translate Callback Screen
        document.getElementById('callback-header-title').textContent = copy.menu_callback;
        document.getElementById('callback-header-sub').textContent = copy.menu_callback_sub;
        document.getElementById('callback-intro-desc').textContent = copy.callback_desc;
        document.getElementById('callback-label-cat').textContent = copy.callback_label_cat;
        document.getElementById('callback-label-det').textContent = copy.callback_label_det;
        document.getElementById('btn-submit-callback').innerHTML = `<i class="fa-solid fa-headset"></i> ${copy.callback_btn}`;
        
        // Load categories select
        const catSelect = document.getElementById('callback-category');
        catSelect.innerHTML = '';
        copy.categories.forEach(c => {
            const opt = document.createElement('option');
            opt.value = c;
            opt.textContent = c;
            catSelect.appendChild(opt);
        });

        showScreen('mobile-callback-screen');
    });

    // 2. ADVISORY CHAT
    const chatInput = document.getElementById('chat-user-input');
    const chatSendBtn = document.getElementById('btn-send-chat');
    const chatBox = document.getElementById('chat-messages-box');

    function appendMessage(text, isBot = false) {
        const msgDiv = document.createElement('div');
        msgDiv.className = `message ${isBot ? 'bot' : 'user'}`;
        
        const bubble = document.createElement('div');
        bubble.className = 'msg-bubble';
        bubble.innerHTML = text.replace(/\n/g, '<br>');
        
        const timeSpan = document.createElement('span');
        timeSpan.className = 'msg-time';
        timeSpan.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        msgDiv.appendChild(bubble);
        msgDiv.appendChild(timeSpan);
        chatBox.appendChild(msgDiv);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    function resetChat(variety, lang) {
        chatBox.innerHTML = '';
        const copy = LOCALIZED_COPY['ENG'];
        
        // Translate screen title
        document.getElementById('chat-header-title').textContent = copy.menu_chat;
        document.getElementById('chat-header-sub').textContent = copy.menu_chat_sub;
        document.getElementById('chat-user-input').placeholder = copy.placeholder_query;
        
        let welcome = copy.chat_welcome;
        if (variety) {
            welcome += ` I see you have planted **${variety}**. How can I help you today?`;
        }
        appendMessage(welcome, true);
    }

    async function sendChatMessage() {
        const query = chatInput.value.trim();
        if (!query) return;

        appendMessage(query, false);
        chatInput.value = '';

        const typingDiv = document.createElement('div');
        typingDiv.className = 'message bot typing-indicator';
        typingDiv.innerHTML = '<div class="msg-bubble"><em>Thinking...</em></div>';
        chatBox.appendChild(typingDiv);
        chatBox.scrollTop = chatBox.scrollHeight;

        try {
            const res = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    phone: currentFarmer ? currentFarmer.phone : null,
                    query: query,
                    variety_name: currentFarmer ? currentFarmer.seed_variety : null
                })
            });
            const data = await res.json();
            typingDiv.remove();

            if (data.success) {
                appendMessage(data.response, true);
                if (window.refreshDashboard) window.refreshDashboard();
            } else {
                appendMessage("Offline error.", true);
            }
        } catch (err) {
            typingDiv.remove();
            appendMessage("Server offline.", true);
        }
    }

    chatSendBtn.addEventListener('click', sendChatMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendChatMessage();
    });


    // 3. SHOPPING
    async function loadShopData() {
        try {
            const lang = currentFarmer ? currentFarmer.language : 'ENG';
            const copy = LOCALIZED_COPY['ENG'];
            
            // Translate shop screen
            document.getElementById('shop-header-title').textContent = copy.menu_order;
            document.getElementById('shop-header-sub').textContent = copy.menu_order_sub;
            document.getElementById('shop-intro-desc').textContent = copy.shop_desc;
            document.getElementById('order-label-variety').textContent = copy.shop_label_variety;
            document.getElementById('order-label-qty').textContent = copy.shop_label_qty;
            document.getElementById('order-label-depot').textContent = copy.shop_label_depot;
            document.getElementById('btn-submit-order').innerHTML = `<i class="fa-solid fa-bag-shopping"></i> ${copy.shop_btn}`;
            
            // Fetch Varieties
            const resV = await fetch('/api/varieties');
            const dataV = await resV.json();
            const varietySelect = document.getElementById('order-seed-variety');
            varietySelect.innerHTML = '';
            
            if (dataV.success) {
                dataV.varieties.forEach(v => {
                    const opt = document.createElement('option');
                    opt.value = v.name;
                    opt.textContent = `${v.name} (${v.type})`;
                    varietySelect.appendChild(opt);
                });
            }

            // Fetch Depots
            const resD = await fetch('/api/depots');
            const dataD = await resD.json();
            const depotSelect = document.getElementById('order-depot');
            depotSelect.innerHTML = '';
            
            if (dataD.success) {
                registeredDepots = dataD.depots;
                dataD.depots.forEach(d => {
                    const opt = document.createElement('option');
                    opt.value = d.name;
                    opt.textContent = d.name;
                    depotSelect.appendChild(opt);
                });
                updateDepotCard(depotSelect.value);
            }
        } catch (err) {
            console.error("Shop load error:", err);
        }
    }

    function updateDepotCard(depotName) {
        const card = document.getElementById('selected-depot-card');
        const depot = registeredDepots.find(d => d.name === depotName);
        if (depot) {
            document.getElementById('depot-card-name').textContent = depot.name;
            document.getElementById('depot-card-addr').textContent = depot.location;
            document.getElementById('depot-card-contact').textContent = "Phone: " + depot.contact;
            card.style.display = 'flex';
        } else {
            card.style.display = 'none';
        }
    }

    document.getElementById('order-depot').addEventListener('change', (e) => {
        updateDepotCard(e.target.value);
    });

    // Handle Order request submit
    const orderForm = document.getElementById('order-form');
    orderForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!currentFarmer) return;

        const variety = document.getElementById('order-seed-variety').value;
        const qty = document.getElementById('order-quantity').value;
        const depot = document.getElementById('order-depot').value;

        const payload = {
            phone: currentFarmer.phone,
            variety_name: variety,
            quantity: qty,
            depot_name: depot
        };

        try {
            const res = await fetch('/api/orders', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (data.success) {
                document.getElementById('order-success-screen').style.display = 'flex';
                orderForm.reset();
                if (window.refreshDashboard) window.refreshDashboard();
            }
        } catch (err) {
            console.error(err);
        }
    });


    // 4. SUBMIT CALLBACK TICKETS
    const callbackForm = document.getElementById('callback-form');
    callbackForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        if (!currentFarmer) return;

        const category = document.getElementById('callback-category').value;
        const details = document.getElementById('callback-details').value;

        const payload = {
            phone: currentFarmer.phone,
            category: category,
            details: details
        };

        try {
            const res = await fetch('/api/callback', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            if (data.success) {
                document.getElementById('callback-success-screen').style.display = 'flex';
                callbackForm.reset();
                if (window.refreshDashboard) window.refreshDashboard();
            }
        } catch (err) {
            console.error(err);
        }
    });


    // 5. COMMODITY PRICES
    async function loadMarketPrices() {
        const container = document.getElementById('prices-list-container');
        container.innerHTML = '<span>Loading market prices...</span>';
        
        try {
            const lang = currentFarmer ? currentFarmer.language : 'ENG';
            const copy = LOCALIZED_COPY['ENG'];
            
            // Translate header
            document.getElementById('prices-header-title').textContent = copy.menu_prices;
            document.getElementById('prices-header-sub').textContent = copy.menu_prices_sub;
            document.getElementById('prices-header-desc').textContent = copy.prices_desc;
            
            const res = await fetch('/api/market-prices');
            const data = await res.json();
            if (data.success) {
                container.innerHTML = '';
                data.prices.forEach(p => {
                    const priceItem = document.createElement('div');
                    priceItem.className = 'price-item';
                    
                    let trendIcon = 'fa-minus';
                    let trendClass = 'stable';
                    if (p.trend === 'UP') {
                        trendIcon = 'fa-arrow-trend-up';
                        trendClass = 'up';
                    } else if (p.trend === 'DOWN') {
                        trendIcon = 'fa-arrow-trend-down';
                        trendClass = 'down';
                    }

                    priceItem.innerHTML = `
                        <div class="price-item-left">
                            <h4>${p.commodity}</h4>
                            <span>Refreshed: ${p.updated_at}</span>
                        </div>
                        <div class="price-item-right">
                            <span class="price-num">$${p.price_usd_tonne.toFixed(2)}</span>
                            <span class="trend-badge ${trendClass}">
                                <i class="fa-solid ${trendIcon}"></i> ${p.trend}
                            </span>
                        </div>
                    `;
                    container.appendChild(priceItem);
                });
            }
        } catch (err) {
            console.error(err);
        }
    }


    // --- SANDBOX PANEL SWAP ---
    const tabUssd = document.getElementById('tab-btn-ussd');
    const tabSms = document.getElementById('tab-btn-sms');
    const panelUssd = document.getElementById('sandbox-panel-ussd');
    const panelSms = document.getElementById('sandbox-panel-sms');

    tabUssd.addEventListener('click', () => {
        tabUssd.classList.add('active');
        tabSms.classList.remove('active');
        panelUssd.style.display = 'flex';
        panelSms.style.display = 'none';
    });

    tabSms.addEventListener('click', () => {
        tabSms.classList.add('active');
        tabUssd.classList.remove('active');
        panelSms.style.display = 'flex';
        panelUssd.style.display = 'none';
    });


    // --- SANDBOX 1: USSD INTERACTIVE ENGINE ---
    const ussdScreenText = document.getElementById('ussd-screen-text');
    const ussdInput = document.getElementById('ussd-user-input');
    const ussdSendBtn = document.getElementById('btn-ussd-send');
    const ussdResetBtn = document.getElementById('btn-ussd-reset');

    async function sendUSSDRequest() {
        const userInput = ussdInput.value.trim();
        ussdInput.value = '';

        if (userInput) {
            if (ussdSessionText) {
                ussdSessionText += "*" + userInput;
            } else {
                ussdSessionText = userInput;
            }
        }

        try {
            const res = await fetch('/api/gateway/ussd', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    phone: mockPhone,
                    text: ussdSessionText
                })
            });
            const data = await res.text();
            
            ussdScreenText.innerHTML = data.replace(/\n/g, '<br>');
            
            if (data.startsWith('END')) {
                ussdSessionText = "";
                setTimeout(() => {
                    if (window.refreshDashboard) window.refreshDashboard();
                }, 800);
            }
        } catch (err) {
            ussdScreenText.textContent = "Gateway error.";
        }
    }

    function resetUSSD() {
        ussdSessionText = "";
        ussdInput.value = "";
        ussdScreenText.innerHTML = `Welcome to SeedPulse USSD Menu<br>Select Language:<br>1. English<br>2. Shona<br>3. Ndebele`;
    }

    ussdSendBtn.addEventListener('click', sendUSSDRequest);
    ussdInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendUSSDRequest();
    });
    ussdResetBtn.addEventListener('click', resetUSSD);


    // --- SANDBOX 2: SMS INTERACTIVE CHAT ENGINE ---
    const smsLogBox = document.getElementById('sms-sandbox-log');
    const smsSenderInput = document.getElementById('sms-sandbox-sender');
    const smsBodyInput = document.getElementById('sms-sandbox-body');
    const smsSendBtn = document.getElementById('btn-sms-sandbox-send');

    function appendSmsBubble(text, isOutgoing = false) {
        const bubble = document.createElement('div');
        bubble.className = `sms-sandbox-bubble ${isOutgoing ? 'outgoing' : 'incoming'}`;
        bubble.textContent = text;
        smsLogBox.appendChild(bubble);
        smsLogBox.scrollTop = smsLogBox.scrollHeight;
    }

    async function sendSandboxSMS() {
        const sender = smsSenderInput.value.trim();
        const text = smsBodyInput.value.trim();
        if (!text || !sender) return;

        mockPhone = sender; // Keep matched with USSD dialer phone
        appendSmsBubble(text, false);
        smsBodyInput.value = '';

        try {
            const res = await fetch('/api/gateway/sms', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    phone: sender,
                    text: text
                })
            });
            const data = await res.text();
            
            // Append incoming SMS response
            appendSmsBubble(data, true);
            
            // Refresh dashboard
            if (window.refreshDashboard) {
                setTimeout(window.refreshDashboard, 500);
            }
        } catch (err) {
            appendSmsBubble("SMS Gateway network offline.", true);
        }
    }

    smsSendBtn.addEventListener('click', sendSandboxSMS);
    smsBodyInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendSandboxSMS();
    });
});
