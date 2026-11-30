from flask import Blueprint, current_app, request
from mysql.connector import Error as MySQLError
from auth import requer_login
from model.post_model import listar_posts, buscar_posts, criar_post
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
    return {"mensagem": "Publicação criada.", "id": post_id}, 201

@posts_bp.route("/api/posts/busca/<string:termo>")
def busca_post(termo):
    entrada_termo, erro_termo = validar_entrada(
        TermoRota, {"termo": termo}, "O termo de busca é inválido."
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
    posts = resultados[:limite]

    return {
        "termo_pesquisado": entrada_termo.termo,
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
