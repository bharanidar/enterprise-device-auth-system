from functools import wraps
from flask import request, jsonify
from jwt_service import JWTService


def token_required(f):

    @wraps(f)
    def decorated(*args, **kwargs):

        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({
                "status": "failed",
                "message": "Token Missing"
            }), 401

        try:
            token = auth_header.split(" ")[1]
        except IndexError:
            return jsonify({
                "status": "failed",
                "message": "Invalid Authorization Header"
            }), 401

        payload = JWTService.verify_token(token)

        if payload is None:
            return jsonify({
                "status": "failed",
                "message": "Invalid or Expired Token"
            }), 401

        return f(*args, **kwargs)

    return decorated