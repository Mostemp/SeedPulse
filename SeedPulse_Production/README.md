# SeedPulse Production Hub

This folder houses the production-grade implementation of the **SeedPulse** platform. It integrates a live hosted database, a localized SMS/USSD routing engine, multilingual AI capabilities, and session-persistent Flutter client applications.

---

## 1. Setup & Configuration

### Prerequisites
- Python 3.8+ installed.
- Flutter SDK configured.

### Environment Variables (`.env`)
Create a file named `.env` in the `backend/` directory to store secure keys:
```ini
SECRET_KEY=your-custom-session-secret-key

# Database Connection URI (Supabase PostgreSQL string)
# Leave blank to fall back to a local SQLite database (sqlite:///seedpulse_prod.db) for testing
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT-ID].supabase.co:5432/postgres

# Google Gemini API key for multilingual advisory
GEMINI_API_KEY=AIzaSy...

# Twilio SMS Credentials for transactional confirmation dispatches
TWILIO_ACCOUNT_SID=AC...
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_NUMBER=+1415...
```

---

## 2. Deploying & Testing the Backend

### Installation
1. Navigate to the `backend/` directory:
   ```bash
   cd backend
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running Unit Tests
Validate database models, USSD localization logic, SMS prefixes, rate limiting, and intent intercept routers:
```bash
python test_api_prod.py
```

### Starting the Operations Dashboard
Launch the server locally to view the analytics dashboard and dial sandbox terminal:
```bash
python wsgi.py
```
👉 Open browser to **`http://127.0.0.1:5000/`**.

---

## 3. Operations Portal Features

* **Real-time Analytics**: Render charts monitoring regional farmer clusters, top seed requests, and advisory topics dynamically.
* **Callback Requests Queue**: Centralized panel displaying offline support tickets. Extension officers review details and click "Mark Resolved" after calling back.
* **SMS & USSD Sandbox**: Tap the top-right button to toggle the slide-out test sandbox:
  - **USSD**: Dial selections (e.g. choose `1`, `2`, `3`) to test multi-step menus. The interface will automatically route menus into Shona, Ndebele, or English matching the registered farmer profile.
  - **SMS**: Simulate sending messages. The sandbox routes queries through the rate-limit checks and RAG pipeline, displaying Gemini's output bubble in the chat view.

---

## 4. Flutter Production App Build

The `farmer_flutter/` folder is configured with the standard architecture to support Google Play compilation:
- **Local Persistence (shared_preferences)**: Keeps farmer profile details cached locally. Once registered, farmers skip onboarding.
- **Provider State Management**: Dynamic state mapping prevents screen redraw cycles and integrates localized dictionary lookups in Shona, Ndebele, and English.

### Compile Commands:
1. Navigate to client folder:
   ```bash
   cd farmer_flutter
   ```
2. Get packages:
   ```bash
   flutter pub get
   ```
3. Run the development app:
   ```bash
   flutter run
   ```
4. Build release package:
   ```bash
   flutter build appbundle
   ```
