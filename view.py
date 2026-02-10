from flask import Flask, jsonify, request, flash, redirect, url_for
from pyexpat.errors import messages

from main import app, con
from funcao import verifica_senha,criptografa

@app.route('/livro', methods=['GET'])
def livro():
    try:
        cur = con.cursor()
        cur.execute("select id_livros, nome, autor, ano_publicacao FROM livros")
        livros = cur.fetchall()
        livros_list = []
        for livros in livros:
            livros_list.append({
                'id_livros':livros[0],
                'nome':livros[1],
                'autor':livros[2],
                'ano_publicacao':livros[3]
            })
        return jsonify(mensagem='lista de livros', livros=livros_list)

    except Exception as e:
        return jsonify(mensagem=f"Erro ao consultar banco de dados: {e}"), 500
    finally:
        cur.close()


@app.route('/criar_livros', methods=['POST'])
def criar_livro():
    data = request.get_json()

    nome = data.get('nome')
    autor = data.get('autor')
    ano_publicacao = data.get('ano_publicacao')

    try:
        cur = con.cursor()
        cur.execute("select 1 from livros where nome = ?", (nome,))
        if cur.fetchone():
            return jsonify({"error": "Livro já cadastrado"}), 400
        cur.execute("""INSERT INTO livros (nome, autor, ano_publicacao)
                   VALUES (?, ?, ?)""", (nome, autor, ano_publicacao))
        con.commit()
        return jsonify({
            'message': "Livro cadastrado com sucesso",
            'livros': {
                'nome': nome,
                'autor':autor,
                'ano_publicacao': ano_publicacao
                }
                }),201
    except Exception as e:
        return jsonify(mensagem=f"Erro ao cadastrar livro: {e}"), 500
    finally:
        cur.close()

@app.route('/editar_livro/<int:id>', methods=['PUT'])
def editar_livro(id):
    cur = con.cursor()
    cur.execute("""SELECT ID_LIVROS, NOME, AUTOR, ANO_PUBLICACAO 
                         FROM LIVROS 
                        WHERE ID_LIVROS = ?""", (id,))
    tem_livro = cur.fetchone()
    if not tem_livro:
            cur.close()
            return jsonify({"error": "Livro não encontrado"}), 404

    data = request.get_json()
    nome = data.get('nome')
    autor = data.get('autor')
    ano_publicacao = data.get('ano_publicacao')

    cur.execute("""UPDATE LIVROS SET NOME = ?, AUTOR = ?, ANO_PUBLICACAO = ?
                    WHERE ID_LIVROS = ?""", (nome, autor, ano_publicacao, id))
    con.commit()
    cur.close()

    return jsonify({"message": "Livro atualizado com sucesso",
                        'livro':
                            {
                            'id_livros': id,
                            'nome': nome,
                            'autor': autor,
                            'ano_publicacao': ano_publicacao
                             }
                        })


@app.route ('/deletar_livro/<int:id>', methods=['DELETE'])
def deletar_livro(id):
        cur = con.cursor()
        cur.execute("SELECT 1 FROM livros WHERE id_livros = ?", (id,))
        if not cur.fetchone():
            return jsonify({"error": "Livro não encontrado"}), 404
        cur.execute("DELETE FROM livros WHERE id_livros = ?", (id,))
        con.commit()
        return jsonify({"message": "Livro deletado com sucesso"})


@app.route('/usuarios', methods=['GET'])
def usuarios():
    try:
        cur = con.cursor()
        cur.execute("select id_usuarios, nome, usuario, senha FROM usuarios")
        usuarios = cur.fetchall()

        lista_usuarios = []

        for usuarios in usuarios:
            lista_usuarios.append({
                'id_usuarios':usuarios[0],
                'nome':usuarios[1],
                'usuario':usuarios[2],
                'senha':usuarios[3],
                   })
        return jsonify(mensagem='lista de pessoas', abacate=lista_usuarios)
    except Exception as e:
        return jsonify(mensagem=f"Erro ao consultar banco de dados: {e}"), 500
    finally:
        cur.close()

@app.route('/criar_usuarios', methods=['POST'])
def criar_usuarios():

    data = request.get_json()

    nome = data.get('nome')
    usuario = data.get('usuario')
    senha = data.get('senha')

    try:
        cur = con.cursor()
        cur.execute("select 1 from usuarios where nome = ?", (nome,))
        if cur.fetchone():
            return jsonify({"error": "Usuário já cadastrado"}), 400



        if verifica_senha(senha):
            senha_criptografada = criptografa(senha)
            cur.execute("""INSERT INTO usuarios (nome, usuario, senha)
                   VALUES (?, ?, ?)""", (nome, usuario, senha_criptografada))
            con.commit()
            return jsonify({
                'message': "Usuário cadastrado com sucesso",
                'livros': {
                'nome': nome,
                'usuario':usuario,
                'senha': senha
                }
                    }),201
        else:
            return jsonify(message="Senha Fraca")

    except Exception as e:
        return jsonify(mensagem=f"Erro ao cadastrar usuário: {e}"), 500
    finally:
        cur.close()



@app.route('/deletar_usuarios/<int:id_usuarios>', methods=['DELETE'])
def deletar_usuarios(id_usuarios):
        cursor = con.cursor()
        try:
            cursor.execute('DELETE FROM usuarios WHERE id_usuarios = ?', (id_usuarios,))
            con.commit()
            return jsonify(mesagem="Usuario deletado com sucesso")

        except Exception:
            con.rollback()
            return jsonify(message='Erro ao excluir o usuário.')
        finally:
            cursor.close()


@app.route('/editar_usuarios/<int:id_usuarios>', methods=['PUT'])
def editar_usuarios(id_usuarios):

    try:
        cur = con.cursor()
        cur.execute("""SELECT ID_USUARIOS, NOME FROM USUARIOS 
                            WHERE ID_USUARIOS = ?""", (id_usuarios,))
        tem_usuario = cur.fetchone()
        if not tem_usuario:

                return jsonify({"error": "Usuário não encontrado"}), 404

        data = request.get_json()
        nome = data.get('nome')
        usuario = data.get('usuario')
        senha = data.get('senha')

        cur.execute("""UPDATE USUARIOS SET NOME = ?, USUARIO = ?, SENHA = ?
                        WHERE ID_USUARIOS = ?""", (nome, usuario, senha, id_usuarios))
        con.commit()


        return jsonify({"message": "Usuários atualizado com sucesso",})
    except Exception as e:
        con.rollback()
        return jsonify({"message":f"Erro ao excluir o usuário.{e}"})
    finally:
        cur.close()
