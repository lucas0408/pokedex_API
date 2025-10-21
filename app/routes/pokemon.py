
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models import PokemonUsuario, TipoPokemon, Usuario
from .. import db
import requests
import math
import threading
import time
from pprint import pprint

from concurrent.futures import ThreadPoolExecutor, as_completed

from flask import Blueprint, jsonify, request

pokemon_bp = Blueprint('pokemon', __name__)

GERACOES = {
    1: {'inicio': 1, 'fim': 151},
    2: {'inicio': 152, 'fim': 251},
    3: {'inicio': 252, 'fim': 386},
    4: {'inicio': 387, 'fim': 493},
    5: {'inicio': 494, 'fim': 649},
    6: {'inicio': 650, 'fim': 721},
    7: {'inicio': 722, 'fim': 809},
    8: {'inicio': 810, 'fim': 905},
}


@pokemon_bp.route('/toggle_favorite', methods=['POST'])
@jwt_required()
def toggle_favorite():
    user_id = get_jwt_identity()
    data = request.get_json()
    codigo = data.get('codigo')
    nome = data.get('nome')
    imagem_url = data.get('imagem_url')
    tipos = data.get('tipos', [])
    hp = data.get('hp')
    attack = data.get('attack')
    defense = data.get('defense')

    tipo_obj = None
    if tipos:
        tipo_desc = tipos[0]
        tipo_obj = TipoPokemon.query.filter_by(descricao=tipo_desc).first()
        if not tipo_obj:
            tipo_obj = TipoPokemon(descricao=tipo_desc)
            db.session.add(tipo_obj)
            db.session.commit()

    poke = PokemonUsuario.query.filter_by(id_usuario=user_id, codigo=codigo).first()

    if poke:
        poke.favorito = not poke.favorito

        if not poke.favorito and not poke.grupo_batalha:
            db.session.delete(poke)
    else:
        poke = PokemonUsuario(
            id_usuario=user_id,
            id_tipo_pokemon=tipo_obj.id if tipo_obj else None,
            codigo=codigo,
            imagem_url=imagem_url,
            nome=nome,
            favorito=True,
            grupo_batalha=False
        )
        db.session.add(poke)

    db.session.commit()
    return jsonify({'message': 'Favorito atualizado com sucesso!'}), 200


@pokemon_bp.route('/toggle_battle_group', methods=['POST'])
@jwt_required()
def toggle_battle_group():
    user_id = get_jwt_identity()
    data = request.get_json()
    codigo = data.get('codigo')
    nome = data.get('nome')
    imagem_url = data.get('imagem_url')
    tipos = data.get('tipos', [])

    tipo_obj = None
    if tipos:
        tipo_desc = tipos[0]
        tipo_obj = TipoPokemon.query.filter_by(descricao=tipo_desc).first()
        if not tipo_obj:
            tipo_obj = TipoPokemon(descricao=tipo_desc)
            db.session.add(tipo_obj)
            db.session.commit()

    poke = PokemonUsuario.query.filter_by(id_usuario=user_id, codigo=codigo).first()

    if poke:
        poke.grupo_batalha = not poke.grupo_batalha
        if not poke.favorito and not poke.grupo_batalha:
            db.session.delete(poke)
    else:
        count = PokemonUsuario.query.filter_by(id_usuario=user_id, grupo_batalha=True).count()
        if count >= 6:
            return jsonify({'error': 'Limite de 6 pokémons no grupo de batalha atingido!'}), 400

        poke = PokemonUsuario(
            id_usuario=user_id,
            id_tipo_pokemon=tipo_obj.id if tipo_obj else None,
            codigo=codigo,
            imagem_url=imagem_url,
            nome=nome,
            grupo_batalha=True,
            favorito=False
        )
        db.session.add(poke)

        pprint(poke)

    db.session.commit()
    return jsonify({'message': 'Grupo de batalha atualizado!'}), 200


@pokemon_bp.route('/battle-group', methods=['GET'])
@jwt_required()
def get_battle_group():
    """Lista Pokémons do grupo de batalha"""
    user_id = get_jwt_identity()
    
    pokemons = PokemonUsuario.query.filter_by(
        id_usuario=user_id,
        grupo_batalha=True
    ).all()
    
    result = [{
        'id': p.id,
        'codigo': p.codigo,
        'nome': p.nome,
        'imagem_url': p.imagem_url,
        'tipo': p.tipo.descricao
    } for p in pokemons]
    
    return jsonify({
        'total': len(result),
        'pokemons': result
    }), 200


@pokemon_bp.route('/battle-team', methods=['GET'])
@jwt_required()
def get_battle_team():
    user_id = get_jwt_identity()
    pokemons = PokemonUsuario.query.filter_by(id_usuario=user_id, grupo_batalha=True).all()

    result = []
    try:
        for p in pokemons:
            result.append({
                "id": p.id,
                "codigo": p.codigo,
                "nome": p.nome,
                "imagem_url": p.imagem_url,
                "tipos": [p.tipo.descricao],
                "favorito": p.favorito,
                "grupo_batalha": p.grupo_batalha,
                "hp": 80,
                "attack": 70,
                "defense": 60
            })
        print(pokemons)
        
        return jsonify(result)
    except Exception as a:
        print("erro")
        return None
    
@pokemon_bp.route('/favorites', methods=['GET'])
@jwt_required()
def get_favorite_pokemons():
    """Lista Pokémons marcados como favoritos pelo usuário logado"""
    user_id = get_jwt_identity()

    try:
        pokemons = PokemonUsuario.query.filter_by(
            id_usuario=user_id,
            favorito=True
        ).all()

        result = []
        for p in pokemons:
            result.append({
                "id": p.id,
                "codigo": p.codigo,
                "nome": p.nome,
                "imagem_url": p.imagem_url,
                "tipos": [p.tipo.descricao] if p.tipo else [],
                "favorito": p.favorito,
                "grupo_batalha": p.grupo_batalha,
                "hp": 80,
                "attack": 70,
                "defense": 60
            })

        return jsonify({
            "total": len(result),
            "pokemons": result
        }), 200

    except Exception as e:
        print(f"Erro ao listar pokémons favoritos: {e}")
        return jsonify({"message": "Erro ao obter pokémons favoritos", "error": str(e)}), 500