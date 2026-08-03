from flask import Flask
from routes.auth import auth_bp
from routes.documents import documents_bp
from routes.chat import chat_bp
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

@app.route("/")
def hello_world():
    return"<p>IntelliDocs - Backend</p>"

app.register_blueprint(auth_bp,url_prefix="/auth")
app.register_blueprint(documents_bp, url_prefix="/documents")
app.register_blueprint(chat_bp, url_prefix = "/chat")

if __name__ == "__main__":
    app.run(debug = True)
