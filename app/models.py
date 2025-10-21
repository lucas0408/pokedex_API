from .extensions import db

class Usuario(db.Model):
    __tablename__ = 'usuario'

    id = db.Column('id_usuario', db.Integer, primary_key=True)
    nome = db.Column(db.String, nullable=False)
    login = db.Column(db.String, unique=True, nullable=False)
    email = db.Column(db.String, unique=True, nullable=False)
    senha = db.Column(db.String, nullable=False)
    dt_inclusao = db.Column(db.DateTime, nullable=False)
    dt_alteracao = db.Column(db.DateTime)
    role = db.Column(db.String)
    
    pokemons = db.relationship('PokemonUsuario', backref='usuario', lazy=True)


class TipoPokemon(db.Model):
    __tablename__ = 'tipo_pokemon'
    id = db.Column('id_tipo_pokemon', db.Integer, primary_key=True)
    descricao = db.Column(db.String, nullable=False)

    pokemons = db.relationship('PokemonUsuario', backref='tipo', lazy=True)


class PokemonUsuario(db.Model):
    __tablename__ = 'pokemon_usuario'

    id = db.Column('id_pokemon_usuario', db.Integer, primary_key=True)
    id_usuario = db.Column(db.Integer, db.ForeignKey('usuario.id_usuario'), nullable=False)
    id_tipo_pokemon = db.Column(db.Integer, db.ForeignKey('tipo_pokemon.id_tipo_pokemon'), nullable=False)
    codigo = db.Column(db.String, nullable=False)
    imagem_url = db.Column(db.String)
    nome = db.Column(db.String, nullable=False)
    grupo_batalha = db.Column(db.Boolean, default=False)
    favorito = db.Column(db.Boolean, default=False)
