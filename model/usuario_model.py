from database import conectar
import hashlib
import hmac
import secrets


def gerar_hash_senha(senha):
    sal = secrets.token_hex(16)
    derivada = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), sal.encode("ascii"), 600_000)
    return f"pbkdf2_sha256$600000${sal}${derivada.hex()}"


def verificar_senha(senha, senha_hash):
    try:
        algoritmo, iteracoes, sal, hash_armazenado = senha_hash.split("$")
        if algoritmo != "pbkdf2_sha256":
            return False
        derivada = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), sal.encode("ascii"), int(iteracoes))
        return hmac.compare_digest(derivada.hex(), hash_armazenado)
    except (AttributeError, ValueError):
        return False


def criar_usuario(nome, username, bio, senha):
    conexao = conectar()
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO usuarios (nome, username, bio, senha_hash) VALUES (%s, %s, %s, %s)",
            (nome, username, bio, gerar_hash_senha(senha)),
        )
        conexao.commit()
        return cursor.lastrowid
    finally:
        cursor.close()


def autenticar_usuario(username, senha):
    conexao = conectar()
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, nome, username, senha_hash FROM usuarios WHERE username = %s", (username,))
        usuario = cursor.fetchone()
        if usuario is None or not verificar_senha(senha, usuario["senha_hash"]):
            return None
        return {"id": usuario["id"], "nome": usuario["nome"], "username": usuario["username"]}
    finally:
        cursor.close()


def listar_usuarios():
    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, nome, username
            FROM usuarios
            ORDER BY nome, id
        """)
        return cursor.fetchall()
    finally:
        if cursor is not None:
            cursor.close()


def buscar_perfil(username):
    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, nome, username, bio
            FROM usuarios
            WHERE username = %s
        """, (username,))

        usuario = cursor.fetchone()

        if usuario is None:
            return None

        cursor.execute("""
            SELECT id, conteudo, criado_em
            FROM posts
            WHERE usuario_id = %s
            ORDER BY criado_em DESC, id DESC
        """, (usuario["id"],))

        posts = cursor.fetchall()

        for post in posts:
            post["criado_em"] = post["criado_em"].isoformat()

        return {"usuario": usuario, "posts": posts}
    finally:
        if cursor is not None:
            cursor.close()


def buscar_usuarios(termo):
    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT id, nome, username
            FROM usuarios
            WHERE nome LIKE %s OR username LIKE %s
            ORDER BY nome, id
        """, (f"%{termo}%", f"%{termo}%"))

        return cursor.fetchall()
    finally:
        if cursor is not None:
            cursor.close()
