# Sistema de Locação de Veículos (MongoDB - C3)

Aplicação de CRUD em Python integrada ao banco de dados não relacional **MongoDB**, desenvolvida para a disciplina de Banco de Dados (C3 - Prof. Howard Roatti), adaptada a partir do projeto relacional da C2.

## Coleções do Banco de Dados (`labdatabase`)

- **clientes**: `id`, `nome`, `cpf`, `telefone`
- **veiculos**: `id`, `modelo`, `placa`, `ano`, `valor_diaria`
- **locacoes**: `id`, `id_cliente`, `id_veiculo`, `data_retirada`, `data_devolucao`, `valor_total`

## Funcionalidades

- **Splash Screen**: exibe o nome do sistema, integrantes do grupo, disciplina, semestre, professor e a contagem de documentos em cada coleção.
- **Relatórios (Aggregation Framework)**:
  1. Total arrecadado por modelo de veículo (sumarização com `$group`, `$sum` e `$lookup`).
  2. Locações com dados dos clientes e veículos (junção com `$lookup` entre as três coleções).
- **CRUD Completo**:
  - Inserir documentos com geração sequencial de ID e validação de CPF/placa únicos.
  - Remover documentos com listagem prévia, confirmação e verificação de integridade referencial (permite excluir locações vinculadas ao remover cliente/veículo).
  - Atualizar documentos com listagem prévia, exibição do documento atualizado e opção de continuar.

## Estrutura do Projeto

- `docs/diagrama.png` e `docs/diagrama.mmd`: diagrama relacional das entidades
- `src/createCollectionsAndData.py`: script de criação das coleções no MongoDB e migração dos dados do Oracle (C2) para o MongoDB (C3)
- `src/principal.py`: menu principal e fluxo do sistema
- `src/conexion/mongo_queries.py`: módulo de conexão com o MongoDB (`pymongo`)
- `src/conexion/oracle_queries.py`: módulo de conexão com o Oracle (usado na migração)
- `src/controller/`: controladoras (`controller_cliente.py`, `controller_veiculo.py`, `controller_locacao.py`)
- `src/model/`: classes de modelo (`clientes.py`, `veiculos.py`, `locacoes.py`)
- `src/reports/relatorios.py`: relatórios com Aggregation Pipeline do MongoDB
- `src/utils/`: menus (`config.py`) e tela inicial (`splash_screen.py`)

## Como executar no Linux

### 1. Pré-requisitos

- Python 3.8 ou superior
- MongoDB rodando localmente na porta padrão `27017`

Para iniciar o serviço do MongoDB no Linux:

```bash
sudo systemctl start mongod
sudo systemctl status mongod
```

### 2. Clonar o repositório e instalar as dependências

```bash
git clone <URL_DO_REPOSITORIO>
cd sistema-locacao-veiculos-mongo
pip install -r src/requirements.txt
```

### 3. Criar as coleções (e migrar dados do Oracle, se disponível)

```bash
python3 src/createCollectionsAndData.py
```

> Caso o Oracle da C2 esteja ativo, o script extrai automaticamente os registros das tabelas `CLIENTES`, `VEICULOS` e `LOCACOES` e os insere nas coleções do MongoDB. Caso o Oracle não esteja disponível, as coleções são criadas prontas para uso no MongoDB.

### 4. Executar o sistema

```bash
python3 src/principal.py
```
