# tests/conftest.py
import sys
import os

# Получаем абсолютный путь к корневой папке проекта (на уровень выше 'tests')
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Добавляем корневую папку в системные пути Python
# Это позволяет pytest найти 'app.py' для импорта.
sys.path.insert(0, root_dir)

# Опционально: можно добавить print для отладки, чтобы увидеть, какой путь был добавлен:
# print(f"Added to path: {root_dir}")