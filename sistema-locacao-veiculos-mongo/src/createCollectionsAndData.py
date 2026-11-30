import json
import logging
from datetime import date, datetime

from conexion.mongo_queries import MongoQueries

LIST_OF_COLLECTIONS = ["clientes", "veiculos", "locacoes"]

logger = logging.getLogger(name="Sistema_Locacao_MongoDB")
logger.setLevel(level=logging.WARNING)

mongo = MongoQueries()


def createCollections(drop_if_exists: bool = False):
    """Cria as coleções no MongoDB (clientes, veiculos e locacoes)."""
    mongo.connect()
    existing_collections = mongo.db.list_collection_names()
    for collection in LIST_OF_COLLECTIONS:
        if collection in existing_collections:
            if drop_if_exists:
                mongo.db.drop_collection(collection)
                logger.warning(f"Coleção '{collection}' removida.")
                mongo.db.create_collection(collection)
                logger.warning(f"Coleção '{collection}' recriada.")
        else:
            mongo.db.create_collection(collection)
            logger.warning(f"Coleção '{collection}' criada.")
    mongo.close()


def insert_many(data: list, collection: str):
    if not data:
        return
    mongo.connect()
    mongo.db[collection].insert_many(data)
    mongo.close()


def _normalizar_datas(df):
    """Converte colunas de data/timestamp para string ISO (YYYY-MM-DD)."""
    for col in df.columns:
        if "data" in col.lower():
            df[col] = df[col].apply(
                lambda v: v.strftime("%Y-%m-%d")
                if isinstance(v, (datetime, date))
                else str(v)[:10] if v is not None else None
            )
    return df


def extract_and_insert():
    """Conecta ao Oracle (C2), extrai os registros e insere no MongoDB (C3)."""
    try:
        from conexion.oracle_queries import OracleQueries
        oracle = OracleQueries()
        oracle.connect()
    except Exception as erro:
        print(f"Aviso: não foi possível conectar ao Oracle para migração ({erro}).")
        print("As coleções foram criadas vazias no MongoDB e já podem ser usadas.")
        return

    try:
        sql = "SELECT * FROM {table}"
        for collection in LIST_OF_COLLECTIONS:
            df = oracle.sqlToDataFrame(sql.format(table=collection.upper()))
            if df.empty:
                print(f"Tabela {collection.upper()} sem registros no Oracle.")
                continue

            df.columns = [c.lower() for c in df.columns]
            df = _normalizar_datas(df)
            records = json.loads(df.to_json(orient="records"))
            insert_many(data=records, collection=collection)
            print(f"{len(records)} documento(s) migrado(s) para a coleção '{collection}'.")
    finally:
        oracle.close()


if __name__ == "__main__":
    print("Iniciando criação das coleções no MongoDB...")
    createCollections(drop_if_exists=True)
    print("Iniciando migração de dados do Oracle (C2) para o MongoDB (C3)...")
    extract_and_insert()
    print("Processo finalizado com sucesso!")
