from functools import wraps
import hashlib
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from flask import current_app, request
from controllers.schemas import TokenAutorizacao
from controllers.validacao import validar_entrada


def _serializer():
    return URLSafeTimedSerializer(
        current_app.config["SECRET_KEY"],
        salt="autenticacao-api",
        signer_kwargs={"digest_method": hashlib.sha256},
    )


def criar_token(usuario_id):
    return _serializer().dumps({"usuario_id": usuario_id})


def requer_login(funcao):
    @wraps(funcao)
    def decorada(*args, **kwargs):
        cabecalho = request.headers.get("Authorization", "")
        esquema, _, token = cabecalho.partition(" ")
        entrada, erro_entrada = validar_entrada(
            TokenAutorizacao,
            {"esquema": esquema.lower(), "token": token},
            "Faça login para realizar esta ação.",
            status=401,
        )
        if erro_entrada:
            return erro_entrada
        try:
            dados = _serializer().loads(entrada.token, max_age=3600)
        except SignatureExpired:
            return {"erro": "Sessão expirada. Faça login novamente."}, 401
        except BadSignature:
            return {"erro": "Token inválido."}, 401
        request.usuario_id = dados["usuario_id"]
        return funcao(*args, **kwargs)
    return decorada
