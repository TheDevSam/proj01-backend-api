from flask import Blueprint, current_app, request
from mysql.connector import Error as MySQLError
from auth import criar_token
from model.usuario_model import autenticar_usuario

sessoes_bp = Blueprint("sessoes", __name__)


@sessoes_bp.route("/api/sessoes", methods=["POST"])
def criar_sessao():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return {"erro": "Envie um JSON válido com username e senha."}, 400
    username = dados.get("username")
    senha = dados.get("senha")
    if not isinstance(username, str) or not username.strip() or not isinstance(senha, str) or not senha:
        return {"erro": "Username e senha são obrigatórios."}, 400
    try:
        usuario = autenticar_usuario(username.strip(), senha)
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
