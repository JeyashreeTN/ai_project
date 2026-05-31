from app import app, db, User
import io

app.config['TESTING'] = True
app.config['WTF_CSRF_ENABLED'] = False
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

with app.app_context():
    db.create_all()
    user = User(username='testuser', password='password')
    db.session.add(user)
    db.session.commit()

client = app.test_client()

with client.session_transaction() as sess:
    sess['user_id'] = 1
    sess['username'] = 'testuser'

import PyPDF2
pdf = PyPDF2.PdfWriter()
pdf.add_blank_page(width=72, height=72)
pdf_bytes = io.BytesIO()
pdf.write(pdf_bytes)
pdf_bytes.seek(0)

data = {
    'file': (pdf_bytes, 'test.pdf')
}

response = client.post('/extract_diagrams', data=data, content_type='multipart/form-data')
print("Status Code:", response.status_code)
if response.status_code == 500:
    print(response.data.decode('utf-8'))
