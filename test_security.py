import unittest
from unittest.mock import patch
import security_check
from main import create_app

class TestSecurityCheck(unittest.TestCase):

    def test_password_check_success(self):
        with patch('getpass.getpass', side_effect=['voiceassistant123']):
            self.assertTrue(security_check.password_check())

    def test_password_check_failure(self):
        with patch('getpass.getpass', side_effect=['wrong', 'wrong', 'wrong']):
            self.assertFalse(security_check.password_check())

    def test_simulated_biometrics(self):
        self.assertTrue(security_check.face_lock_check())
        self.assertTrue(security_check.fingerprint_check())
        self.assertTrue(security_check.retina_scan_check())

    def test_perform_security_checks_success(self):
        with patch('security_check.password_check', return_value=True), \
             patch('security_check.face_lock_check', return_value=True), \
             patch('security_check.fingerprint_check', return_value=True), \
             patch('security_check.retina_scan_check', return_value=True):
            self.assertTrue(security_check.perform_security_checks())

    def test_perform_security_checks_failure(self):
        with patch('security_check.password_check', return_value=False):
            self.assertFalse(security_check.perform_security_checks())

class TestFlaskApp(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()
        self.app.testing = True

    def test_login_page_loads(self):
        response = self.client.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Login', response.data)

    def test_login_success(self):
        response = self.client.post('/login', data={'password': 'voiceassistant123'}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Multi-Factor' in response.data or b'biometric' in response.data or b'MFA' in response.data, [True])


    def test_login_failure(self):
        response = self.client.post('/login', data={'password': 'wrongpassword'}, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Invalid password', response.data)

    def test_protected_route_requires_login(self):
        response = self.client.post('/api/message', json={'text': 'Hello'})
        self.assertEqual(response.status_code, 401)
        self.assertIn(b'Unauthorized', response.data)

    def test_protected_route_after_login(self):
        with self.client:
            self.client.post('/login', data={'password': 'voiceassistant123'}, follow_redirects=True)
            response = self.client.post('/api/message', json={'text': 'Hello'})
            self.assertEqual(response.status_code, 200)
            self.assertIn(b'response', response.data)

if __name__ == '__main__':
    unittest.main()
