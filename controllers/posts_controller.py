from flask import Blueprint, current_app, request
from mysql.connector import Error as MySQLError
from auth import requer_login
from model.post_model import listar_posts, buscar_posts, criar_post

posts_bp = Blueprint("posts", __name__)


@posts_bp.route("/api/posts", methods=["POST"])
@requer_login
def publicar_post():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return {"erro": "Envie um JSON válido com o campo conteudo."}, 400
    conteudo = dados.get("conteudo")
    if not isinstance(conteudo, str) or not conteudo.strip() or len(conteudo.strip()) > 280:
        return {"erro": "O conteúdo deve ter entre 1 e 280 caracteres."}, 400
    try:
        post_id = criar_post(request.usuario_id, conteudo.strip())
    except MySQLError:
        current_app.logger.exception("Falha ao salvar publicação no MySQL")
        return {"erro": "Não foi possível salvar a publicação no MySQL. Confira a conexão e o log do Flask."}, 500
    except KeyError:
        current_app.logger.exception("Credenciais do MySQL não configuradas")
        return {"erro": "Defina DB_USER e DB_PASSWORD no terminal antes de iniciar o Flask."}, 500
    return {"mensagem": "Publicação criada.", "id": post_id}, 201

@posts_bp.route("/api/posts/busca/<string:termo>")
def busca_post(termo):
    try:
        pagina = int(request.args.get("pagina", "1"))
    except ValueError:
        return {"erro": "A página deve ser um número inteiro."}, 400

    if pagina < 1:
        return {"erro": "A pagina deve ser maior ou igual a 1."}, 400

    limite = 10
    offset = (pagina - 1) * limite
    resultados = buscar_posts(termo, limite + 1, offset)
    tem_proxima = len(resultados) > limite
    posts = resultados[:limite]

    return {
        "termo_pesquisado": termo,
        "pagina": pagina,
        "limite": limite,
        "offset": offset,
        "posts": posts,
        "tem_anterior": pagina > 1,
        "tem_proxima": tem_proxima
    }


@posts_bp.route("/api/posts", methods=["GET"])
def obter_posts():
    posts = listar_posts()
    return {"posts": posts}
