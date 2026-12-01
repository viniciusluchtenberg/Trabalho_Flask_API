from flask import request, jsonify
from sqlalchemy import asc, desc

from app import app, db
from model.user import User

from datetime import datetime, timedelta, timezone
from jwt import generate_jwt, verify_jwt

@app.route("/users", methods=["GET"])
def lista_usuarios():
    authorization = request.headers.get('Authorization')
    token = authorization.split(' ')[1] if authorization else None

    if not token:
        return jsonify({'message': 'Está faltando o token'}), 401

    payload = verify_jwt(token)

    if not payload:
        return jsonify({'message': 'Token Inválido'}), 401

    usuarios = User.query.all()

    resultado = [
        {
            'id': user.id,
            'username': user.username,
            'email': user.email
        }
        for user in usuarios
    ]

    return jsonify(resultado), 200

@app.route('/register', methods=['POST'])
def registrar():
    data = request.get_json()

    novoUsuario = User(
        username=data['username'],
        email=data['email'],
        password=data['password']
    )

    db.session.add(novoUsuario)
    db.session.commit()

    return jsonify({
        'id': novoUsuario.id,
        'username': novoUsuario.username,
        'email': novoUsuario.email
    }), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    usuario = User.query.filter_by(
        username=data['username'],
        password=data['password']
    ).first()

    if usuario:
        payload = {
            'exp': datetime.now(timezone.utc) + timedelta(minutes=30),
            'iat': datetime.now(timezone.utc),
            'sub': str(usuario.id)
        }

        token = generate_jwt(payload)

        user_json = {
            'id': usuario.id,
            'username': usuario.username,
            'email': usuario.email
        }

        return jsonify({"token": token, "usuario": user_json}), 201

    return jsonify({"message": "Nome de Usuário ou Senha Incorreta"}), 422


@app.route('/users/<int:user_id>', methods=['DELETE'])
def deletar_usuario(user_id):
    authorization = request.headers.get('Authorization')
    token = authorization.split(' ')[1] if authorization else None

    if not token:
        return jsonify({'message': 'Está faltando o Token'}), 401

    payload = verify_jwt(token)

    if not payload:
        return jsonify({'message': 'Token Inválido'}), 401

    usuario = User.query.get(user_id)

    if not usuario:
        return jsonify({'message': 'Usuário Não Encontrado'}), 404

    db.session.delete(usuario)
    db.session.commit()

    return jsonify({'message': 'Usuário deletado com Sucesso'}), 200
