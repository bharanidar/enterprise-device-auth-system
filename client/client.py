import getpass

from api import API
from device_info import DeviceInfo
from device_info import DeviceInfo


print("=" * 50)
print("Enterprise Device Client")
print("=" * 50)

username = input("Username: ")
password = getpass.getpass("Password: ")

print("\nLogging in...\n")

response, status = API.login(username, password)

if status != 200:

    print("Login Failed")
    print(response)
    exit()

print("Login Successful")

token = response["token"]

print("\nCollecting Device Information...\n")

device = DeviceInfo.get_device_details()

device["username"] = username
device["full_name"] = username
device["email"] = f"{username}@company.com"

print(device)

print("\nRegistering Device...\n")

response, status = API.register_device(
    token,
    device
)

if status == 201:

    print("Device Registered Successfully\n")

    print("Device ID :", response["device_id"])
    print("Salt ID   :", response["salt_id"])
    print("Salt File :", response["salt_file"])

    salt_file = response["salt_file"]

elif status == 200:

    print("Device Already Registered\n")

    print("Device ID :", response["device_id"])
    print("Approved  :", response["approved"])

    if not response["approved"]:

        print("\nDevice is waiting for admin approval.")
        exit()

    print("\nDevice Approved.")

    salt_file = input(
        "\nEnter existing salt file path: "
    )

else:

    print("Registration Failed")
    print(response)
    exit()

print("\nEnter a Linux command")

command = input("> ")

response, status = API.execute_command(
    token,
    salt_file,
    command
)

print()

if status == 200:

    print("Command Executed Successfully\n")

    print(response["output"]["result"])

else:

    print(response["message"])