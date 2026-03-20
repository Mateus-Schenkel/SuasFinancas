# Suas Finanças

Aplicação web construída com **Streamlit** para controle financeiro pessoal.  
Este projeto foi desenvolvido para demonstrar habilidades em **Docker**, **Python**, **SQL**, **consumo de API**, **boas práticas de código**.
---

## Visão Geral

O sistema permite:

- ✅ _Cadastrar e gerenciar usuários, contas e tipo de despesas_
- ✅ _Registrar receitas, despesas e transferências_
- ✅ _Visualizar KPIs e gráficos por período_

> **Motivação:** _centralizar informações financeiras em um fluxo de caixa preciso e automatizado, desenvolver arpendizado em arquitetura de software._
---

## Arquitetura

O projeto é dividido em duas partes:

- **Frontend (Streamlit)**: interface web, formulários, filtros e dashboards.
- **Backend (API)**: responsável pela regra de negócio, autenticação e persistência em banco.

## Fluxo simplificado:

1. Usuário interage na interface (Streamlit)
2. Streamlit chama endpoints REST do backend
3. Backend valida, processa regras e salva/consulta dados no banco
4. Streamlit renderiza tabelas, KPIs e gráficos
---

## Telas

- Login  
  `./docs/login.png`

- Dashboard  
  `./docs/dashboard.png`

- Transações / Contas / Categorias  
  `./docs/transactions.png`
---

## Tecnologias Utilizadas

- **Python**
- **Streamlit** 
- **FastAPI**
- **SQLAlchemy**
- **Postgres**
- **Plotly**
- **Docker / Docker Compose**
- **Mailhog**
---

## Funcionalidades
1. Login:
    - **Criar login com e-mail e senha**
    - **Redefinir senha**
    - **Excluir conta**
    - **Proteção de páginas (redirect para login se não autenticado)**
2. Geral:
    - **Criar/editar/excluir e realizar transferências entre contas bancárias**
    - **Criar/editar/excluir categorias/**
    - **Criar/editar/excluir Lançamentos no fluxo de caixa**
    - **Dashboard interativo com principais KPIs**
    - * Ação de excluir apaga dados em cascata
3. Dashboard:
    - **KPIs (Receitas; Despesas; Economia; % Economia; Maior Despesa)**
    - **Gráfico saldo por dia**
    - **Filtros (mês/ano)**
---

## 📦 Como rodar o projeto localmente

### 1) Pré-requisitos
- Python 3.10+ (ou a versão que você usa)
- (Opcional) Docker + Docker Compose
- Banco de dados configurado _(se necessário)_

### 2) Clonar o repositório
```bash
git clone <https://github.com/Mateus-Schenkel/SuasFinancas.git>
cd <SuasFInanças>

#criar .env já com o exemplo
cp .env.example .env