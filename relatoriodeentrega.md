# Entrega C3 — Desenvolvimento com Banco de Dados Não Relacional (MongoDB)

 **Disciplina:** Banco de Dados (2026/2)
 **Professor:** Howard Roatti
 **Projeto:** Sistema de Locação de Veículos (adaptado da C2 para MongoDB)


## Relatório de Contribuições do Grupo

 **Hanry Ramos:** Criação do módulo de conexão com o MongoDB (`src/conexion/mongo_queries.py`), desenvolvimento do script de criação das coleções e migração de dados do Oracle para o MongoDB (`src/createCollectionsAndData.py`), integração do fluxo principal (`src/principal.py`) e atualização da documentação para execução em Linux(`README.MD`).
 **Gustavo Reserva dos Santos:** Adaptação da controladora de clientes (`src/controller/controller_cliente.py`) para MongoDB utilizando `pymongo`, incluindo validações de CPF único, operações CRUD e verificação de integridade referencial na exclusão.
 **Davi Nicolini Seschini:** Adaptação da controladora de veículos (`src/controller/controller_veiculo.py`) para MongoDB, implementando validação de placa única, operações CRUD e controle de exclusão em cascata de locações vinculadas.
 **Hugo Gonçalves Rigo:** Adaptação da controladora de locações (`src/controller/controller_locacao.py`) para MongoDB, com cadastro, atualização, remoção e listagem utilizando junção (`$lookup`) entre locações, clientes e veículos.
 **Marcus [Sobrenome]:** Adaptação dos relatórios com Aggregation Pipeline (`$group` para sumarização de arrecadação por modelo e `$lookup` para junção detalhada em `src/reports/relatorios.py`), além dos menus (`src/utils/config.py`) e da tela inicial com contagem de documentos (`src/utils/splash_screen.py`).

## Observação sobre o Repositório

Cada integrante desenvolveu e adaptou sua respectiva parte localmente. Ao final, reunimos os arquivos, ajustamos conflitos de integração entre os módulos e realizamos o envio unificado para o novo repositório no GitHub, motivo pelo qual consta apenas um commit no histórico.