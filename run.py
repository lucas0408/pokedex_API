from app import create_app, db
from app.models import Usuario, TipoPokemon, PokemonUsuario

app = create_app()

with app.app_context():
    print("🔄 Criando tabelas do banco de dados...")
    db.create_all()
    print("✅ Tabelas criadas com sucesso!")

    print("🔄 Inserindo tipos de Pokémon...")
    tipos = [
        'Normal', 'Fire', 'Water', 'Electric', 'Grass', 'Ice',
        'Fighting', 'Poison', 'Ground', 'Flying', 'Psychic',
        'Bug', 'Rock', 'Ghost', 'Dragon', 'Dark', 'Steel', 'Fairy'
    ]
    contador = 0
    for tipo in tipos:
        if not TipoPokemon.query.filter_by(descricao=tipo).first():
            novo_tipo = TipoPokemon(descricao=tipo)
            db.session.add(novo_tipo)
            contador += 1
    db.session.commit()
    print(f"✅ {contador} tipos de Pokémon inseridos!")

    admin_login = "admin"
    admin_email = "admin@pokemonapp.com"
    admin_password = "admin123"  

    admin_user = Usuario.query.filter(
        (Usuario.login == admin_login) | (Usuario.email == admin_email)
    ).first()

    if not admin_user:
        admin_user = Usuario(
            nome="Administrador",
            login=admin_login,
            email=admin_email,
            senha=admin_password,
            dt_inclusao=db.func.now(),
            role="admin"
        )
        db.session.add(admin_user)
        db.session.commit()
        print(f"✅ Usuário admin criado: login='{admin_login}', senha='{admin_password}'")
    else:
        print("ℹ Usuário admin já existe. Nenhuma ação necessária.")

    print("\n🎮 Banco de dados pronto para uso!")
    print("Execute: python run.py")


if __name__ == '__main__':
    app.run(debug=True)