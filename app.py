from flask import Flask, jsonify, request

app = Flask(__name__)


def _get_client_ip():
    forwarded_for = request.headers.get("X-Forwarded-For", "")
    ip = forwarded_for.split(",")[0].strip() if forwarded_for else ""
    if not ip:
        ip = request.headers.get("X-Real-IP", request.remote_addr)
    return ip


@app.route("/")
def get_ip():
    return _get_client_ip(), 200, {"Content-Type": "text/plain"}


@app.route("/json")
def get_ip_json():
    return jsonify({"ip": _get_client_ip()})
