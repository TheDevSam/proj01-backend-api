from flask import Blueprint, current_app, request
from mysql.connector import Error as MySQLError
from auth import criar_token
from model.usuario_model import autenticar_usuario
from controllers.schemas import LoginUsuario
from controllers.validacao import validar_entrada
from rate_limit import limiter

sessoes_bp = Blueprint("sessoes", __name__)


@sessoes_bp.route("/api/sessoes", methods=["POST"])
@limiter.limit(
    "5 per minute; 20 per hour",
    error_message="Muitas tentativas de login. Aguarde antes de tentar novamente.",
)
def criar_sessao():
    dados = request.get_json(silent=True)
    entrada, erro_entrada = validar_entrada(
        LoginUsuario,
        dados,
        "Envie um JSON válido com username e senha.",
        {
            "username": "Username e senha são obrigatórios.",
            "senha": "Username e senha são obrigatórios.",
        },
    )
    if erro_entrada:
        return erro_entrada
    try:
        usuario = autenticar_usuario(entrada.username, entrada.senha)
    except MySQLError as erro:
        current_app.logger.exception("Falha ao autenticar usuário no MySQL")
        if getattr(erro, "errno", None) == 1054:
            return {"erro": "A coluna senha_hash não existe. Execute migracao_projeto2.sql e reinicie o Flask."}, 500
        return {"erro": "Não foi possível consultar o MySQL. Confira a conexão e o log do Flask."}, 500
    except KeyError:
        current_app.logger.exception("Credenciais do MySQL não configuradas")
        return {"erro": "Defina DB_USER e DB_PASSWORD no terminal antes de iniciar o Flask."}, 500
    if usuario is None:
        return {"erro": "Username ou senha incorretos."}, 401
    return {"token": criar_token(usuario["id"]), "tipo": "Bearer", "usuario": usuario}
