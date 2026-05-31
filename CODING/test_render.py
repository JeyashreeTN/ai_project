from app import app
from flask import render_template
with app.app_context():
    with app.test_request_context():
        try:
            render_template('extracted_images.html', images=['test.jpg'])
            print("Template rendered successfully.")
        except Exception as e:
            print(f"Error rendering template: {e}")
