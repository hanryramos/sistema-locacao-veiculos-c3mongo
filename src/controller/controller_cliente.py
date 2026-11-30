import pandas as pd
from conexion.mongo_queries import MongoQueries
from model.clientes import Cliente


class ControllerCliente:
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
    def _ler_cpf(mensagem: str) -> str:
        while True:
            cpf = "".join(c for c in input(mensagem) if c.isdigit())
            if len(cpf) == 11:
                return cpf
            print("O CPF deve conter exatamente 11 dígitos.")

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
    def _proximo_id(mongo: MongoQueries) -> int:
        ultimo = mongo.db["clientes"].find_one(sort=[("id", -1)])
        return (int(ultimo["id"]) + 1) if ultimo and "id" in ultimo else 1

    def _buscar_cliente(self, mongo: MongoQueries, id_cliente: int):
        doc = mongo.db["clientes"].find_one({"id": id_cliente}, {"_id": 0})
        if not doc:
            return None
        return Cliente(int(doc["id"]), doc["nome"], doc["cpf"], doc["telefone"])

    def verificar_existencia(self, mongo: MongoQueries, id_cliente: int) -> bool:
        return mongo.db["clientes"].count_documents({"id": id_cliente}) > 0

    def verificar_existencia_por_cpf(self, mongo: MongoQueries, cpf: str) -> bool:
        return mongo.db["clientes"].count_documents({"cpf": cpf}) > 0

    def listar_clientes(self, mongo: MongoQueries) -> bool:
        docs = list(
            mongo.db["clientes"].find({}, {"_id": 0}).sort("id", 1)
        )
        if not docs:
            print("Nenhum cliente cadastrado.")
            return False
        df = pd.DataFrame(docs)[["id", "nome", "cpf", "telefone"]]
        print("\n--- Clientes Cadastrados ---")
        print(df.to_string(index=False))
        return True

    def inserir(self) -> Cliente:
        self.mongo.connect()
        try:
            cpf = self._ler_cpf("CPF (11 dígitos): ")
            if self.verificar_existencia_por_cpf(self.mongo, cpf):
                print(f"O CPF {cpf} já está cadastrado.")
                return None

            nome = self._ler_texto("Nome: ", 255)
            telefone = self._ler_texto("Telefone: ", 20)
            novo_id = self._proximo_id(self.mongo)

            self.mongo.db["clientes"].insert_one({
                "id": novo_id,
                "nome": nome,
                "cpf": cpf,
                "telefone": telefone,
            })

            novo_cliente = self._buscar_cliente(self.mongo, novo_id)
            print("\nCliente inserido com sucesso:")
            print(novo_cliente.to_string())
            return novo_cliente
        finally:
            self.mongo.close()

    def atualizar(self) -> Cliente:
        self.mongo.connect()
        try:
            if not self.listar_clientes(self.mongo):
                return None

            id_cliente = self._ler_id("\nID do cliente que deseja atualizar: ")
            cliente_atual = self._buscar_cliente(self.mongo, id_cliente)
            if cliente_atual is None:
                print(f"Cliente com ID {id_cliente} não encontrado.")
                return None

            novo_nome = self._ler_texto("Novo nome: ", 255)
            novo_cpf = self._ler_cpf("Novo CPF (11 dígitos): ")
            if novo_cpf != cliente_atual.get_cpf() and self.verificar_existencia_por_cpf(self.mongo, novo_cpf):
                print(f"O CPF {novo_cpf} já pertence a outro cliente.")
                return None
            novo_telefone = self._ler_texto("Novo telefone: ", 20)

            self.mongo.db["clientes"].update_one(
                {"id": id_cliente},
                {"$set": {
                    "nome": novo_nome,
                    "cpf": novo_cpf,
                    "telefone": novo_telefone,
                }},
            )

            cliente_atualizado = self._buscar_cliente(self.mongo, id_cliente)
            print("\nCliente atualizado com sucesso:")
            print(cliente_atualizado.to_string())
            return cliente_atualizado
        finally:
            self.mongo.close()

    def remover(self):
        self.mongo.connect()
        try:
            if not self.listar_clientes(self.mongo):
                return None

            id_cliente = self._ler_id("\nID do cliente que deseja remover: ")
            cliente = self._buscar_cliente(self.mongo, id_cliente)
            if cliente is None:
                print(f"Cliente com ID {id_cliente} não encontrado.")
                return None

            confirma = input(
                f"Confirma a remoção do cliente '{cliente.get_nome()}' (ID {id_cliente})? (s/n): "
            ).strip().lower()
            if confirma not in ("s", "sim"):
                print("Remoção cancelada.")
                return None

            qtd_locacoes = self.mongo.db["locacoes"].count_documents({"id_cliente": id_cliente})
            if qtd_locacoes > 0:
                confirma_filhos = input(
                    f"Este cliente possui {qtd_locacoes} locação(ões) vinculada(s). "
                    "Deseja excluir também as locações vinculadas? (s/n): "
                ).strip().lower()
                if confirma_filhos not in ("s", "sim"):
                    print("Exclusão cancelada para manter a integridade referencial.")
                    return None
                self.mongo.db["locacoes"].delete_many({"id_cliente": id_cliente})
                print(f"{qtd_locacoes} locação(ões) vinculada(s) removida(s).")

            self.mongo.db["clientes"].delete_one({"id": id_cliente})
            print("\nCliente removido com sucesso:")
            print(cliente.to_string())
            return cliente
        finally:
            self.mongo.close()
