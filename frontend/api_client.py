import os

import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
TIMEOUT = 30


def _headers(api_key: str) -> dict[str, str]:
    return {"X-API-Key": api_key}


def _handle_response(resp: requests.Response) -> dict:
    resp.raise_for_status()
    return resp.json()


def health_check() -> dict:
    resp = requests.get(f"{API_BASE_URL}/health", timeout=TIMEOUT)
    return _handle_response(resp)


def create_user(username: str, email: str) -> dict:
    resp = requests.post(
        f"{API_BASE_URL}/users",
        json={"username": username, "email": email},
        timeout=TIMEOUT,
    )
    return _handle_response(resp)


def get_user(user_id: str) -> dict:
    resp = requests.get(f"{API_BASE_URL}/users/{user_id}", timeout=TIMEOUT)
    return _handle_response(resp)


def create_api_key(user_id: str, key_name: str) -> dict:
    resp = requests.post(
        f"{API_BASE_URL}/users/{user_id}/api-keys",
        json={"name": key_name},
        timeout=TIMEOUT,
    )
    return _handle_response(resp)


def create_session(user_id: str, api_key: str, title: str = "New chat") -> dict:
    resp = requests.post(
        f"{API_BASE_URL}/users/{user_id}/sessions",
        json={"title": title},
        headers=_headers(api_key),
        timeout=TIMEOUT,
    )
    return _handle_response(resp)


def list_sessions(user_id: str, api_key: str) -> list[dict]:
    resp = requests.get(
        f"{API_BASE_URL}/users/{user_id}/sessions",
        headers=_headers(api_key),
        timeout=TIMEOUT,
    )
    return _handle_response(resp)


def get_session_predictions(user_id: str, session_id: int, api_key: str) -> list[dict]:
    resp = requests.get(
        f"{API_BASE_URL}/users/{user_id}/sessions/{session_id}",
        headers=_headers(api_key),
        timeout=TIMEOUT,
    )
    return _handle_response(resp)


def predict_image(
    session_id: int,
    file_bytes: bytes,
    filename: str,
    content_type: str,
    api_key: str,
) -> dict:
    try:
        resp = requests.post(
            f"{API_BASE_URL}/predict/",
            headers=_headers(api_key),
            data={"session_id": str(session_id)},
            files={"file": (filename, file_bytes, content_type)},
            timeout=60,
        )
        return _handle_response(resp)
    except requests.HTTPError as e:
        raise RuntimeError(
            f"API error {e.response.status_code}: {e.response.text}"
        ) from e
