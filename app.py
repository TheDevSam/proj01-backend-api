import os
from secrets import token_urlsafe
from flask import Flask, g, render_template, request
from werkzeug.exceptions import HTTPException
from database import inicializar_banco
from rate_limit import limiter
from controllers.posts_controller import posts_bp
from controllers.usuarios_controller import usuarios_bp
from controllers.sessoes_controller import sessoes_bp

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
if not app.config["SECRET_KEY"]:
    raise RuntimeError("Defina a variável de ambiente SECRET_KEY antes de iniciar a aplicação.")
app.config["MAX_CONTENT_LENGTH"] = 64 * 1024

limiter.init_app(app)
inicializar_banco(app)
app.register_blueprint(posts_bp)
app.register_blueprint(usuarios_bp)
app.register_blueprint(sessoes_bp)


@app.before_request
def preparar_nonce_csp():
    g.csp_nonce = token_urlsafe(16)


@app.after_request
def adicionar_cabecalhos_seguranca(resposta):
    nonce = g.csp_nonce
    resposta.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        f"script-src 'self' 'nonce-{nonce}'; "
        "object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'"
    )
    resposta.headers["X-Content-Type-Options"] = "nosniff"
    resposta.headers["X-Frame-Options"] = "DENY"
    resposta.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resposta.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if request.path.startswith("/api/"):
        resposta.headers["Cache-Control"] = "no-store"
    return resposta


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/login")
def pagina_login():
    return render_template("login.html")


@app.route("/cadastro")
def pagina_cadastro():
    return render_template("cadastro.html")


@app.errorhandler(500)
def erro_interno(erro):
    if request.path.startswith("/api/"):
        return {"erro": "Erro interno. Confira a conexão com o MySQL e se a migração do Projeto 2 foi executada."}, 500
    return erro


@app.errorhandler(413)
def requisicao_muito_grande(erro):
    if request.path.startswith("/api/"):
        return {"erro": "O corpo da requisição ultrapassa o limite de 64 KB."}, 413
    return erro


@app.errorhandler(HTTPException)
def erro_http_api(erro):
    if not request.path.startswith("/api/"):
        return erro

    resposta = erro.get_response()
    resposta.set_data(app.json.dumps({"erro": erro.description}))
    resposta.content_type = "application/json"
    return resposta


@app.route("/api/status")
def status_api():
    return {"mensagem": "API funcionando", "ativo": True}
