import requests

base='http://127.0.0.1:5000'

# 1) Registrar un usuario (si ya existe, ignorar)
try:
    r = requests.post(f"{base}/auth/register", json={"email":"test@example.com","password":"secret","name":"test"})
    print('register', r.status_code, r.text)
except Exception as e:
    print('register error', e)

# 2) Login para obtener token
try:
    r = requests.post(f"{base}/auth/login", json={"email":"test@example.com","password":"secret"})
    print('login', r.status_code, r.text)
    if r.status_code == 200:
        token = r.json().get('access_token')
        headers = {'Authorization': f'Bearer {token}'}
        r2 = requests.get(f"{base}/tarea/estadisticas", headers=headers)
        print('estadisticas', r2.status_code, r2.text)
    else:
        print('login failed; cannot call protected endpoint')
except Exception as e:
    print('login/error', e)
