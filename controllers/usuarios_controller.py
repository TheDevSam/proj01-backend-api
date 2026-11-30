from flask import Blueprint, current_app, request
from mysql.connector import Error as MySQLError, IntegrityError
from model.usuario_model import listar_usuarios, buscar_perfil, buscar_usuarios, criar_usuario

usuarios_bp = Blueprint("usuarios", __name__)


@usuarios_bp.route("/api/usuarios", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return {"erro": "Envie um JSON válido."}, 400
    nome = dados.get("nome")
    username = dados.get("username")
    senha = dados.get("senha")
    bio = dados.get("bio")
    if not isinstance(nome, str) or not nome.strip() or len(nome.strip()) > 100:
        return {"erro": "Nome é obrigatório e deve ter até 100 caracteres."}, 400
    if not isinstance(username, str) or not username.strip() or len(username.strip()) > 50:
        return {"erro": "Username é obrigatório e deve ter até 50 caracteres."}, 400
    if not isinstance(senha, str) or len(senha) < 8 or len(senha) > 256:
        return {"erro": "A senha deve ter entre 8 e 256 caracteres."}, 400
    if bio is not None and (not isinstance(bio, str) or len(bio) > 255):
        return {"erro": "A bio deve ter até 255 caracteres."}, 400
    try:
        usuario_id = criar_usuario(nome.strip(), username.strip(), bio, senha)
    except IntegrityError:
        return {"erro": "Esse username já está em uso."}, 409
    except MySQLError as erro:
        current_app.logger.exception("Falha ao cadastrar usuário no MySQL")
        if getattr(erro, "errno", None) == 1054:
            return {"erro": "A coluna senha_hash não existe. Execute migracao_projeto2.sql e reinicie o Flask."}, 500
        return {"erro": "Não foi possível salvar a conta no MySQL. Confira a conexão e o log do Flask."}, 500
    except KeyError:
        current_app.logger.exception("Credenciais do MySQL não configuradas")
        return {"erro": "Defina DB_USER e DB_PASSWORD no terminal antes de iniciar o Flask."}, 500
    return {"mensagem": "Usuário cadastrado.", "id": usuario_id}, 201


@usuarios_bp.route("/api/usuarios")
def obter_usuarios():
    return {"usuarios": listar_usuarios()}


@usuarios_bp.route("/api/usuarios/<string:username>")
def obter_perfil(username):
    perfil = buscar_perfil(username)

    if perfil is None:
        return {"erro": "Usuário não encontrado."}, 404

    return perfil

@usuarios_bp.route("/api/usuarios/busca/<string:termo>")
def pesquisar_usuarios(termo):
    usuarios = buscar_usuarios(termo)
    return {"usuarios": usuarios}
