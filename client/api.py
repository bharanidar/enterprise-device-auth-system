import requests
from config import SERVER_URL


class API:

    @staticmethod
    def login(username, password):

        response = requests.post(
            f"{SERVER_URL}/login",
            json={
                "username": username,
                "password": password
            }
        )

        return response.json(), response.status_code
    @staticmethod
    def execute_command(token, command):
        response = requests.post(
            f"{SERVER_URL}/execute-command",
            json={
                "command": command
                },
                headers={
                    "Authorization": f"Bearer {token}"
                    }
                    )
        return response.json(), response.status_code

    @staticmethod
    def register_device(token, data):

        response = requests.post(
            f"{SERVER_URL}/register-device",
            json=data,
            headers={
                "Authorization": f"Bearer {token}"
            }
        )

        return response.json(), response.status_code

        
        @staticmethod
        def check_device_status(device_id):
            response = requests.post(
            f"{SERVER_URL}/check-device-status",
            json={
                "device_id": device_id
            }
        )

        return response.json(), response.status_code