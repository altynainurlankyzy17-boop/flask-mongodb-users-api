import json
import pytest

# 🚨 ВАЖНО: Убедитесь, что app, USERS и POSTS импортированы корректно
# Если app.py находится в корне, используйте:
from app import app, USERS, POSTS 
# Если app.py не в корне, вам, возможно, потребуется настроить PYTHONPATH

# --- 1. ФИКСТУРЫ ДЛЯ ИЗОЛЯЦИИ ТЕСТОВЫХ ДАННЫХ ---

# Начальное состояние данных (создаем копии, чтобы восстанавливать их)
# Включаем 'user_a', так как ваши тесты показывают, что он существует по умолчанию.
INITIAL_USERS = {
    1: {'id': 1, 'username': 'admin', 'email': 'admin@example.com'},
    2: {'id': 2, 'username': 'user_a', 'email': 'user_a@example.com'}
}
INITIAL_POSTS = {}

@pytest.fixture
def client():
    """Фикстура для тестового клиента Flask."""
    return app.test_client()

@pytest.fixture(autouse=True)
def reset_db_before_test():
    """Автоматическая фикстура для сброса данных USERS и POSTS перед каждым тестом."""
    # Очищаем и восстанавливаем USERS
    USERS.clear()
    USERS.update(INITIAL_USERS)
    # Очищаем и восстанавливаем POSTS
    POSTS.clear()
    POSTS.update(INITIAL_POSTS)
    yield
    # После теста данные снова сбросятся для следующего теста


# --- 2. ИСПРАВЛЕННЫЕ ТЕСТОВЫЕ ФУНКЦИИ ---

def test_1_query_all_users(client):
    """Тест: Получение всех пользователей (Query: allUsers)."""

    # 1. Добавляем 'test_user' с id=3, чтобы избежать конфликта с user_a (id=2)
    USERS[3] = {'id': 3, 'username': 'test_user', 'email': 'test2@example.com'}

    query = """
    query {
      allUsers {
        username
        email
      }
    }
    """
    response = client.post('/graphql', data=json.dumps({'query': query}),
                           content_type='application/json')

    assert response.status_code == 200
    data = json.loads(response.data.decode('utf-8'))

    # Ожидаем ТРЕХ пользователей: admin (1), user_a (2), test_user (3)
    assert len(data['data']['allUsers']) == 3
    
    # Проверка, что 'test_user' находится в списке (зависит от порядка сортировки вашего API)
    usernames = [u['username'] for u in data['data']['allUsers']]
    assert 'test_user' in usernames
    assert 'admin' in usernames


def test_2_query_single_post(client):
    """Тест: Получение одного поста по ID (Query: post)."""

    # 1. Добавляем тестовый пост в POSTS (используем ID, который не будет конфликтовать)
    POSTS[10] = {'id': 10, 'title': 'Тестовый пост', 'content': 'Контент.', 'author_id': 1}

    query = """
    query {
      post(id: 10) {
        title
        author {
          username
        }
      }
    }
    """
    response = client.post('/graphql', data=json.dumps({'query': query}),
                           content_type='application/json')

    assert response.status_code == 200
    data = json.loads(response.data.decode('utf-8'))
    
    # Убеждаемся, что данные поста не None, прежде чем обращаться к 'title'
    assert data['data']['post'] is not None 
    assert data['data']['post']['title'] == 'Тестовый пост'


def test_3_mutation_create_post(client):
    """Тест: Создание нового поста (Mutation: createPost)."""

    mutation = """
    mutation {
      createPost(title: "Новый пост", content: "Контент нового поста", authorId: 1) {
        post {
          id
          title
          content
          author {
            username
          }
        }
      }
    }
    """
    response = client.post('/graphql', data=json.dumps({'query': mutation}),
                           content_type='application/json')

    assert response.status_code == 200
    data = json.loads(response.data.decode('utf-8'))
    new_post = data['data']['createPost']['post']

    assert new_post['title'] == 'Новый пост'
    assert new_post['author']['username'] == 'admin'

    # Проверка, что пост действительно добавлен в словарь POSTS
    # Если мутация работает правильно, она должна добавить пост и вернуть его ID.
    assert new_post['id'] in POSTS
    assert POSTS[new_post['id']]['title'] == 'Новый пост'


def test_4_mutation_update_post(client):
    """Тест: Обновление существующего поста (Mutation: updatePost)."""

    # 1. Создаем пост для обновления (ID 20)
    POSTS[20] = {'id': 20, 'title': 'Старый заголовок', 'content': 'Старый контент.', 'author_id': 1}

    mutation = """
    mutation {
      updatePost(id: 20, title: "Обновленный заголовок") {
        post {
          id
          title
          content
        }
      }
    }
    """
    response = client.post('/graphql', data=json.dumps({'query': mutation}),
                           content_type='application/json')

    assert response.status_code == 200
    data = json.loads(response.data.decode('utf-8'))
    
    # Убеждаемся, что данные не None
    assert data['data']['updatePost']['post'] is not None 
    updated_post = data['data']['updatePost']['post']

    assert updated_post['title'] == 'Обновленный заголовок'
    # Проверяем, что глобальный словарь POSTS обновлен
    assert POSTS[20]['title'] == 'Обновленный заголовок'


def test_5_mutation_delete_post(client):
    """Тест: Удаление поста (Mutation: deletePost)."""

    # 1. Создаем пост для удаления (ID 30)
    POSTS[30] = {'id': 30, 'title': 'Удалить меня', 'content': 'Скоро исчезну.', 'author_id': 1}

    mutation = """
    mutation {
      deletePost(id: 30) {
        success
      }
    }
    """
    response = client.post('/graphql', data=json.dumps({'query': mutation}),
                           content_type='application/json')

    assert response.status_code == 200
    data = json.loads(response.data.decode('utf-8'))

    assert data['data']['deletePost']['success'] == True
    
    # Проверка, что пост удален из словаря POSTS
    assert 30 not in POSTS


def test_6_query_post_not_found(client):
    """Тест: Проверка, что пост не найден (для покрытия кода обработки ошибок)."""
    
    # Поста с ID 99 не существует
    query = """
    query {
      post(id: 99) {
        title
      }
    }
    """
    response = client.post('/graphql', data=json.dumps({'query': query}),
                           content_type='application/json')

    assert response.status_code == 200
    data = json.loads(response.data.decode('utf-8'))
    
    # Ожидаем, что резолвер вернет None, а не бросит ошибку
    assert data['data']['post'] is None