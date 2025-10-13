#!/usr/bin/env python3
"""Check backend endpoints and print responses/errors.

Usage: python check_endpoints.py
"""
import urllib.request
import urllib.error
import json

BASE = 'http://127.0.0.1:5000'

def call_get(path):
    url = BASE + path
    try:
        with urllib.request.urlopen(url, timeout=10) as r:
            body = r.read()
            print(f'GET {path} -> {r.getcode()}')
            try:
                print(body.decode())
            except Exception:
                print(body)
    except urllib.error.HTTPError as he:
        print(f'GET {path} -> HTTP {he.code}')
        try:
            print(he.read().decode())
        except Exception:
            print(repr(he))
    except Exception as e:
        print(f'GET {path} ERROR:', e)

def call_post(path, payload):
    url = BASE + path
    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            body = r.read()
            print(f'POST {path} -> {r.getcode()}')
            try:
                print(body.decode())
            except Exception:
                print(body)
    except urllib.error.HTTPError as he:
        print(f'POST {path} -> HTTP {he.code}')
        try:
            print(he.read().decode())
        except Exception:
            print(repr(he))
    except Exception as e:
        print(f'POST {path} ERROR:', e)

if __name__ == '__main__':
    call_get('/api/health')
    call_get('/api/sessions')
    call_post('/api/sessions', {
        'technique': 'Pomodoro',
        'duration': 25,
        'effectiveness': 80,
        'completed': True,
        'notes': 'Test from check_endpoints.py'
    })
