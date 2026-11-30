import os
from flask import Flask, render_template, request
from database import inicializar_banco
from controllers.posts_controller import posts_bp
from controllers.usuarios_controller import usuarios_bp
from controllers.sessoes_controller import sessoes_bp

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
if not app.config["SECRET_KEY"]:
    raise RuntimeError("Defina a variável de ambiente SECRET_KEY antes de iniciar a aplicação.")

inicializar_banco(app)
app.register_blueprint(posts_bp)
app.register_blueprint(usuarios_bp)
app.register_blueprint(sessoes_bp)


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


@app.route("/api/status")
def status_api():
    return {"mensagem": "API funcionando", "ativo": True}
