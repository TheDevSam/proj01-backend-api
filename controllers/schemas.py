from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


TextoObrigatorio = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, strict=True),
]


class SchemaEntrada(BaseModel):
    model_config = ConfigDict(extra="ignore")


class CadastroUsuario(SchemaEntrada):
    nome: Annotated[TextoObrigatorio, StringConstraints(max_length=100)]
    username: Annotated[TextoObrigatorio, StringConstraints(max_length=50)]
    senha: Annotated[str, StringConstraints(min_length=8, max_length=256, strict=True)]
    bio: Annotated[str, StringConstraints(max_length=255, strict=True)] | None = None


class LoginUsuario(SchemaEntrada):
    username: Annotated[TextoObrigatorio, StringConstraints(max_length=50)]
    senha: Annotated[str, StringConstraints(min_length=1, strict=True)]


class NovaPublicacao(SchemaEntrada):
    conteudo: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=280, strict=True),
    ]


class PaginaBusca(SchemaEntrada):
    pagina: int = Field(default=1, ge=1)


class UsernameRota(SchemaEntrada):
    username: Annotated[str, StringConstraints(max_length=50, strict=True)]


class TermoRota(SchemaEntrada):
    termo: Annotated[TextoObrigatorio, StringConstraints(max_length=100)]


class TokenAutorizacao(SchemaEntrada):
    esquema: Literal["bearer"]
    token: Annotated[str, StringConstraints(min_length=1, strict=True)]
