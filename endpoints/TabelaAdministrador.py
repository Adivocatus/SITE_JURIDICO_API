from flask import Blueprint, jsonify, request, abort

from conectar.funcaoConectar import conectar

TabelaAdministrador = Blueprint('tabelaadministrador', __name__)

#ROTAS PARA A TABELA TabelaAreaAdminstrador
##ROTA GET,
#alguns erros de escrita!
##############################################
@TabelaAdministrador.route("/tabelaadministrador", methods=["GET"])
def listar_Cadastros():
    conn = conectar()
    #conn.execute("PRAGMA foreign_keys = ON") #ativa as chaves estrangeiras das tabelas (pois, não é ativado por padrão)
    cursor = conn.cursor()
    cursor.execute("SELECT idAdministrador, nomeAdministrador, senhaAdministrador, contatoAdministrador, registroAdministrador FROM TabelaAdministrador") #administrador
    dados = [
        {"idAdministrador": row[0], "nomeAdministrador": row[1], "senhaAdministrador": row[2], "contatoAdministrador": row[3], "registroAdministrador": row[4]} #administrador
        for row in cursor.fetchall()
    ]
    conn.close()
    return jsonify(dados)

##ROTA INSERT
#############################################

@TabelaAdministrador.route("/tabelaadministrador", methods=["POST"])
def criar_usuario():
    dados = request.get_json(silent=True)
    if not dados:
        abort(400, description="JSON inválido ou ausente")

    # Validação de campos obrigatórios
    campos_obrigatorios = {"nomeAdministrador", "senhaAdministrador", "contatoAdministrador", "registroAdministrador"}#adicionar registro ao banco ou corrigir.
    if not campos_obrigatorios.issubset(dados.keys()):
        abort(400, description=f"Campos obrigatórios: {', '.join(campos_obrigatorios)}")

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
    "INSERT INTO tabelaadministrador(nomeAdministrador, senhaAdministrador, contatoAdministrador, registroAdministrador)"
    "VALUES (%s, %s, %s, %s)",
    (dados["NomeAdministrador"], dados["SenhaAdministrador"], dados["ContatoAdministrador"], dados["RegistroAdministrador"])
    )
    conn.commit()
    novo_id = cursor.lastrowid
    conn.close()

    # 201 Created + Location do recurso recém‑criado
    resposta = jsonify({"idAdministrador": novo_id, **dados})
    resposta.status_code = 201
    resposta.headers["Location"] = f"/tabelaadministrador/{novo_id}"
    return resposta

##ROTA UPDATE
#############################################
@TabelaAdministrador.route("/tabelaadministrador/<int:idAdministrador>", methods=["PUT", "PATCH"])
def atualizar_usuario(idAdministrador):
    dados = request.get_json(silent=True)
    if not dados:
        abort(400, description="JSON inválido ou ausente")

    # Para PUT, garanta que todos os campos estejam presentes
    if request.method == "PUT":
        campos_esperados = {"nomeAdministrador", "senhaAdministrador", "contatoAdministrador", "registroAdministrador"}
        if not campos_esperados.issubset(dados.keys()):
            abort(400, description=f"PUT requer todos os campos: {', '.join(campos_esperados)}")

    # Monta dinamicamente o SQL somente com os campos enviados
    campos_validos = {"nomeAdministrador", "senhaAdministrador", "contatoAdministrador", "registroAdministrador"}
    set_clauses = []
    valores = []
    for campo in campos_validos & dados.keys():
        set_clauses.append(f"{campo} = %s")
        valores.append(dados[campo])

    if not set_clauses:
        abort(400, description="Nenhum campo válido para atualizar")

    valores.append(idAdministrador)  # último parâmetro é o WHERE

    conn = conectar()
    cursor = conn.cursor()
    cursor.execute(
        f"UPDATE tabelaadministrador SET {', '.join(set_clauses)} WHERE idAdministrador = %s",
        tuple(valores)
    )
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        abort(404, description="Usuário não encontrado")

    conn.close()
    # 204 = No Content, mas você pode devolver 200 com o JSON atualizado se preferir
    return ("", 204)


##ROTA DELETE
#############################################
@TabelaAdministrador.route("/tabelaadministrador/<int:idAdministrador>", methods=["DELETE"])
def deletar_usuario(idAdministrador):
    conn = conectar()
    cursor = conn.cursor()

    # tenta apagar o registro informado
    cursor.execute("DELETE FROM tabelaadministrador WHERE idAdministrador = %s", (idAdministrador))
    conn.commit()

    # cursor.rowcount informa quantas linhas foram afetadas
    if cursor.rowcount == 0:
        conn.close()
        # nenhum registro com esse ID → devolve 404
        abort(404, description="Usuário não encontrado")

    conn.close()
    # 204 = No Content (padrão para deleções bem‑sucedidas)
    return ("", 204)