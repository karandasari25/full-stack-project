import logging
logging.basicConfig(level=logging.DEBUG)
from app import app, get_db_connection
from flask import session

client = app.test_client()

print("Testing /")
r = client.get('/')
print(r.status_code)

print("Testing /login")
r = client.get('/login')
print(r.status_code)

print("Testing /register")
r = client.get('/register')
print(r.status_code)

print("Testing /issues")
r = client.get('/issues')
print(r.status_code)

with client.session_transaction() as sess:
    sess['user_id'] = 1
    sess['role'] = 'admin'
    sess['name'] = 'Admin User'

print("Testing /admin")
r = client.get('/admin')
print(r.status_code)

print("Testing /report")
r = client.get('/report')
print(r.status_code)

print("Testing /issue/1")
r = client.get('/issue/1')
print(r.status_code)
