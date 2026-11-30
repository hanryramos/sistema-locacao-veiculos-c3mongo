from datetime import datetime
import pandas as pd

from conexion.mongo_queries import MongoQueries
from model.clientes import Cliente
from model.veiculos import Veiculo
from model.locacoes import Locacao


class ControllerLocacao:
    def __init__(self):
        self.mongo = MongoQueries()

    @staticmethod
    def _ler_id(mensagem: str) -> int:
        while True:
            try:
                id_registro = int(input(mensagem).strip())
                if id_registro > 0:
                    return id_registro
            except ValueError:
                pass
            print("Digite um ID inteiro maior que zero.")

    @staticmethod
    def _ler_data(mensagem: str):
        while True:
            try:
                return datetime.strptime(input(mensagem).strip(), "%d/%m/%Y").date()
            except ValueError:
                print("Data inválida. Use o formato DD/MM/AAAA.")

    @staticmethod
    def _proximo_id(mongo: MongoQueries) -> int:
        ultimo = mongo.db["locacoes"].find_one(sort=[("id", -1)])
        return (int(ultimo["id"]) + 1) if ultimo and "id" in ultimo else 1

    def _buscar_cliente(self, mongo: MongoQueries, id_cliente: int):
        doc = mongo.db["clientes"].find_one({"id": id_cliente}, {"_id": 0})
        if not doc:
            return None
        return Cliente(int(doc["id"]), doc["nome"], doc["cpf"], doc["telefone"])

    def _buscar_veiculo(self, mongo: MongoQueries, id_veiculo: int):
        doc = mongo.db["veiculos"].find_one({"id": id_veiculo}, {"_id": 0})
        if not doc:
            return None
        return Veiculo(
            int(doc["id"]),
            doc["modelo"],
            doc["placa"],
            int(doc["ano"]),
            float(doc["valor_diaria"]),
        )

    def _buscar_locacao(self, mongo: MongoQueries, id_locacao: int):
        doc = mongo.db["locacoes"].find_one({"id": id_locacao}, {"_id": 0})
        if not doc:
            return None
        cliente = self._buscar_cliente(mongo, int(doc["id_cliente"]))
        veiculo = self._buscar_veiculo(mongo, int(doc["id_veiculo"]))
        if cliente is None or veiculo is None:
            return None
        return Locacao(
            int(doc["id"]),
            doc["data_retirada"],
            doc["data_devolucao"],
            float(doc["valor_total"]),
            cliente,
            veiculo,
        )

    def _listar_clientes(self, mongo: MongoQueries) -> bool:
        docs = list(mongo.db["clientes"].find({}, {"_id": 0}).sort("id", 1))
        if not docs:
            print("Nenhum cliente cadastrado. Cadastre um cliente antes.")
            return False
        df = pd.DataFrame(docs)[["id", "nome", "cpf"]]
        print("\n--- Clientes Disponíveis ---")
        print(df.to_string(index=False))
        return True

    def _listar_veiculos(self, mongo: MongoQueries) -> bool:
        docs = list(mongo.db["veiculos"].find({}, {"_id": 0}).sort("id", 1))
        if not docs:
            print("Nenhum veículo cadastrado. Cadastre um veículo antes.")
            return False
        df = pd.DataFrame(docs)[["id", "modelo", "placa", "valor_diaria"]]
        print("\n--- Veículos Disponíveis ---")
        print(df.to_string(index=False))
        return True

    def _listar_locacoes(self, mongo: MongoQueries) -> bool:
        pipeline = [
            {
                "$lookup": {
                    "from": "clientes",
                    "localField": "id_cliente",
                    "foreignField": "id",
                    "as": "cliente",
                }
            },
            {"$unwind": {"path": "$cliente", "preserveNullAndEmptyArrays": True}},
            {
                "$lookup": {
                    "from": "veiculos",
                    "localField": "id_veiculo",
                    "foreignField": "id",
                    "as": "veiculo",
                }
            },
            {"$unwind": {"path": "$veiculo", "preserveNullAndEmptyArrays": True}},
            {
                "$project": {
                    "_id": 0,
                    "id": 1,
                    "cliente": "$cliente.nome",
                    "veiculo": "$veiculo.modelo",
                    "data_retirada": 1,
                    "data_devolucao": 1,
                    "valor_total": 1,
                }
            },
            {"$sort": {"id": 1}},
        ]
        docs = list(mongo.db["locacoes"].aggregate(pipeline))
        if not docs:
            print("Nenhuma locação cadastrada.")
            return False
        df = pd.DataFrame(docs)
        print("\n--- Locações Cadastradas ---")
        print(df.to_string(index=False))
        return True

    def inserir_locacao(self) -> Locacao:
        self.mongo.connect()
        try:
            if not self._listar_clientes(self.mongo):
                return None
            id_cliente = self._ler_id("\nID do cliente: ")
            cliente = self._buscar_cliente(self.mongo, id_cliente)
            if cliente is None:
                print(f"Cliente com ID {id_cliente} não encontrado.")
                return None

            if not self._listar_veiculos(self.mongo):
                return None
            id_veiculo = self._ler_id("\nID do veículo: ")
            veiculo = self._buscar_veiculo(self.mongo, id_veiculo)
            if veiculo is None:
                print(f"Veículo com ID {id_veiculo} não encontrado.")
                return None

            data_retirada = self._ler_data("Data de retirada (DD/MM/AAAA): ")
            while True:
                data_devolucao = self._ler_data("Data de devolução (DD/MM/AAAA): ")
                if data_devolucao >= data_retirada:
                    break
                print("A data de devolução deve ser maior ou igual à data de retirada.")

            dias = max((data_devolucao - data_retirada).days, 1)
            valor_total = round(dias * veiculo.get_valor_diaria(), 2)
            novo_id = self._proximo_id(self.mongo)

            self.mongo.db["locacoes"].insert_one({
                "id": novo_id,
                "id_cliente": cliente.get_id(),
                "id_veiculo": veiculo.get_id(),
                "data_retirada": data_retirada.strftime("%Y-%m-%d"),
                "data_devolucao": data_devolucao.strftime("%Y-%m-%d"),
                "valor_total": valor_total,
            })

            nova_locacao = self._buscar_locacao(self.mongo, novo_id)
            print("\nLocação inserida com sucesso:")
            print(nova_locacao.to_string())
            return nova_locacao
        finally:
            self.mongo.close()

    def atualizar_locacao(self) -> Locacao:
        self.mongo.connect()
        try:
            if not self._listar_locacoes(self.mongo):
                return None

            id_locacao = self._ler_id("\nID da locação que deseja atualizar: ")
            locacao_atual = self._buscar_locacao(self.mongo, id_locacao)
            if locacao_atual is None:
                print(f"Locação com ID {id_locacao} não encontrada.")
                return None

            self._listar_clientes(self.mongo)
            id_cliente = self._ler_id("\nNovo ID do cliente: ")
            cliente = self._buscar_cliente(self.mongo, id_cliente)
            if cliente is None:
                print(f"Cliente com ID {id_cliente} não encontrado.")
                return None

            self._listar_veiculos(self.mongo)
            id_veiculo = self._ler_id("\nNovo ID do veículo: ")
            veiculo = self._buscar_veiculo(self.mongo, id_veiculo)
            if veiculo is None:
                print(f"Veículo com ID {id_veiculo} não encontrado.")
                return None

            data_retirada = self._ler_data("Nova data de retirada (DD/MM/AAAA): ")
            while True:
                data_devolucao = self._ler_data("Nova data de devolução (DD/MM/AAAA): ")
                if data_devolucao >= data_retirada:
                    break
                print("A data de devolução deve ser maior ou igual à data de retirada.")

            dias = max((data_devolucao - data_retirada).days, 1)
            valor_total = round(dias * veiculo.get_valor_diaria(), 2)

            self.mongo.db["locacoes"].update_one(
                {"id": id_locacao},
                {"$set": {
                    "id_cliente": cliente.get_id(),
                    "id_veiculo": veiculo.get_id(),
                    "data_retirada": data_retirada.strftime("%Y-%m-%d"),
                    "data_devolucao": data_devolucao.strftime("%Y-%m-%d"),
                    "valor_total": valor_total,
                }},
            )

            locacao_atualizada = self._buscar_locacao(self.mongo, id_locacao)
            print("\nLocação atualizada com sucesso:")
            print(locacao_atualizada.to_string())
            return locacao_atualizada
        finally:
            self.mongo.close()

    def remover_locacao(self):
        self.mongo.connect()
        try:
            if not self._listar_locacoes(self.mongo):
                return None

            id_locacao = self._ler_id("\nID da locação que deseja remover: ")
            locacao = self._buscar_locacao(self.mongo, id_locacao)
            if locacao is None:
                print(f"Locação com ID {id_locacao} não encontrada.")
                return None

            confirma = input(
                f"Confirma a remoção da locação ID {id_locacao}? (s/n): "
            ).strip().lower()
            if confirma not in ("s", "sim"):
                print("Remoção cancelada.")
                return None

            self.mongo.db["locacoes"].delete_one({"id": id_locacao})
            print("\nLocação removida com sucesso:")
            print(locacao.to_string())
            return locacao
        finally:
            self.mongo.close()
