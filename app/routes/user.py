from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from ..models import Usuario
from .. import db
from datetime import datetime

user_bp = Blueprint('user', __name__)


@user_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    """Obtém perfil do usuário logado"""
    user_id = get_jwt_identity()
    usuario = Usuario.query.get(user_id)
    
    if not usuario:
        return jsonify({'message': 'Usuário não encontrado'}), 404
    
    return jsonify({
        'id': usuario.id,
        'nome': usuario.nome,
        'login': usuario.login,
        'email': usuario.email,
        'dt_inclusao': usuario.dt_inclusao.isoformat() if usuario.dt_inclusao else None,
        'total_pokemons': len(usuario.pokemons)
    }), 200



@user_bp.route('/list', methods=['GET'])
@jwt_required()
def list_users():
    """Lista todos os usuários (opcional - apenas para admin)"""
    usuarios = Usuario.query.all()
    
    result = [{
        'id': u.id,
        'nome': u.nome,
        'login': u.login,
        'email': u.email,
        'role': u.role,
        'total_pokemons': len(u.pokemons),
        'dt_inclusao': u.dt_inclusao.isoformat() if u.dt_inclusao else None
    } for u in usuarios]
    
    return jsonify({
        'total': len(result),
        'usuarios': result
    }), 200


@user_bp.route('/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    """Obtém informações públicas de um usuário"""
    usuario = Usuario.query.get(user_id)
    
    if not usuario:
        return jsonify({'message': 'Usuário não encontrado'}), 404
    
    return jsonify({
        'id': usuario.id,
        'nome': usuario.nome,
        'login': usuario.login,
        'total_pokemons': len(usuario.pokemons)
    }), 200

@user_bp.route('/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    try:
        current_user_id = get_jwt_identity()
        current_user = Usuario.query.get(current_user_id)

        if not current_user or current_user.role != 'admin':
            return jsonify({'message': 'Acesso negado'}), 403

        usuario = Usuario.query.get(user_id)
        if not usuario:
            return jsonify({'message': 'Usuário não encontrado'}), 404

        # Evita que o admin delete a própria conta
        if usuario.id == current_user_id:
            return jsonify({'message': 'Você não pode excluir sua própria conta'}), 400

        db.session.delete(usuario)
        db.session.commit()

        return jsonify({'message': f"Usuário '{usuario.login}' excluído com sucesso"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Erro ao excluir usuário', 'error': str(e)}), 500


@user_bp.route('/<int:user_id>', methods=['PATCH'])
@jwt_required()
def update_user_role(user_id):
    try:
        current_user_id = get_jwt_identity()
        current_user = Usuario.query.get(current_user_id)

        if not current_user or current_user.role != 'admin':
            return jsonify({'message': 'Acesso negado'}), 403

        usuario = Usuario.query.get(user_id)
        if not usuario:
            return jsonify({'message': 'Usuário não encontrado'}), 404

        data = request.json
        new_role = data.get('role')
        if not new_role or new_role not in ['admin', 'user']:
            return jsonify({'message': 'Role inválido'}), 400

        usuario.role = new_role
        usuario.dt_alteracao = db.func.now()
        db.session.commit()

        return jsonify({'message': f'Role do usuário atualizado para {new_role}'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Erro ao atualizar role', 'error': str(e)}), 500
