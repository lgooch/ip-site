import pytest
from app import app as flask_app


@pytest.fixture
def client():
    flask_app.testing = True
    with flask_app.test_client() as c:
        yield c


# --- X-Forwarded-For ---


def test_x_forwarded_for_single_ip(client):
    r = client.get("/", headers={"X-Forwarded-For": "1.2.3.4"})
    assert r.data == b"1.2.3.4"


def test_x_forwarded_for_proxy_chain_returns_leftmost(client):
    r = client.get("/", headers={"X-Forwarded-For": "1.2.3.4, 10.0.0.1, 172.16.0.1"})
    assert r.data == b"1.2.3.4"


def test_x_forwarded_for_strips_whitespace(client):
    r = client.get("/", headers={"X-Forwarded-For": "  5.5.5.5  "})
    assert r.data == b"5.5.5.5"


def test_x_forwarded_for_takes_precedence_over_x_real_ip(client):
    r = client.get("/", headers={"X-Forwarded-For": "1.2.3.4", "X-Real-IP": "6.6.6.6"})
    assert r.data == b"1.2.3.4"


# --- X-Real-IP fallback ---


def test_x_real_ip_used_when_no_forwarded_for(client):
    r = client.get("/", headers={"X-Real-IP": "6.6.6.6"})
    assert r.data == b"6.6.6.6"


# --- remote_addr fallback ---


def test_remote_addr_fallback(client):
    r = client.get("/", environ_base={"REMOTE_ADDR": "9.9.9.9"})
    assert r.data == b"9.9.9.9"


# --- Response format ---


def test_status_200(client):
    r = client.get("/", headers={"X-Forwarded-For": "1.2.3.4"})
    assert r.status_code == 200


def test_content_type_plain_text(client):
    r = client.get("/", headers={"X-Forwarded-For": "1.2.3.4"})
    assert r.content_type.startswith("text/plain")


# --- /json endpoint ---


def test_json_returns_ip_key(client):
    r = client.get("/json", headers={"X-Forwarded-For": "1.2.3.4"})
    assert r.get_json() == {"ip": "1.2.3.4"}


def test_json_status_200(client):
    r = client.get("/json", headers={"X-Forwarded-For": "1.2.3.4"})
    assert r.status_code == 200


def test_json_content_type(client):
    r = client.get("/json", headers={"X-Forwarded-For": "1.2.3.4"})
    assert r.content_type.startswith("application/json")


def test_json_x_real_ip_fallback(client):
    r = client.get("/json", headers={"X-Real-IP": "6.6.6.6"})
    assert r.get_json() == {"ip": "6.6.6.6"}


def test_json_remote_addr_fallback(client):
    r = client.get("/json", environ_base={"REMOTE_ADDR": "9.9.9.9"})
    assert r.get_json() == {"ip": "9.9.9.9"}
