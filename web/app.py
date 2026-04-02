
import os
import requests
from flask import Flask, render_template, request, jsonify, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'win98-chat-secret-key')
OLLAMA_URL = os.environ.get('OLLAMA_URL', 'http://ollama-service:11434')

# Хранилище истории (в реальном приложении используйте БД)
chat_history = []

@app.route('/')
def index():
    models = ['tinyllama:latest']
    try:
        resp = requests.get(f"{OLLAMA_URL}/api/tags", timeout=3)
        if resp.status_code == 200:
            data = resp.json()
            if data.get('models'):
                models = [m['name'] for m in data['models']]
    except:
        pass
    
    return render_template('index.html', 
                         models=models, 
                         history=chat_history[-20:],  # последние 20 сообщений
                         selected_model='tinyllama:latest')

@app.route('/chat_form', methods=['POST'])
def chat_form():
    global chat_history
    message = request.form.get('message', '')
    model = request.form.get('model', 'tinyllama:latest')
    temperature = float(request.form.get('temperature', 0.7))
    
    if not message:
        return redirect(url_for('index'))
    
    # Сохраняем сообщение пользователя
    chat_history.append({'role': 'user', 'content': message})
    
    try:
        resp = requests.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": model, 
                "prompt": message, 
                "stream": False,
                "options": {"temperature": temperature}
            },
            timeout=120
        )
        
        if resp.status_code == 200:
            response_text = resp.json().get('response', '')
            chat_history.append({'role': 'assistant', 'content': response_text})
        else:
            error_msg = f"Error: {resp.status_code}"
            chat_history.append({'role': 'assistant', 'content': error_msg})
            
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        chat_history.append({'role': 'assistant', 'content': error_msg})
    
    # Ограничиваем историю 50 сообщениями
    if len(chat_history) > 50:
        chat_history = chat_history[-50:]
    
    return redirect(url_for('index'))

@app.route('/clear')
def clear():
    global chat_history
    chat_history = []
    return redirect(url_for('index'))

@app.route('/health')
def health():
    try:
        requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
        return jsonify({"status": "ok"})
    except:
        return jsonify({"status": "error"}), 503

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
