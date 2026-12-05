from flask import Blueprint, current_app, request, url_for
from mysql.connector import Error as MySQLError
from auth import requer_login
from model.post_model import listar_posts, buscar_post, buscar_posts, criar_post
from controllers.schemas import NovaPublicacao, PaginaBusca, TermoRota
from controllers.validacao import validar_entrada

posts_bp = Blueprint("posts", __name__)


@posts_bp.route("/api/posts", methods=["POST"])
@requer_login
def publicar_post():
    dados = request.get_json(silent=True)
    entrada, erro_entrada = validar_entrada(
        NovaPublicacao,
        dados,
        "Envie um JSON válido com o campo conteudo.",
        {"conteudo": "O conteúdo deve ter entre 1 e 280 caracteres."},
    )
    if erro_entrada:
        return erro_entrada
    try:
        post_id = criar_post(request.usuario_id, entrada.conteudo)
    except MySQLError:
        current_app.logger.exception("Falha ao salvar publicação no MySQL")
        return {"erro": "Não foi possível salvar a publicação no MySQL. Confira a conexão e o log do Flask."}, 500
    except KeyError:
        current_app.logger.exception("Credenciais do MySQL não configuradas")
        return {"erro": "Defina DB_USER e DB_PASSWORD no terminal antes de iniciar o Flask."}, 500
    return {
        "mensagem": "Publicação criada.",
        "id": post_id,
    }, 201, {"Location": url_for("posts.obter_post", post_id=post_id)}


@posts_bp.route("/api/posts", methods=["GET"])
def obter_posts():
    termo = request.args.get("termo")
    if termo is None:
        return {"posts": listar_posts()}

    entrada_termo, erro_termo = validar_entrada(
        TermoRota,
        {"termo": termo},
        "O termo de busca deve ter entre 1 e 100 caracteres.",
    )
    if erro_termo:
        return erro_termo

    entrada_pagina, erro_pagina = validar_entrada(
        PaginaBusca,
        {"pagina": request.args.get("pagina", "1")},
        "A página deve ser um número inteiro.",
        {
            ("pagina", "int_parsing"): "A página deve ser um número inteiro.",
            ("pagina", "greater_than_equal"): "A página deve ser maior ou igual a 1.",
        },
    )
    if erro_pagina:
        return erro_pagina

    pagina = entrada_pagina.pagina
    limite = 10
    offset = (pagina - 1) * limite
    resultados = buscar_posts(entrada_termo.termo, limite + 1, offset)
    tem_proxima = len(resultados) > limite

    return {
        "termo_pesquisado": entrada_termo.termo,
        "pagina": pagina,
        "limite": limite,
        "offset": offset,
        "posts": resultados[:limite],
        "tem_anterior": pagina > 1,
        "tem_proxima": tem_proxima,
    }


@posts_bp.route("/api/posts/<int:post_id>", methods=["GET"])
def obter_post(post_id):
    post = buscar_post(post_id)
    if post is None:
        return {"erro": "Publicação não encontrada."}, 404
    return {"post": post}
