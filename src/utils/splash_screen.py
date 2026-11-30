from utils import config


class SplashScreen:
    """Apresenta informações do trabalho e a quantidade de documentos por coleção."""

    def __init__(self):
        self.colecoes = ("clientes", "veiculos", "locacoes")
        self.created_by = [
            "Hanry",
            "Gustavo",
            "Davi Nicolini",
            "Hugo Rigo",
            "Marcus",
        ]
        self.professor = "Howard Roatti"
        self.disciplina = "Banco de Dados"
        self.semestre = "2026/2"
        self.nome_sistema = "SISTEMA DE LOCAÇÃO DE VEÍCULOS (MongoDB)"

    def get_documents_count(self, collection_name: str) -> int:
        return config.query_count(collection_name)

    def get_updated_screen(self) -> str:
        totais = {}
        for colecao in self.colecoes:
            try:
                totais[colecao] = str(self.get_documents_count(colecao))
            except Exception:
                totais[colecao] = "indisponível"

        integrantes = ", ".join(self.created_by)
        largura = 64
        separador = "+" + "-" * (largura + 2) + "+"

        def linha(texto: str = "") -> str:
            return f"| {texto:<{largura}} |"

        return "\n".join([
            separador,
            linha(self.nome_sistema.center(largura)),
            separador,
            linha("TOTAL DE DOCUMENTOS EXISTENTES"),
            linha(f"  1 - CLIENTES: {totais['clientes']}"),
            linha(f"  2 - VEÍCULOS: {totais['veiculos']}"),
            linha(f"  3 - LOCAÇÕES: {totais['locacoes']}"),
            separador,
            linha(f"CRIADO POR:  {integrantes}"),
            linha(f"DISCIPLINA:  {self.disciplina}"),
            linha(f"SEMESTRE:    {self.semestre}"),
            linha(f"PROFESSOR:   {self.professor}"),
            separador,
        ])
