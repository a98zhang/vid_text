from flask import Flask, render_template
from flask_socketio import SocketIO, emit
import threading
import requests
import os
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
last_update_id = None

def send_to_display(text):
    socketio.emit('show_text', {'text': text}, namespace='/')

def poll_telegram():
    global last_update_id
    while True:
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getUpdates"
            params = {"timeout": 10, "offset": last_update_id}
            response = requests.get(url, params=params, timeout=15)
            data = response.json()
            for update in data.get("result", []):
                last_update_id = update["update_id"] + 1
                message = update.get("message", {})
                text = message.get("text", "")
                if text:
                    send_to_display(text)
        except Exception as e:
            print(f"Telegram error: {e}")

@app.route('/')
def display():
    return render_template('display.html')

@app.route('/input')
def input_page():
    return render_template('input.html')

@socketio.on('new_text')
def handle_text(data):
    emit('show_text', data, broadcast=True)

if __name__ == '__main__':
    t = threading.Thread(target=poll_telegram, daemon=True)
    t.start()
    socketio.run(app, port=5001, debug=False, allow_unsafe_werkzeug=True)