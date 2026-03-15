def get_finance_tools() -> list[dict]:
    return [
        {
            "type": "function",
            "name": "create_transaction",
            "description": (
                "Cria um lançamento financeiro no sistema SuasFinanças. "
                "Use para registrar receitas ou despesas informadas pelo usuário."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "type": {
                        "type": "string",
                        "enum": ["income", "expense"],
                        "description": "Tipo do lançamento: income para entrada, expense para saída."
                    },
                    "amount": {
                        "type": "number",
                        "description": "Valor do lançamento. Deve ser maior que zero."
                    },
                    "account_name": {
                        "type": "string",
                        "description": "Nome da conta onde o lançamento deve ser registrado."
                    },
                    "category_name": {
                        "type": "string",
                        "description": "Nome da categoria do lançamento."
                    },
                    "transaction_date": {
                        "type": "string",
                        "description": "Data do lançamento no formato YYYY-MM-DD."
                    },
                    "description": {
                        "type": "string",
                        "description": "Descrição do lançamento."
                    }
                },
                "required": ["type", "amount", "account_name", "category_name", "transaction_date"]
            }
        },
        {
            "type": "function",
            "name": "transfer_between_accounts",
            "description": (
                "Transfere um valor entre duas contas do usuário no sistema SuasFinanças."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "from_account_name": {
                        "type": "string",
                        "description": "Nome da conta de origem."
                    },
                    "to_account_name": {
                        "type": "string",
                        "description": "Nome da conta de destino."
                    },
                    "amount": {
                        "type": "number",
                        "description": "Valor da transferência. Deve ser maior que zero."
                    },
                    "transaction_date": {
                        "type": "string",
                        "description": "Data da transferência no formato YYYY-MM-DD."
                    },
                    "description": {
                        "type": "string",
                        "description": "Descrição opcional da transferência."
                    }
                },
                "required": ["from_account_name", "to_account_name", "amount", "transaction_date"]
            }
        },
        {
            "type": "function",
            "name": "create_category",
            "description": (
                "Cria uma nova categoria financeira no sistema SuasFinanças."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Nome da nova categoria."
                    },
                    "type": {
                        "type": "string",
                        "enum": ["income", "expense"],
                        "description": "Tipo da categoria: income para entrada, expense para saída."
                    }
                },
                "required": ["name", "type"]
            }
        }
    ]