import unittest
import json
import os
from datetime import datetime, timedelta
from wsgi import app
from app.models import db, Farmer, Order, ChatQuery, CallbackRequest, MarketPrice
import config

class SeedPulseProductionTestCase(unittest.TestCase):
    def setUp(self):
        # Setup test configuration
        app.config['TESTING'] = True
        
        # Override connection to in-memory SQLite to isolate tests
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        
        self.client = app.test_client()
        
        # Initialize database tables
        with app.app_context():
            db.create_all()
            # Initial seeding happens inside create_app factory automatically

    def tearDown(self):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    # --- 1. CORE API TESTS ---

    def test_get_metadata(self):
        res = self.client.get('/api/varieties')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertTrue(any(v['name'] == 'SC608' for v in data['varieties']))

        res = self.client.get('/api/depots')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertTrue(len(data['depots']) > 0)

    def test_registration_with_language(self):
        payload = {
            'phone': '+263777000111',
            'name': 'Farai Moyo',
            'location': 'Mazowe',
            'seed_variety': 'SC608',
            'language': 'SHO'
        }
        res = self.client.post('/api/register', json=payload)
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertEqual(data['farmer']['language'], 'SHO')

    def test_request_callback(self):
        payload = {
            'phone': '+263777000111',
            'category': 'Germination Failure',
            'details': 'Only 40% of the seeds sprouted after 14 days.'
        }
        res = self.client.post('/api/callback', json=payload)
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertEqual(data['callback']['category'], 'Germination Failure')

    # --- 2. USSD MENU & LOCALIZATION GATEWAY TESTS ---

    def test_ussd_registration_flow(self):
        test_phone = '+263771999999'
        
        # Dial *140# for the first time (Unregistered) -> should prompt language selection
        res = self.client.post('/api/gateway/ussd', json={'phone': test_phone, 'text': ''})
        self.assertIn('Select Language', res.data.decode())
        
        # Choose option 2 (Shona) -> should create anonymous profile and prompt registration
        res = self.client.post('/api/gateway/ussd', json={'phone': test_phone, 'text': '2'})
        self.assertIn('Ndapota nyoresai zita renyu', res.data.decode())
        
        # Verify in DB that farmer language is now SHO
        with app.app_context():
            farmer = Farmer.query.filter_by(phone=test_phone).first()
            self.assertIsNotNone(farmer)
            self.assertEqual(farmer.language, 'SHO')

    def test_ussd_localized_menu(self):
        # Register a Ndebele-speaking farmer
        with app.app_context():
            f = Farmer(phone='+263772888888', name='Sihle', location='Bulawayo', language='NDE')
            db.session.add(f)
            db.session.commit()

        # Dial *140# -> should return Sindebele Main Menu
        res = self.client.post('/api/gateway/ussd', json={'phone': '+263772888888', 'text': ''})
        self.assertIn('Wamukelekile', res.data.decode())
        self.assertIn('Cela ucingo', res.data.decode()) # Option 4 (Cela ucingo)

    # --- 3. SMS GATEWAY & INTENT FILTERS TESTS ---

    def test_sms_prefix_validation(self):
        # Sending SMS query without prefix 'ADVICE:'
        res = self.client.post('/api/gateway/sms', json={
            'phone': '+263777000111',
            'text': 'How do I harvest wheat?'
        })
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data.decode(), 'Ignored - Missing prefix')

    def test_sms_intent_redirection(self):
        # Send SMS query asking for prices (which USSD handles) -> should trigger redirect advice
        res = self.client.post('/api/gateway/sms', json={
            'phone': '+263777000111',
            'text': 'ADVICE: what is the price of white maize?'
        })
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data.decode(), 'Redirected to USSD')

    def test_sms_rate_limiting(self):
        # Register farmer
        with app.app_context():
            f = Farmer(phone='+263777333444', name='Trust', location='Gweru', language='ENG')
            db.session.add(f)
            
            # Log 3 recent chat queries in the last 2 days
            now = datetime.utcnow()
            for i in range(3):
                q = ChatQuery(
                    farmer_phone='+263777333444',
                    query_text=f'Query {i}',
                    response_text='Reply',
                    timestamp=now - timedelta(days=1)
                )
                db.session.add(q)
            db.session.commit()

        # Send a 4th query -> should trigger Rate Limited rejection SMS
        res = self.client.post('/api/gateway/sms', json={
            'phone': '+263777333444',
            'text': 'ADVICE: How to fertilize?'
        })
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data.decode(), 'Rate limited')

if __name__ == '__main__':
    unittest.main()
