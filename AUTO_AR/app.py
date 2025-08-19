from flask import Flask
from config import UPLOAD_FOLDER
from routes import init_routes

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize routes
init_routes(app)

if __name__ == '__main__':
    app.run(debug=True, host='localhost', port=5000)