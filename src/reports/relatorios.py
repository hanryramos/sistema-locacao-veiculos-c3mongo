import pandas as pd
from conexion.mongo_queries import MongoQueries


class Relatorio:
    """Executa e apresenta os relatórios do sistema de locação no MongoDB."""

    def __init__(self):
        pass

    def get_relatorio_arrecadacao_por_modelo(self):
        """Relatório 1 (Sumarização / $group): total arrecadado por modelo de veículo."""
        mongo = MongoQueries()
        try:
            mongo.connect()
            pipeline = [
                {
                    "$lookup": {
                        "from": "veiculos",
                        "localField": "id_veiculo",
                        "foreignField": "id",
                        "as": "veiculo",
                    }
                },
                {"$unwind": "$veiculo"},
                {
                    "$group": {
                        "_id": "$veiculo.modelo",
                        "total_locacoes": {"$sum": 1},
                        "total_arrecadado": {"$sum": "$valor_total"},
                    }
                },
                {
                    "$project": {
                        "_id": 0,
                        "MODELO": "$_id",
                        "TOTAL_LOCACOES": "$total_locacoes",
                        "TOTAL_ARRECADADO": {"$round": ["$total_arrecadado", 2]},
                    }
                },
                {"$sort": {"TOTAL_ARRECADADO": -1}},
            ]
            resultados = list(mongo.db["locacoes"].aggregate(pipeline))
            print("\n===== Total arrecadado por modelo de veículo ($group) =====")
            if not resultados:
                print("Nenhum registro encontrado.")
            else:
                df = pd.DataFrame(resultados)
                print(df.to_string(index=False))
        except Exception as erro:
            print(f"\nNão foi possível gerar o relatório: {erro}")
        finally:
            mongo.close()

        input("\nPressione Enter para voltar...")

    def get_relatorio_locacoes_detalhado(self):
        """Relatório 2 (Junção / $lookup): locações com dados dos clientes e veículos."""
        mongo = MongoQueries()
        try:
            mongo.connect()
            pipeline = [
                {
                    "$lookup": {
                        "from": "clientes",
                        "localField": "id_cliente",
                        "foreignField": "id",
                        "as": "cliente",
                    }
                },
                {"$unwind": "$cliente"},
                {
                    "$lookup": {
                        "from": "veiculos",
                        "localField": "id_veiculo",
                        "foreignField": "id",
                        "as": "veiculo",
                    }
                },
                {"$unwind": "$veiculo"},
                {
                    "$project": {
                        "_id": 0,
                        "ID_LOCACAO": "$id",
                        "CLIENTE": "$cliente.nome",
                        "CPF": "$cliente.cpf",
                        "VEICULO": "$veiculo.modelo",
                        "PLACA": "$veiculo.placa",
                        "DATA_RETIRADA": "$data_retirada",
                        "DATA_DEVOLUCAO": "$data_devolucao",
                        "VALOR_TOTAL": "$valor_total",
                    }
                },
                {"$sort": {"DATA_RETIRADA": -1, "ID_LOCACAO": -1}},
            ]
            resultados = list(mongo.db["locacoes"].aggregate(pipeline))
            print("\n===== Locações com dados dos clientes e veículos ($lookup) =====")
            if not resultados:
                print("Nenhum registro encontrado.")
            else:
                df = pd.DataFrame(resultados)
                print(df.to_string(index=False))
        except Exception as erro:
            print(f"\nNão foi possível gerar o relatório: {erro}")
        finally:
            mongo.close()

        input("\nPressione Enter para voltar...")
