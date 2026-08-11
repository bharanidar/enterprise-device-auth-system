from urllib import response
import requests

SERVER_URL = "http://127.0.0.1:5000"

class API:
    token = None
    @staticmethod
    def get_devices():

        response = requests.get(
            f"{SERVER_URL}/devices"
        )

        return response.json(), response.status_code


    @staticmethod
    def approve_device(device_id):

        response = requests.post(
            f"{SERVER_URL}/approve-device",
            json={
                "device_id": device_id
            }
        )

        return response.json(), response.status_code
    
    @staticmethod
    def reject_device(device_id):
        response = requests.post(
    f"{SERVER_URL}/reject-device",
    json={
        "device_id": device_id
    },
    headers={
        "Authorization": f"Bearer {API.token}"
    }
)
        return response.json(), response.status_code
    @staticmethod
    def admin_login(username, password):
            response = requests.post(
                f"{SERVER_URL}/admin-login",
                json={
                    "username": username,
                    "password": password
                }
            )
            data = response.json()
            API.token = data.get("token")
            return data, response.status_code