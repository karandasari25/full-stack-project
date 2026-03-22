import logging
logging.basicConfig(level=logging.DEBUG)
from app import app, get_db_connection
from flask import session

client = app.test_client()
with client.session_transaction() as sess:
    sess['user_id'] = 1
    sess['role'] = 'admin'
    sess['name'] = 'Admin User'

response = client.get('/admin')
print(response.status_code)
if response.status_code == 500:
    print(response.data.decode('utf-8'))
