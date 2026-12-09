import os, secrets
from flask import Blueprint, jsonify, request, abort
from werkzeug.security import check_password_hash, generate_password_hash
from itsdangerous import URLSafeTimedSerializer, BadData
from conectar.funcaoConectar import conectar

TabelaAdvogadosAssociados = Blueprint("tabelaadvogadosassociados", __name__)
assinador = URLSafeTimedSerializer(os.environ.get("SECRET_KEY") or secrets.token_hex(32), salt="advogado")


def consultar(sql, params=()):
    conn = conectar()
    cur = conn.cursor(dictionary=True)
    cur.execute(sql, params)
    linhas = cur.fetchall()
    conn.close()
    return linhas


def exigir_advogado():
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    try:
        assinador.loads(token, max_age=3600)
    except BadData:
        abort(401, description="Sessão expirada. Entre novamente.")


# Lista pública: sem senha e sem CPF
@TabelaAdvogadosAssociados.route("/tabelaadvogadosassociados")
def listar():
    return jsonify(consultar("SELECT idAdvogadosAssociados, NomeAdvogadosAssociados, "
                             "RegistroAdvogadosAssociados FROM TabelaAdvogadosAssociados"))


@TabelaAdvogadosAssociados.route("/login-advogado", methods=["POST"])
def login_advogado():
    d = request.get_json(silent=True) or {}
    linhas = consultar("SELECT * FROM TabelaAdvogadosAssociados "
                       "WHERE REPLACE(REPLACE(CPF_AdvogadosAssociados, '.', ''), '-', '') = %s",
                       (d.get("cpf", ""),))
    a = linhas[0] if linhas else None
    if not a or not check_password_hash(a["SenhaAdvogadosAssociados"], d.get("senha", "")):
        abort(401, description="CPF ou senha inválidos")
    return jsonify({"token": assinador.dumps(a["idAdvogadosAssociados"]),
                    "nome": a["NomeAdvogadosAssociados"],
                    "registro": a["RegistroAdvogadosAssociados"],
                    "contato": a["ContatoAdvogadosAssociados"]})


@TabelaAdvogadosAssociados.route("/advogado/solicitacoes")
def listar_solicitacoes():
    exigir_advogado()
    linhas = consultar("SELECT idSolicitacao AS id, protocolo, nome, email, telefone, area, urgencia, "
                       "mensagem, status, criadoEm FROM TabelaSolicitacao ORDER BY criadoEm DESC")
    for s in linhas:
        s["data"] = s.pop("criadoEm").strftime("%d/%m/%Y %H:%M")
    return jsonify(linhas)


@TabelaAdvogadosAssociados.route("/advogado/solicitacoes/<int:id>", methods=["PATCH"])
def mudar_status(id):
    exigir_advogado()
    status = (request.get_json(silent=True) or {}).get("status")
    if status not in ("nova", "em andamento", "concluída"):
        abort(400, description="Status inválido")
    conn = conectar()
    cur = conn.cursor()
    cur.execute("UPDATE TabelaSolicitacao SET status = %s WHERE idSolicitacao = %s", (status, id))
    conn.commit()
    conn.close()
    return ("", 204)

CODIGO_ESCRITORIO = "troque-este-codigo"


# faz as mensagens de login e sessão chegarem à página
@TabelaAdvogadosAssociados.errorhandler(401)
def nao_autorizado(e):
    return jsonify(description=e.description), 401


@TabelaAdvogadosAssociados.route("/cadastro-advogado", methods=["POST"])
def cadastrar_advogado():
    d = request.get_json(silent=True) or {}
    campos = ("nome", "senha", "cpf", "contato", "registro", "area", "codigo")
    if not all(str(d.get(c, "")).strip() for c in campos):
        return jsonify(erro="Preencha todos os campos"), 400
    if d["codigo"] != CODIGO_ESCRITORIO:
        return jsonify(erro="Código do escritório inválido"), 403
    if len(d["senha"]) < 6:
        return jsonify(erro="A senha deve ter pelo menos 6 caracteres"), 400

    cpf = d["cpf"].replace(".", "").replace("-", "")
    if consultar("SELECT idAdvogadosAssociados FROM TabelaAdvogadosAssociados "
                 "WHERE REPLACE(REPLACE(CPF_AdvogadosAssociados, '.', ''), '-', '') = %s", (cpf,)):
        return jsonify(erro="CPF já cadastrado"), 409

    conn = conectar()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO TabelaAdvogadosAssociados (NomeAdvogadosAssociados, SenhaAdvogadosAssociados, "
        "CPF_AdvogadosAssociados, ContatoAdvogadosAssociados, DadosJuridicosAdvogadosAssociados, "
        "RegistroAdvogadosAssociados) VALUES (%s, %s, %s, %s, %s, %s)",
        (d["nome"], generate_password_hash(d["senha"]), d["cpf"], d["contato"], d["area"], d["registro"]))
    conn.commit()
    conn.close()
    return jsonify(ok=True), 201