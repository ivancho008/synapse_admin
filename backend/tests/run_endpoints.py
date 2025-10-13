import os
import time
import requests

BASE = os.environ.get('BASE_URL', 'http://127.0.0.1:5000')
RESULTS = []

def register_user(email='test+auto@example.com', password='secret', name='autotest'):
    url = f"{BASE}/auth/register"
    payload = {'email': email, 'password': password, 'name': name}
    r = requests.post(url, json=payload)
    return r

def login_user(email='test+auto@example.com', password='secret'):
    url = f"{BASE}/auth/login"
    payload = {'email': email, 'password': password}
    r = requests.post(url, json=payload)
    return r


def get_protected(token):
    url = f"{BASE}/auth/me"
    headers = {'Authorization': f'Bearer {token}'}
    r = requests.get(url, headers=headers)
    return r


if __name__ == '__main__':
    # small wait to give server time to start
    time.sleep(1)
    print('Registering user...')
    r = register_user()
    print(r.status_code, r.text)
    if r.status_code not in (200,201):
        print('Register may have failed, continuing to login (idempotent)')
    print('Logging in...')
    r2 = login_user()
    print(r2.status_code, r2.text)
    if r2.status_code != 200:
        print('Login failed; stopping')
        raise SystemExit(1)
    token = r2.json().get('access_token')
    if not token:
        print('No token returned; stopping')
        raise SystemExit(1)
    print('Calling protected /auth/me')
    r3 = get_protected(token)
    print(r3.status_code, r3.text)
    if r3.status_code == 200:
        print('Protected endpoint ok')
    else:
        print('Protected endpoint failed')
    print('Done')
