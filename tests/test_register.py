import pytest
from flask import Flask
from sqlalchemy.exc import SQLAlchemyError

from app import db
from model.user import User
from routes.user import registrar


@pytest.fixture
def client():
    teste_app = Flask(__name__)

    teste_app.config.update(
        TESTING=True,
        SQLALCHEMY_DATABASE_URI='sqlite:///:memory:',
        SQLALCHEMY_TRACK_MODIFICATIONS=False
    )

    db.init_app(teste_app)

    teste_app.add_url_rule(
        '/register',
        view_func=registrar,
        methods=['POST']
    )

    with teste_app.app_context():
        db.create_all()

        yield teste_app.test_client()

        db.session.remove()
        db.drop_all()


def test_cadastro_sucesso(client):
    response = client.post('/register', json={
        'username': 'arthur',
        'email': 'arthur@gmail.com',
        'password': '123456'
    })

    assert response.status_code == 201
    assert response.json['username'] == 'arthur'


def teste_cadastro_dados_invalidos(client):
    response = client.post('/register', json={
        'username': 'arthur',
        'email': 'arthur@gmail.com'
    })

    assert response.status_code == 400


def teste_usuario_duplicado(client):
    dados = {
        'username': 'arthur',
        'email': 'arthur@gmail.com',
        'password': '123456'
    }

    client.post('/register', json=dados)

    response = client.post('/register', json={
        'username': 'arthur',
        'email': 'arthur@gmail.com',
        'password': '654321'
    })

    assert response.status_code == 409


def test_erro_interno_no_banco(client, monkeypatch):
    def falhar_commit():
        raise SQLAlchemyError('Falha simulada')

    monkeypatch.setattr(db.session(), 'commit', falhar_commit)

    response = client.post('/register', json={
        'username': 'arthur',
        'email': 'arthur@gmail.com',
        'password': '123456'
    })

    assert response.status_code == 500
