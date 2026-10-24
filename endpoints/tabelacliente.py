from flask import Blueprint, jsonify, request, abort
from werkzeug.security import generate_password_hash, check_password_hash   # NOVO (topo)
import mysql.connector                                                       # NOVO (topo)

from conectar.funcaoConectar import conectar

TabelaCliente = Blueprint("tabelacliente", __name__)

CAMPOS = {"NomeCliente", "SenhaCliente", "CPF_Cliente",
          "EnderecoClientes", "ContatoCliente", "DadosJuridicosClientes"}


# ---------- GET: lista SEM senha e SEM CPF ----------
@TabelaCliente.route("/tabelacliente", methods=["GET"])
def listar_Cadastros():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT idCliente, NomeCliente, ContatoCliente FROM TabelaCliente")
    dados = [{"idCliente": r[0], "NomeCliente": r[1], "ContatoCliente": r[2]}
             for r in cursor.fetchall()]
    conn.close()
    return jsonify(dados)


# ---------- POST: cria cliente com senha em hash ----------
@TabelaCliente.route("/tabelacliente", methods=["POST"])
def criar_usuario():
    dados = request.get_json(silent=True)
    if not dados:
        abort(400, description="JSON inválido ou ausente")
    if not CAMPOS.issubset(dados.keys()):
        abort(400, description=f"Campos obrigatórios: {', '.join(sorted(CAMPOS))}")

    senha_hash = generate_password_hash(dados["SenhaCliente"])      # <- trecho do passo 4

    conn = conectar()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO TabelaCliente (NomeCliente, SenhaCliente, CPF_Cliente, "
            "EnderecoClientes, ContatoCliente, DadosJuridicosClientes) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (dados["NomeCliente"], senha_hash, dados["CPF_Cliente"],
             dados["EnderecoClientes"], dados["ContatoCliente"], dados["DadosJuridicosClientes"])
        )
        conn.commit()
    except mysql.connector.IntegrityError:                           # <- trecho do passo 4
        conn.close()
        abort(409, description="CPF já cadastrado")
    novo_id = cursor.lastrowid
    conn.close()

    resposta = jsonify({"idCliente": novo_id})                       # sem devolver a senha
    resposta.status_code = 201
    resposta.headers["Location"] = f"/tabelacliente/{novo_id}"
    return resposta


# ---------- PUT/PATCH ----------
@TabelaCliente.route("/tabelacliente/<int:idCliente>", methods=["PUT", "PATCH"])
def atualizar_usuario(idCliente):
    dados = request.get_json(silent=True)
    if not dados:
        abort(400, description="JSON inválido ou ausente")
    if request.method == "PUT" and not CAMPOS.issubset(dados.keys()):
        abort(400, description=f"PUT requer todos os campos: {', '.join(sorted(CAMPOS))}")

    set_clauses, valores = [], []
    for campo in CAMPOS & dados.keys():
        set_clauses.append(f"{campo} = %s")
        valores.append(generate_password_hash(dados[campo]) if campo == "SenhaCliente" else dados[campo])
    if not set_clauses:
        abort(400, description="Nenhum campo válido para atualizar")
    valores.append(idCliente)

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE TabelaCliente SET {', '.join(set_clauses)} WHERE idCliente = %s", tuple(valores))
    conn.commit()
    afetadas = cursor.rowcount
    conn.close()
    if afetadas == 0:
        abort(404, description="Usuário não encontrado")
    return ("", 204)


# ---------- DELETE ----------
@TabelaCliente.route("/tabelacliente/<int:idCliente>", methods=["DELETE"])
def deletar_usuario(idCliente):
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM TabelaCliente WHERE idCliente = %s", (idCliente,))
    conn.commit()
    afetadas = cursor.rowcount
    conn.close()
    if afetadas == 0:
        abort(404, description="Usuário não encontrado")
    return ("", 204)


# ---------- LOGIN (novo, no FINAL do arquivo) ----------
@TabelaCliente.route("/login", methods=["POST"])
def login():
    d = request.get_json(silent=True) or {}
    if not {"cpf", "senha"} <= d.keys():
        abort(400, description="Informe CPF e senha")
    conn = conectar()
    cur = conn.cursor()
    cur.execute("SELECT idCliente, NomeCliente, ContatoCliente, SenhaCliente "
                "FROM TabelaCliente WHERE CPF_Cliente = %s", (d["cpf"],))
    row = cur.fetchone()
    conn.close()
    if not row or not check_password_hash(row[3], d["senha"]):
        abort(401, description="CPF ou senha inválidos")
    return jsonify({"idCliente": row[0], "NomeCliente": row[1], "ContatoCliente": row[2]})