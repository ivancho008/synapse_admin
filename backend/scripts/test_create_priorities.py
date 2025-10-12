import requests
base='http://127.0.0.1:5000'
# register
r = requests.post(base+'/auth/register', json={'name':'priouser','email':'prio@example.com','password':'secret123'})
print('register', r.status_code, r.text)
# login
r2 = requests.post(base+'/auth/login', json={'email':'prio@example.com','password':'secret123'})
print('login', r2.status_code, r2.text)
if not r2.ok:
    exit(1)
tok = r2.json()['access_token']
H={'Authorization': 'Bearer '+tok, 'Content-Type':'application/json'}
for p in ['baja','media','alta']:
    payload = {'titulo': f'Tarea {p}', 'prioridad': p}
    r3 = requests.post(base+'/tarea', json=payload, headers=H)
    print('create', p, r3.status_code, r3.text)
# stats
r4 = requests.get(base+'/tarea/estadisticas', headers=H)
print('stats', r4.status_code, r4.text)
