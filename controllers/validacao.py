from pydantic import BaseModel, ValidationError


def validar_entrada(modelo: type[BaseModel], dados, mensagem_padrao, mensagens=None, status=400):
    try:
        return modelo.model_validate(dados), None
    except ValidationError as erro:
        falha = erro.errors(include_input=False, include_url=False)[0]
        local = falha["loc"]
        mensagem = mensagem_padrao

        if local and mensagens:
            campo = local[0]
            mensagem = mensagens.get((campo, falha["type"]), mensagens.get(campo, mensagem_padrao))

        return None, ({"erro": mensagem}, status)
