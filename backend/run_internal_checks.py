#!/usr/bin/env python3
"""Run endpoints in-process using Flask test_client and print results."""
import json
import traceback
import concentration_backend as cb

app = cb.app

LOG = 'endpoint_checks.log'

def write(msg):
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(msg + '\n')

def call(path, method='GET', json_data=None):
    with app.test_client() as client:
        try:
            if method == 'GET':
                r = client.get(path)
            else:
                r = client.post(path, json=json_data)
            write(f"{method} {path} -> {r.status_code}")
            try:
                write(r.get_data(as_text=True))
            except Exception:
                write(repr(r.data))
        except Exception:
            write(f"EXCEPTION calling {path}:\n" + traceback.format_exc())

if __name__ == '__main__':
    # clear previous log
    open(LOG, 'w', encoding='utf-8').close()
    call('/api/health')
    call('/api/sessions')
    call('/api/sessions', method='POST', json_data={
        'technique': 'Pomodoro',
        'duration': 25,
        'effectiveness': 80,
        'completed': True,
        'notes': 'internal test'
    })
    print('WROTE', LOG)
