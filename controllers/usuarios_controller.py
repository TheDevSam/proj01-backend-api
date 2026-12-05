from flask import Blueprint, current_app, request, url_for
from mysql.connector import Error as MySQLError, IntegrityError
from model.usuario_model import listar_usuarios, buscar_perfil, buscar_usuarios, criar_usuario
from controllers.schemas import CadastroUsuario, TermoRota, UsernameRota
from controllers.validacao import validar_entrada

usuarios_bp = Blueprint("usuarios", __name__)


@usuarios_bp.route("/api/usuarios", methods=["POST"])
def cadastrar_usuario():
    dados = request.get_json(silent=True)
    entrada, erro_entrada = validar_entrada(
        CadastroUsuario,
        dados,
        "Envie um JSON válido.",
        {
            "nome": "Nome é obrigatório e deve ter até 100 caracteres.",
            "username": "Username é obrigatório e deve ter até 50 caracteres.",
            "senha": "A senha deve ter entre 8 e 256 caracteres.",
            "bio": "A bio deve ter até 255 caracteres.",
        },
    )
    if erro_entrada:
        return erro_entrada
    try:
        usuario_id = criar_usuario(entrada.nome, entrada.username, entrada.bio, entrada.senha)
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
    return {
        "mensagem": "Usuário cadastrado.",
        "id": usuario_id,
    }, 201, {"Location": url_for("usuarios.obter_perfil", username=entrada.username)}


@usuarios_bp.route("/api/usuarios")
def obter_usuarios():
    termo = request.args.get("termo")
    if termo is None:
        return {"usuarios": listar_usuarios()}

    entrada, erro_entrada = validar_entrada(
        TermoRota, {"termo": termo}, "O termo de busca deve ter entre 1 e 100 caracteres."
    )
    if erro_entrada:
        return erro_entrada

    return {"usuarios": buscar_usuarios(entrada.termo)}


@usuarios_bp.route("/api/usuarios/<string:username>")
def obter_perfil(username):
    entrada, erro_entrada = validar_entrada(
        UsernameRota, {"username": username}, "Username inválido."
    )
    if erro_entrada:
        return erro_entrada

    perfil = buscar_perfil(entrada.username)

    if perfil is None:
        return {"erro": "Usuário não encontrado."}, 404

    return perfil
