from functools import wraps
import hashlib
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from flask import current_app, request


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
        if esquema.lower() != "bearer" or not token:
            return {"erro": "Faça login para realizar esta ação."}, 401
        try:
            dados = _serializer().loads(token, max_age=3600)
        except SignatureExpired:
            return {"erro": "Sessão expirada. Faça login novamente."}, 401
        except BadSignature:
            return {"erro": "Token inválido."}, 401
        request.usuario_id = dados["usuario_id"]
        return funcao(*args, **kwargs)
    return decorada
