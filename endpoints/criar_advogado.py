from getpass import getpass
from werkzeug.security import generate_password_hash
from conectar.funcaoConectar import conectar

nome = input("Nome: ").strip()
cpf = input("CPF: ").strip()
contato = input("Contato: ").strip()
dados = input("Dados jurídicos: ").strip()
registro = input("Registro OAB: ").strip()
senha = generate_password_hash(getpass("Senha: "))

conn = conectar()
conn.cursor().execute(
    "INSERT INTO TabelaAdvogadosAssociados (NomeAdvogadosAssociados, CPF_AdvogadosAssociados, "
    "ContatoAdvogadosAssociados, DadosJuridicosAdvogadosAssociados, RegistroAdvogadosAssociados, "
    "SenhaAdvogadosAssociados) VALUES (%s, %s, %s, %s, %s, %s)",
    (nome, cpf, contato, dados, registro, senha))
conn.commit()
conn.close()
print("Advogado cadastrado.")