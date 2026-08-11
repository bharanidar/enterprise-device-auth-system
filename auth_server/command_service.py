import os
import socket
import platform


class CommandService:

    @staticmethod
    def execute(command):

        if command == "hostname":
            return {
                "command": command,
                "result": socket.gethostname()
            }

        elif command == "os":
            return {
                "command": command,
                "result": platform.system()
            }

        elif command == "platform":
            return {
                "command": command,
                "result": platform.platform()
            }

        elif command == "python":
            return {
                "command": command,
                "result": platform.python_version()
            }

        elif command == "cwd":
            return {
                "command": command,
                "result": os.getcwd()
            }
        elif command == "whoami":
            return {
                "command": command,
                "result": os.getlogin()
            }

        
        else:
            return {
                "command": command,
                "result": "Command Not Allowed"
            }