from flask import Flask, request, jsonify
import data
import sqlite3

app = Flask(__name__)

@app.route("/debug_tudo", methods=["GET"])
def ver_tudo_com_diarios():
    conn = sqlite3.connect(data.DB_NAME)
    cursor = conn.cursor()

    # pega colunas da tabela users
    cursor.execute("PRAGMA table_info(users)")
    colunas_users = [info[1] for info in cursor.fetchall()]

    # pega todos os usuários
    cursor.execute("SELECT * FROM users")
    usuarios = cursor.fetchall()

    # pega todos os diários
    cursor.execute("SELECT username, texto FROM diarios")
    diarios = cursor.fetchall()

    conn.close()

    resultado = []
    for u in usuarios:
        user_dict = dict(zip(colunas_users, u))
        user_dict["diarios"] = [d[1] for d in diarios if d[0] == user_dict["name"]]
        resultado.append(user_dict)

    return jsonify({"usuarios": resultado})

@app.route("/login", methods=["POST"])
def login():
    dados = request.json or {}
    user = data.find_user(dados.get("name", ""), dados.get("email", ""), dados.get("password", ""))
    if user:
        return jsonify({
            "status": "ok",
            "id": user[0],
            "name": user[1],
            "email": user[2],
            "usar_ia": bool(user[4]) if len(user) > 4 else True
        })
    return jsonify({"status": "erro", "mensagem": "Usuário não encontrado"})

@app.route("/registrar", methods=["POST"])
def registrar():
    dados = request.json or {}
    data.register_user(dados.get("name", ""), dados.get("email", ""), dados.get("password", ""))
    return jsonify({"status": "ok"})

@app.route("/diario", methods=["POST"])
def salvar_diario_route():
    dados = request.json or {}
    data.salvar_diario(dados.get("username", ""), dados.get("texto", ""))
    return jsonify({"status": "ok"})

@app.route("/diario/<username>", methods=["GET"])
def listar_diario(username):
    textos = data.listar_diarios(username)
    return jsonify({"diarios": textos})

@app.route("/config_ia", methods=["POST"])
def salvar_config_ia_route():
    dados = request.json or {}
    data.salvar_config_ia(dados.get("username", ""), dados.get("usar_ia", True))
    return jsonify({"status": "ok"})

@app.route("/config_ia/<username>", methods=["GET"])
def ler_config_ia_route(username):
    usar_ia = data.ler_config_ia(username)
    return jsonify({"usar_ia": usar_ia})

@app.route("/deletar/<username>", methods=["DELETE"])
def deletar_usuario(username):
    sucesso = data.deletar_usuario(username)
    return jsonify({"status": "ok" if sucesso else "erro"})

if __name__ == "__main__":
    data.init_data()
    # acessível publicamente
    app.run(host="0.0.0.0", port=5000, debug=True)
