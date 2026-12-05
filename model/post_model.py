from database import conectar


def criar_post(usuario_id, conteudo):
    conexao = conectar()
    cursor = conexao.cursor()
    try:
        cursor.execute(
            "INSERT INTO posts (usuario_id, conteudo) VALUES (%s, %s)",
            (usuario_id, conteudo),
        )
        conexao.commit()
        return cursor.lastrowid
    finally:
        cursor.close()


def buscar_post(post_id):
    conexao = conectar()
    cursor = conexao.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT posts.id, posts.conteudo, posts.criado_em,
                   usuarios.id AS usuario_id, usuarios.nome, usuarios.username
            FROM posts
            INNER JOIN usuarios ON posts.usuario_id = usuarios.id
            WHERE posts.id = %s
        """, (post_id,))
        post = cursor.fetchone()
        if post is not None:
            post["criado_em"] = post["criado_em"].isoformat()
        return post
    finally:
        cursor.close()


def listar_posts():
    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT posts.id, posts.conteudo, posts.criado_em,
                   usuarios.nome, usuarios.username
            FROM posts
            INNER JOIN usuarios ON posts.usuario_id = usuarios.id
            ORDER BY posts.criado_em DESC, posts.id DESC
        """)

        posts = cursor.fetchall()

        for post in posts:
            post["criado_em"] = post["criado_em"].isoformat()

        return posts
    finally:
        if cursor is not None:
            cursor.close()


def buscar_posts(termo, limite, offset):
    conexao = None
    cursor = None

    try:
        conexao = conectar()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute("""
            SELECT posts.id, posts.conteudo, posts.criado_em,
                   usuarios.nome, usuarios.username
            FROM posts
            INNER JOIN usuarios ON posts.usuario_id = usuarios.id
            WHERE posts.conteudo LIKE %s
            ORDER BY posts.criado_em DESC, posts.id DESC
            LIMIT %s OFFSET %s
        """, (f"%{termo}%", limite, offset))

        posts = cursor.fetchall()

        for post in posts:
            post["criado_em"] = post["criado_em"].isoformat()

        return posts
    finally:
        if cursor is not None:
            cursor.close()
