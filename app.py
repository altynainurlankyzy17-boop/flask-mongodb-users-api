# app.py

import asyncio
import os
from dotenv import load_dotenv 
# Загружаем переменные из файла .env (например, MONGO_URI)
load_dotenv() 

from flask import Flask, jsonify, request, url_for, redirect, render_template

# --- Импорты для задания ---
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_pymongo import PyMongo
# from authlib.integrations.flask_client import OAuth # Закомментировано для устранения 401

# --- Инициализация Flask и Rate Limiter ---
app = Flask(__name__)

# Инициализация Rate Limiter: ограничение по IP-адресу клиента
limiter = Limiter(
    key_func=get_remote_address, # Использует IP-адрес для идентификации клиента
    app=app,
    default_limits=["100 per day", "10 per hour"] # Общие лимиты
)

# --- Настройки приложения (из вашего config.py или .env) ---
# Убедитесь, что MONGO_URI установлен правильно в вашем .env
app.config["MONGO_URI"] = os.environ.get("MONGO_URI", "mongodb://localhost:27017/myDatabase")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "your-fallback-secret-key")

# Параметры OAuth закомментированы, чтобы избежать ошибки 401:
# app.config["OAUTH_CLIENT_ID"] = os.environ.get("GOOGLE_CLIENT_ID")
# app.config["OAUTH_CLIENT_SECRET"] = os.environ.get("GOOGLE_CLIENT_SECRET")

# --- Инициализация DB и OAuth ---
mongo = PyMongo(app)
db = mongo.db

# Инициализация OAuth закомментирована:
# oauth = OAuth(app)
# google = oauth.register(
#     name='google',
#     client_id=app.config.get("OAUTH_CLIENT_ID"),
#     client_secret=app.config.get("OAUTH_CLIENT_SECRET"),
#     access_token_url='https://oauth2.googleapis.com/token',
#     access_token_params=None,
#     authorize_url='https://accounts.google.com/o/oauth2/auth',
#     authorize_params=None,
#     api_base_url='https://www.googleapis.com/oauth2/v1/',
#     client_kwargs={'scope': 'openid email profile'},
# )

# -----------------------------------------------------
# АСИНХРОННЫЙ ЭНДПОИНТ И RATE LIMITING (ЗАДАНИЕ)
# -----------------------------------------------------

@app.route("/upload", methods=["POST"])
# Применяем лимит: 3 запроса в течение 1 минуты
@limiter.limit("3 per minute") 
async def upload_file():
    """
    Асинхронный эндпоинт, имитирующий длительную операцию (например, загрузку файла).
    """
    print(f"[{request.remote_addr}] Начало асинхронной операции...")
    
    # Имитация долгой операции ввода-вывода (5 секунд)
    # Ключевое слово 'await' позволяет Flask обрабатывать другие запросы параллельно.
    await asyncio.sleep(5) 
    
    print(f"[{request.remote_addr}] Асинхронная операция завершена.")
    
    # Возвращаем ответ
    return jsonify({"message": "Операция (имитация загрузки) успешно выполнена!"})


# -----------------------------------------------------
# СУЩЕСТВУЮЩИЕ ЭНДПОИНТЫ (Оставлен только index)
# -----------------------------------------------------

@app.route("/")
def index():
    # Эта строка, вероятно, все еще будет давать ошибку, если нет данных в MongoDB.
    # Но это не мешает работать эндпоинту /upload.
    try:
        user = db.users.find_one({"_id": 1})
    except Exception as e:
        # В случае ошибки MongoDB просто возвращаем пустой шаблон
        user = None
    return render_template("index.html", user=user)

# Эндпоинт /login закомментирован:
# @app.route("/login")
# def login():
#     return google.authorize_redirect(url_for('authorize', _external=True))
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/')
def hello_world():
    return 'Hello from Flask in a Docker Container!'

# Эндпоинт для Health Check
@app.route('/health')
def health_check():
    # Возвращает статус 200 OK.
    # В реальном приложении здесь можно проверять подключение к БД, кэшу и т.д.
    return jsonify(status="UP", service="my-flask-app"), 200

if __name__ == '__main__':
    # Используем Gunicorn или другой WSGI-сервер в продакшене.
    # Для простоты в этом примере, если запуск идет не через Gunicorn,
    # мы просто запускаем встроенный сервер Flask.
    app.run(host='0.0.0.0', port=5000)
if __name__ == '__main__':
    app.run(debug=True)