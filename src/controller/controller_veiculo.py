import pandas as pd
from conexion.mongo_queries import MongoQueries
from model.veiculos import Veiculo


class ControllerVeiculo:
    def __init__(self):
        self.mongo = MongoQueries()

    @staticmethod
    def _ler_texto(mensagem: str, tamanho_maximo: int = None) -> str:
        while True:
            valor = input(mensagem).strip()
            if not valor:
                print("Este campo não pode ficar vazio.")
                continue
            if tamanho_maximo and len(valor) > tamanho_maximo:
                print(f"Use no máximo {tamanho_maximo} caracteres.")
                continue
            return valor

    @staticmethod
    def _ler_placa(mensagem: str) -> str:
        while True:
            placa = input(mensagem).strip().upper()
            if not placa:
                print("A placa não pode ficar vazia.")
                continue
            if len(placa) > 10:
                print("A placa deve ter no máximo 10 caracteres.")
                continue
            return placa

    @staticmethod
    def _ler_id(mensagem: str) -> int:
        while True:
            try:
                valor = int(input(mensagem).strip())
                if valor > 0:
                    return valor
            except ValueError:
                pass
            print("Digite um ID inteiro maior que zero.")

    @staticmethod
    def _ler_ano(mensagem: str) -> int:
        while True:
            try:
                ano = int(input(mensagem).strip())
                if 1900 <= ano <= 2100:
                    return ano
            except ValueError:
                pass
            print("Informe um ano entre 1900 e 2100.")

    @staticmethod
    def _ler_valor_diaria(mensagem: str) -> float:
        while True:
            try:
                valor = float(input(mensagem).strip().replace(",", "."))
                if 0 < valor <= 99999999.99:
                    return round(valor, 2)
            except ValueError:
                pass
            print("Informe um valor maior que zero (ex.: 150.00).")

    @staticmethod
    def _proximo_id(mongo: MongoQueries) -> int:
        ultimo = mongo.db["veiculos"].find_one(sort=[("id", -1)])
        return (int(ultimo["id"]) + 1) if ultimo and "id" in ultimo else 1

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

    def verificar_existencia_por_placa(self, mongo: MongoQueries, placa: str) -> bool:
        return mongo.db["veiculos"].count_documents({"placa": placa}) > 0

    def listar_veiculos(self, mongo: MongoQueries) -> bool:
        docs = list(
            mongo.db["veiculos"].find({}, {"_id": 0}).sort("id", 1)
        )
        if not docs:
            print("Nenhum veículo cadastrado.")
            return False
        df = pd.DataFrame(docs)[["id", "modelo", "placa", "ano", "valor_diaria"]]
        print("\n--- Veículos Cadastrados ---")
        print(df.to_string(index=False))
        return True

    def inserir(self) -> Veiculo:
        self.mongo.connect()
        try:
            placa = self._ler_placa("Placa: ")
            if self.verificar_existencia_por_placa(self.mongo, placa):
                print(f"A placa {placa} já está cadastrada.")
                return None

            modelo = self._ler_texto("Modelo: ", 100)
            ano = self._ler_ano("Ano: ")
            valor_diaria = self._ler_valor_diaria("Valor da diária (R$): ")
            novo_id = self._proximo_id(self.mongo)

            self.mongo.db["veiculos"].insert_one({
                "id": novo_id,
                "modelo": modelo,
                "placa": placa,
                "ano": ano,
                "valor_diaria": valor_diaria,
            })

            novo_veiculo = self._buscar_veiculo(self.mongo, novo_id)
            print("\nVeículo inserido com sucesso:")
            print(novo_veiculo.to_string())
            return novo_veiculo
        finally:
            self.mongo.close()

    def atualizar(self) -> Veiculo:
        self.mongo.connect()
        try:
            if not self.listar_veiculos(self.mongo):
                return None

            id_veiculo = self._ler_id("\nID do veículo que deseja atualizar: ")
            veiculo_atual = self._buscar_veiculo(self.mongo, id_veiculo)
            if veiculo_atual is None:
                print(f"Veículo com ID {id_veiculo} não encontrado.")
                return None

            novo_modelo = self._ler_texto("Novo modelo: ", 100)
            nova_placa = self._ler_placa("Nova placa: ")
            if nova_placa != veiculo_atual.get_placa() and self.verificar_existencia_por_placa(self.mongo, nova_placa):
                print(f"A placa {nova_placa} já pertence a outro veículo.")
                return None
            novo_ano = self._ler_ano("Novo ano: ")
            novo_valor = self._ler_valor_diaria("Novo valor da diária (R$): ")

            self.mongo.db["veiculos"].update_one(
                {"id": id_veiculo},
                {"$set": {
                    "modelo": novo_modelo,
                    "placa": nova_placa,
                    "ano": novo_ano,
                    "valor_diaria": novo_valor,
                }},
            )

            veiculo_atualizado = self._buscar_veiculo(self.mongo, id_veiculo)
            print("\nVeículo atualizado com sucesso:")
            print(veiculo_atualizado.to_string())
            return veiculo_atualizado
        finally:
            self.mongo.close()

    def remover(self):
        self.mongo.connect()
        try:
            if not self.listar_veiculos(self.mongo):
                return None

            id_veiculo = self._ler_id("\nID do veículo que deseja remover: ")
            veiculo = self._buscar_veiculo(self.mongo, id_veiculo)
            if veiculo is None:
                print(f"Veículo com ID {id_veiculo} não encontrado.")
                return None

            confirma = input(
                f"Confirma a remoção do veículo '{veiculo.get_modelo()} - {veiculo.get_placa()}' (ID {id_veiculo})? (s/n): "
            ).strip().lower()
            if confirma not in ("s", "sim"):
                print("Remoção cancelada.")
                return None

            qtd_locacoes = self.mongo.db["locacoes"].count_documents({"id_veiculo": id_veiculo})
            if qtd_locacoes > 0:
                confirma_filhos = input(
                    f"Este veículo possui {qtd_locacoes} locação(ões) vinculada(s). "
                    "Deseja excluir também as locações vinculadas? (s/n): "
                ).strip().lower()
                if confirma_filhos not in ("s", "sim"):
                    print("Exclusão cancelada para manter a integridade referencial.")
                    return None
                self.mongo.db["locacoes"].delete_many({"id_veiculo": id_veiculo})
                print(f"{qtd_locacoes} locação(ões) vinculada(s) removida(s).")

            self.mongo.db["veiculos"].delete_one({"id": id_veiculo})
            print("\nVeículo removido com sucesso:")
            print(veiculo.to_string())
            return veiculo
        finally:
            self.mongo.close()
