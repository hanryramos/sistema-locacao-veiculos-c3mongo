"""Textos e configurações dos menus do sistema."""

MENU_PRINCIPAL = """========== SISTEMA DE LOCAÇÃO DE VEÍCULOS (MongoDB) ==========
Menu Principal
1 - Relatórios
2 - Inserir Documentos
3 - Remover Documentos
4 - Atualizar Documentos
0 - Sair
"""

MENU_RELATORIOS = """========== RELATÓRIOS ==========
1 - Total arrecadado por modelo de veículo (Sumarização / $group)
2 - Locações com dados dos clientes e veículos (Junção / $lookup)
0 - Voltar
"""

MENU_ENTIDADES = """========== ENTIDADES (COLEÇÕES) ==========
1 - Clientes
2 - Veículos
3 - Locações
0 - Voltar
"""


def query_count(collection_name: str) -> int:
    """Retorna a quantidade de documentos existentes em uma coleção no MongoDB."""
    from conexion.mongo_queries import MongoQueries

    mongo = MongoQueries()
    try:
        mongo.connect()
        return mongo.db[collection_name].count_documents({})
    finally:
        mongo.close()


def clear_console(wait_time: float = 0):
    """Limpa o terminal após o tempo informado."""
    import os
    from time import sleep

    if wait_time > 0:
        sleep(wait_time)
    os.system("cls" if os.name == "nt" else "clear")
