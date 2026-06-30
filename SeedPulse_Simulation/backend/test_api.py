import unittest
import json
import os
import sqlite3
from app import app
import database

class SeedPulseApiTestCase(unittest.TestCase):
    def setUp(self):
        # Configure app for testing
        app.config['TESTING'] = True
        self.client = app.test_client()
        
        # Override DB path for testing so we don't mess up main db
        database.DB_PATH = os.path.join(os.path.dirname(__file__), 'test_seedpulse.db')
        database.init_db()

    def tearDown(self):
        # Remove test db
        if os.path.exists(database.DB_PATH):
            try:
                os.remove(database.DB_PATH)
            except OSError:
                pass

    def test_get_varieties(self):
        res = self.client.get('/api/varieties')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertTrue(len(data['varieties']) > 0)
        self.assertEqual(data['varieties'][0]['name'], 'SC608')

    def test_get_depots(self):
        res = self.client.get('/api/depots')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertTrue(len(data['depots']) > 0)

    def test_get_market_prices(self):
        res = self.client.get('/api/market-prices')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertTrue(len(data['prices']) > 0)

    def test_register_farmer(self):
        payload = {
            'phone': '+263770000111',
            'name': 'Test Farmer',
            'location': 'Chinhoyi',
            'seed_variety': 'SC727'
        }
        res = self.client.post('/api/register', json=payload)
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])

        # Verify in DB
        conn = database.get_db_connection()
        farmer = conn.execute("SELECT * FROM farmers WHERE phone = ?", (payload['phone'],)).fetchone()
        conn.close()
        self.assertIsNotNone(farmer)
        self.assertEqual(farmer['name'], 'Test Farmer')

    def test_chat_advisory(self):
        payload = {
            'phone': '+263770000111',
            'query': 'How deep should I plant SC608?',
            'variety_name': 'SC608'
        }
        res = self.client.post('/api/chat', json=payload)
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        self.assertIn('depth', data['response'].lower())
        self.assertEqual(data['topic'], 'Planting')

    def test_place_order(self):
        payload = {
            'phone': '+263770000111',
            'variety_name': 'SC608',
            'quantity': 25,
            'depot_name': 'Harare Depot'
        }
        res = self.client.post('/api/orders', json=payload)
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])

        # Verify order created
        conn = database.get_db_connection()
        order = conn.execute("SELECT * FROM orders WHERE farmer_phone = ?", (payload['phone'],)).fetchone()
        conn.close()
        self.assertIsNotNone(order)
        self.assertEqual(order['variety_name'], 'SC608')
        self.assertEqual(order['quantity'], 25)

    def test_admin_metrics(self):
        # Seed a farmer and an order
        self.client.post('/api/register', json={
            'phone': '+263779999999', 'name': 'Admin Test Farmer', 'location': 'Gweru', 'seed_variety': 'SC513'
        })
        self.client.post('/api/orders', json={
            'phone': '+263779999999', 'variety_name': 'SC513', 'quantity': 10, 'depot_name': 'Gweru Depot'
        })

        res = self.client.get('/api/admin/metrics')
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data)
        self.assertTrue(data['success'])
        
        metrics = data['metrics']
        self.assertTrue(metrics['total_farmers'] > 0)
        self.assertTrue(metrics['total_orders'] > 0)
        self.assertIn('Gweru', metrics['regions'])
        self.assertIn('SC513', metrics['variety_popularity'])

    def test_ussd_simulation(self):
        # 1. Main menu - unregistered triggers language choice
        res = self.client.post('/api/ussd', json={'phone': '+263770999888', 'text': ''})
        self.assertEqual(res.status_code, 200)
        self.assertIn('Select Language', res.data.decode())

        # 2. Selecting option 1 (English) triggers registration notice
        res = self.client.post('/api/ussd', json={'phone': '+263770999888', 'text': '1'})
        self.assertEqual(res.status_code, 200)
        self.assertIn('Please register', res.data.decode())

        # 3. Dialing from a pre-registered farmer phone (+263771111111 is seeded as ENG) -> triggers main menu
        res = self.client.post('/api/ussd', json={'phone': '+263771111111', 'text': ''})
        self.assertEqual(res.status_code, 200)
        self.assertIn('SeedPulse Hub', res.data.decode())

if __name__ == '__main__':
    unittest.main()
