from flask import request, jsonify
from sqlalchemy import asc, desc

from app import app, db
from model.user import User

import datetime
from jwt import generate_jwt, verify_jwt

@app.route("/users", methods=["GET"])
def lista_usuarios():
    authorization = request.headers.get('Authorization')
    token = authorization.split(' ')[1] if authorization else None

    if not token:
        return jsonify({'message': 'Token is missing'}), 401

    payload = verify_jwt(token)

    if not payload:
        return jsonify({'message': 'Token is invalid'}), 401

    users = User.query.all()

    result = [
        {
            'id': user.id,
            'username': user.username,
            'email': user.email
        }
        for user in users
    ]

    return jsonify(result), 200

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()

    new_user = User(
        username=data['username'],
        email=data['email'],
        password=data['password']
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        'id': new_user.id,
        'username': new_user.username,
        'email': new_user.email
    }), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    user = User.query.filter_by(
        username=data['username'],
        password=data['password']
    ).first()

    if user:
        payload = {
            'exp': datetime.datetime.utcnow() + datetime.timedelta(minutes=30),
            'iat': datetime.datetime.utcnow(),
            'sub': str(user.id)
        }

        token = generate_jwt(payload)

        user_json = {
            'id': user.id,
            'username': user.username,
            'email': user.email
        }

        return jsonify({"token": token, "user": user_json}), 201

    return jsonify({"message": "Invalid username or password"}), 422
