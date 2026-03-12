import os
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")


def safe_json(resp: requests.Response):
    try:
        return resp.json()
    except Exception:
        return None


def _raise_api_error(resp: requests.Response, data):
    """
    Suporta:
      - {"detail": "mensagem"}
      - {"detail": [{"msg": "..."} , ...]}
    """
    if isinstance(data, dict) and "detail" in data:
        detail = data["detail"]

        if isinstance(detail, list) and len(detail) > 0:
            first = detail[0]
            if isinstance(first, dict):
                return ValueError(first.get("msg", "Erro de validação."))
            return ValueError("Erro de validação.")

        if isinstance(detail, str):
            return ValueError(detail)

    return ValueError(resp.text or f"Erro HTTP {resp.status_code}")


def _auth_headers():
    token = st.session_state.get("token")
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


def api_get(path: str, params: dict | None = None, timeout: int = 10):
    resp = requests.get(
        f"{API_BASE_URL}{path}",
        params=params,
        headers=_auth_headers(),
        timeout=timeout,
    )
    data = safe_json(resp)
    if resp.status_code >= 400:
        raise _raise_api_error(resp, data)
    return data


def api_post(path: str, payload: dict | None = None, timeout: int = 10):
    resp = requests.post(
        f"{API_BASE_URL}{path}",
        json=payload,
        headers=_auth_headers(),
        timeout=timeout,
    )
    data = safe_json(resp)
    if resp.status_code >= 400:
        raise _raise_api_error(resp, data)
    return data


def api_put(path: str, payload: dict | None = None, timeout: int = 10):
    resp = requests.put(
        f"{API_BASE_URL}{path}",
        json=payload,
        headers=_auth_headers(),
        timeout=timeout,
    )
    data = safe_json(resp)
    if resp.status_code >= 400:
        raise _raise_api_error(resp, data)
    return data


def api_delete(path: str, timeout: int = 10):
    resp = requests.delete(
        f"{API_BASE_URL}{path}",
        headers=_auth_headers(),
        timeout=timeout,
    )
    if resp.status_code in (200, 202, 204):
        return None
    data = safe_json(resp)
    raise _raise_api_error(resp, data)


def login(email: str, password: str):
    # pode usar api_post, mas mantive explícito
    resp = requests.post(
        f"{API_BASE_URL}/auth/login",
        json={"email": email, "password": password},
        timeout=10,
    )
    data = safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data


def register(name: str, email: str, password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/register",
        json={"name": name, "email": email, "password": password},
        timeout=10,
    )
    data = safe_json(resp)
    if resp.status_code not in (200, 201):
        raise _raise_api_error(resp, data)
    return data

def forgot_password(email: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/forgot-password",
        json={"email": email},
        timeout=10,
    )
    data = safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data


def reset_password(token: str, new_password: str):
    resp = requests.post(
        f"{API_BASE_URL}/auth/reset-password",
        json={"token": token, "new_password": new_password},
        timeout=10,
    )
    data = safe_json(resp)
    if resp.status_code != 200:
        raise _raise_api_error(resp, data)
    return data


def fetch_kpis(mes: int, ano: int):
    # usa o token do session_state via _auth_headers()
    return api_get("/dashboard/kpis", params={"mes": mes, "ano": ano})


def fetch_cashflow(mes: int, ano: int):
    return api_get("/dashboard/cashflow", params={"mes": mes, "ano": ano})

#Cadastro Contas
def list_accounts():
    return api_get("/accounts")

def update_account(account_id: int, payload: dict):
    return api_put(f"/accounts/{account_id}", payload)

def delete_account(account_id: int):
    return api_delete(f"/accounts/{account_id}")

#Deletar Usuário
def delete_me():
    # endpoint do seu router: DELETE /users/me (retorna 204)
    return api_delete("/users/me")

# Essas funções usam o token automaticamente via _auth_headers()
def get_me():
    return api_get("/users/me")

def update_me(payload: dict):
    return api_put("/users/me", payload)