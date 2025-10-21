from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token
from ..models import Usuario
from .. import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json

    if not all(k in data for k in ['nome', 'login', 'email', 'senha']):
        return jsonify({'message': 'Dados incompletos'}), 400
    
    if Usuario.query.filter_by(login=data['login']).first():
        return jsonify({'message': 'Login já cadastrado'}), 400
    
    if Usuario.query.filter_by(email=data['email']).first():
        return jsonify({'message': 'Email já cadastrado'}), 400
    
    hashed_password = generate_password_hash(data['senha'])
    usuario = Usuario(
        nome=data['nome'],
        login=data['login'],
        email=data['email'],
        senha=hashed_password,
        dt_inclusao=db.func.now()
    )
    db.session.add(usuario)
    db.session.commit()
    return jsonify({'message': 'Usuário cadastrado com sucesso'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    login_or_email = data.get('login')  
    senha = data.get('senha')

    if not login_or_email or not senha:
        return jsonify({'message': 'Login e senha são obrigatórios'}), 400

    usuario = Usuario.query.filter_by(login=login_or_email).first()

    if not usuario or not check_password_hash(usuario.senha, senha):
        usuario = Usuario.query.filter_by(email=login_or_email).first()
        if not usuario or not check_password_hash(usuario.senha, senha):
            return jsonify({'message': 'Login ou senha incorretos'}), 401

    token = create_access_token(identity=str(usuario.id))

    usuario_data = {
        'id': usuario.id,
        'nome': usuario.nome,
        'login': usuario.login,
        'email': usuario.email,
        'role': usuario.role,
        'dt_inclusao': usuario.dt_inclusao.isoformat() if usuario.dt_inclusao else None,
        'dt_alteracao': usuario.dt_alteracao.isoformat() if usuario.dt_alteracao else None,
        'total_pokemons': len(usuario.pokemons)  
    }

    return jsonify({'access_token': token, 'user': usuario_data})
