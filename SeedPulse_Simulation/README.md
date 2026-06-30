# SeedPulse Simulation Hub

SeedPulse is a digital platform connecting Seed Co directly to smallholder farmers across Zimbabwe. This folder houses the **Simulation Sandbox** environment, allowing you to run a mock phone interface and the admin dashboard side-by-side on a local SQLite database.

## Project Structure

```
SeedPulse_Simulation/
├── backend/                  # Python Flask Backend
│   ├── app.py                # Main server & SMS/USSD gateway mocks
│   ├── database.py           # Database setup and schema helpers
│   ├── ai_advisory.py        # Local rules-based Shona/Ndebele/English advisor
│   ├── test_api.py           # Automated test suite
│   ├── templates/
│   │   └── simulator.html    # Interactive Web Dashboard & Client Simulator
│   └── static/
│       ├── css/              # Dark-mode & mobile-frame UI styles
│       └── js/               # Interactivity & Chart rendering
├── farmer_flutter/           # Flutter Mobile Application Source Code
│   ├── pubspec.yaml          # Flutter dependencies configuration
│   └── lib/                  # Screens and providers matching production features
└── README.md                 # This guide
```

---

## 1. Running the Backend & Interactive Simulator

### Setup & Run
1. Install Flask:
   ```bash
   pip install Flask
   ```
2. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Access the web platform:
   - Open your browser to **`http://127.0.0.1:5000/`**.
   - Here, you will see the side-by-side simulator interface.

### Features inside the Simulator:
- **Registration**: Select your language (English, Shona, or Ndebele). The registration labels and home views translate dynamically based on your choice.
- **Callback Request**: Submit callback tickets inside the phone simulator. The requests appear instantly on the **Agronomist Callback Queue** table on the dashboard, where you can mark them resolved.
- **SMS & USSD Sandbox (Bottom Left)**:
  - **USSD**: Dial selections (`*140#`). If your phone is unregistered, it routes you to select a language. If registered, it serves the main menu and submenus in your chosen language.
  - **SMS AI Chat**: Simulate sending messages to the SMS gateway. Test the **intent filters** (try texting prices/orders questions, and watch the system block the message and redirect you to dial USSD) and **rate limits** (sending more than 3 queries blocks further entries).
- **Automated Tests**: Run `python test_api.py` to verify the local APIs and USSD menu trees.

---

## 2. Setting Up the Flutter Mobile App

The `farmer_flutter/` directory contains a complete, compilation-ready Flutter codebase.

### Running the App:
1. Ensure the backend server is running (`http://localhost:5000`).
2. Navigate to the `farmer_flutter/` directory:
   ```bash
   flutter pub get
   ```
3. Run the app on an Android Emulator:
   ```bash
   flutter run
   ```
