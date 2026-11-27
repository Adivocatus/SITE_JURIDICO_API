from flask import Flask
from flask_cors import CORS

app = Flask(__name__)

CORS(app)

from conectar.funcaoConectar import conectar

from endpoints.TabelaAdministrador import TabelaAdministrador
from endpoints.TabelaAdvogadosAssociados import TabelaAdvogadosAssociados
from endpoints.TabelaCliente import TabelaCliente
from endpoints.TabelaSolicitacao import TabelaSolicitacao

app = Flask(__name__)

app.register_blueprint(TabelaAdministrador)
app.register_blueprint(TabelaAdvogadosAssociados)
app.register_blueprint(TabelaSolicitacao)
app.register_blueprint(TabelaCliente)

if __name__ == "__main__":
    app.run(debug=True)