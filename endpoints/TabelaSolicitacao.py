from flask import Blueprint, jsonify, request, abort
from conectar.funcaoConectar import conectar

TabelaSolicitacao = Blueprint("tabelasolicitacao", __name__)

@TabelaSolicitacao.route("/solicitacoes", methods=["POST"])
def criar_solicitacao():
    d = request.get_json(silent=True) or {}
    obrig = {"protocolo", "nome", "email", "telefone", "area", "mensagem"}
    if not obrig <= d.keys():
        abort(400, description="Campos obrigatórios: " + ", ".join(sorted(obrig)))
    conn = conectar(); cur = conn.cursor()
    cur.execute(
        "INSERT INTO TabelaSolicitacao (protocolo, nome, email, telefone, area, urgencia, mensagem) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s)",
        (d["protocolo"], d["nome"], d["email"], d["telefone"], d["area"], d.get("urgencia", "Normal"), d["mensagem"]))
    conn.commit(); novo = cur.lastrowid; conn.close()
    return jsonify({"idSolicitacao": novo, "protocolo": d["protocolo"]}), 201