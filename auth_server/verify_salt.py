import os
import yaml
import base64
import hashlib
import traceback

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from models import SaltFile
from rsa_service import RSAService
from device_info import DeviceInfo
class SaltVerifier:

    @staticmethod
    def verify(file_path):

        # -----------------------------
        # Check File
        # -----------------------------
        if not os.path.exists(file_path):
            return False, "Salt file not found"

        # -----------------------------
        # Read File
        # -----------------------------
        with open(file_path, "r") as file:
            lines = file.readlines()

        # -----------------------------
        # Find Signature
        # -----------------------------
        signature_line = None

        for line in lines:
            if line.startswith("signature:"):
                signature_line = line
                break

        if signature_line is None:
            return False, "Signature Missing"

        signature_text = signature_line.replace("signature:", "").strip()
        signature = base64.b64decode(signature_text)

        # -----------------------------
        # Remove Signature Line
        # -----------------------------
        content_lines = []

        for line in lines:
            if not line.startswith("signature:"):
                content_lines.append(line)

        # Remove extra blank lines before signature
        while content_lines and content_lines[-1].strip() == "":
            content_lines.pop()

        original_content = "".join(content_lines)

        # -----------------------------
        # Hash Original Content
        # -----------------------------
        file_hash = hashlib.sha256(
            original_content.encode()
        ).digest()

        # -----------------------------
        # Database Check
        # -----------------------------
        salt_id = os.path.basename(file_path).replace(".conf", "")

        salt = SaltFile.query.filter_by(
            salt_id=salt_id,
            revoked=False
        ).first()

        if not salt:
            return False, "Invalid Salt"

        # -----------------------------
        # Load Public Key
        # -----------------------------
        try:
            with open(RSAService.PUBLIC_KEY, "rb") as key_file:
                public_key = serialization.load_pem_public_key(
                    key_file.read()
                )

            public_key.verify(
                signature,
                file_hash,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )

            # Read Salt File Data
            with open(file_path, "r") as f:
                salt_data = yaml.safe_load(f)

            current = DeviceInfo.get_device_details()

            if (
                str(salt_data["grains"]["hostname"]) != str(current["hostname"])
                or str(salt_data["grains"]["mac_address"]) != str(current["mac_address"])
                or str(salt_data["grains"]["cpu_id"]) != str(current["cpu_id"])
                or str(salt_data["grains"]["disk_serial"]) != str(current["disk_serial"])
                or str(salt_data["grains"]["device_uuid"]) != str(current["device_uuid"])
            ):
                return False, "Device Fingerprint Mismatch"
                return False, "Device Fingerprint Mismatch"

            return True, "Salt Verified"
        except InvalidSignature:
            print("❌ InvalidSignature Exception")
            return False, "Salt File Tampered"
        except Exception as e:
            traceback.print_exc()
            return False, str(e)