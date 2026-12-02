from flask import request, jsonify, current_app
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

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
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({'message': 'Dados inválidos'}), 400

    campos = ['username', 'email', 'password']

    if any(not data.get(campo) for campo in campos):
        return jsonify({'message': 'Todos os campos são obrigatórios'}), 400
    
    novoUsuario = User(
        username=data['username'],
        email=data['email'],
        password=data['password']
    )

    try:
        db.session.add(novoUsuario)
        db.session.commit()

    except IntegrityError:
        db.session.rollback()
        return jsonify({'message': 'Usuário ou e-mail já cadastrado'}), 409

    except SQLAlchemyError: 
        db.session.rollback()
        current_app.logger.exception('Erro ao cadastrar usuário')
        return jsonify({'message': 'Erro interno no servidor'}), 500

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

        return jsonify({"token": token, "usuario": user_json}), 200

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
