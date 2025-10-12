import requests
base='http://127.0.0.1:5000'
print('GET /home ->', requests.get(base+'/home').status_code, requests.get(base+'/home').json())
# Try register
r = requests.post(base+'/auth/register', json={'name':'Test User','email':'test@example.com','password':'secret123'})
print('/auth/register', r.status_code, r.text)
# Try login
r2 = requests.post(base+'/auth/login', json={'email':'test@example.com','password':'secret123'})
print('/auth/login', r2.status_code, r2.text)
if r2.ok:
    tok = r2.json().get('access_token')
    h={'Authorization': 'Bearer '+tok}
    r3 = requests.get(base+'/auth/me', headers=h)
    print('/auth/me', r3.status_code, r3.text)
