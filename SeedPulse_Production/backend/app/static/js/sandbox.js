// SeedPulse Production Sandbox Interactivity Script

document.addEventListener('DOMContentLoaded', () => {
    // UI Drawer Elements
    const drawer = document.getElementById('sandbox-drawer');
    const openBtn = document.getElementById('btn-toggle-sandbox');
    const closeBtn = document.getElementById('btn-close-sandbox');

    openBtn.addEventListener('click', () => drawer.classList.add('active'));
    closeBtn.addEventListener('click', () => drawer.classList.remove('active'));

    // USSD Sandbox State
    let ussdAccumulator = "";
    let mockPhone = "+263777123456"; // Primary test phone
    
    const ussdScreen = document.getElementById('ussd-screen');
    const ussdInput = document.getElementById('ussd-input');
    const ussdSend = document.getElementById('btn-ussd-send');
    const ussdReset = document.getElementById('btn-ussd-reset');

    async function sendUSSD() {
        const val = ussdInput.value.trim();
        ussdInput.value = '';

        if (val) {
            if (ussdAccumulator) {
                ussdAccumulator += "*" + val;
            } else {
                ussdAccumulator = val;
            }
        }

        try {
            // Post payload matchingTwilio/Africa's Talking gateway specs
            const res = await fetch('/api/gateway/ussd', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    phone: mockPhone,
                    text: ussdAccumulator
                })
            });
            const data = await res.text();
            
            ussdScreen.innerHTML = data.replace(/\n/g, '<br>');

            // If session ended, reset accumulator
            if (data.startsWith('END')) {
                ussdAccumulator = "";
                // Refresh operations dashboard
                if (window.refreshDashboard) {
                    setTimeout(window.refreshDashboard, 500);
                }
            }
        } catch (err) {
            console.error("USSD Sandbox Error:", err);
            ussdScreen.textContent = "Error connecting to gateway.";
        }
    }

    function resetUSSD() {
        ussdAccumulator = "";
        ussdInput.value = "";
        ussdScreen.innerHTML = "Welcome to SeedPulse USSD Menu<br>Select Language:<br>1. English<br>2. Shona<br>3. Ndebele";
    }

    ussdSend.addEventListener('click', sendUSSD);
    ussdInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendUSSD();
    });
    ussdReset.addEventListener('click', resetUSSD);

    // SMS Sandbox Chat UI
    const smsLog = document.getElementById('sms-log-box');
    const smsSender = document.getElementById('sms-sender');
    const smsBody = document.getElementById('sms-body');
    const smsSend = document.getElementById('btn-sms-send');

    function appendSmsBubble(text, isOutgoing = false) {
        const bubble = document.createElement('div');
        bubble.className = `sms-bubble ${isOutgoing ? 'outgoing' : 'incoming'}`;
        bubble.textContent = text;
        smsLog.appendChild(bubble);
        smsLog.scrollTop = smsLog.scrollHeight;
    }

    async function sendSMS() {
        const sender = smsSender.value.trim();
        const text = smsBody.value.trim();
        if (!text || !sender) return;

        mockPhone = sender; // Keep USSD phone matched with SMS sender for testing coherence
        appendSmsBubble(text, false);
        smsBody.value = '';

        try {
            const res = await fetch('/api/gateway/sms', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    phone: sender,
                    text: text
                })
            });
            
            // Wait 600ms and query the latest logged query in metrics to extract the AI response bubble!
            setTimeout(async () => {
                if (window.refreshDashboard) {
                    await window.refreshDashboard();
                }
                
                // Fetch latest chat queries from local history
                try {
                    const metricsRes = await fetch('/api/admin/metrics');
                    const metricsData = await metricsRes.json();
                    if (metricsData.success) {
                        const logs = metricsData.metrics.recent_queries || [];
                        // Find last log corresponding to this sender phone
                        const match = logs.find(q => q.farmer_phone === sender);
                        if (match) {
                            appendSmsBubble(match.response_text, true);
                        } else {
                            // If no matching log in query queue, maybe it was a redirect to USSD
                            // Look for redirect triggers in message content
                            const triggers = ["price", "cost", "buy", "order", "depot", "shop", "stock", "mitengo", "intengo", "oda"];
                            if (triggers.some(t => text.toLowerCase().includes(t))) {
                                appendSmsBubble("SeedPulse: To check prices or order seeds, please dial *140# (free of data charges). For custom AI advice, reply with ADVICE: [your query].", true);
                            } else {
                                appendSmsBubble("SMS Received (Logged on console).", true);
                            }
                        }
                    }
                } catch (e) {
                    console.error("Error retrieving SMS reply:", e);
                }
            }, 600);

        } catch (err) {
            console.error("SMS Sandbox Error:", err);
            appendSmsBubble("Network Error. Server offline.", true);
        }
    }

    smsSend.addEventListener('click', sendSMS);
    smsBody.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendSMS();
    });
});
