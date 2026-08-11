import os
import uuid
import base64
import hashlib

from datetime import datetime, timedelta

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

from database import db
from models import SaltFile
from rsa_service import RSAService


class SaltService:

    @staticmethod
    def generate_salt_file(user, device):

        # Make sure RSA keys exist
        RSAService.generate_keys()

        salt_id = str(uuid.uuid4())

        issued = datetime.utcnow()
        expires = issued + timedelta(days=365)

        folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "generated_salt")

        if not os.path.exists(folder):
            os.makedirs(folder)

        filename = f"{salt_id}.conf"
        filepath = os.path.join(folder, filename)

        config = f"""master: 192.168.1.100

id: {user.ldap_username}-{device.hostname}

grains:
  ldap_user: {user.ldap_username}
  employee: {user.full_name}
  email: {user.email}

  hostname: {device.hostname}
  os: {device.os_name}
  mac_address: {device.mac_address}

  cpu_id: {device.cpu_id}
  disk_serial: {device.disk_serial}
  device_uuid: {device.device_uuid}

approved: false

issued_at: {issued}
expires_at: {expires}
"""

        with open(filepath, "w") as file:
            file.write(config)

        # -----------------------------
        # SHA256 Hash
        # -----------------------------
        file_hash = hashlib.sha256(
            config.encode()
        ).digest()

        # -----------------------------
        # Load Private Key
        # -----------------------------
        with open(RSAService.PRIVATE_KEY, "rb") as key_file:
            private_key = serialization.load_pem_private_key(
                key_file.read(),
                password=None
            )

        # -----------------------------
        # Sign Hash
        # -----------------------------
        signature = private_key.sign(
            file_hash,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )

        signature_text = base64.b64encode(signature).decode()

        # -----------------------------
        # Append Signature
        # -----------------------------
        with open(filepath, "a") as file:
            file.write("\n")
            file.write(f"signature: {signature_text}\n")

        salt = SaltFile(
            user_id=user.id,
            device_id=device.id,
            salt_id=salt_id,
            file_path=filepath,
            signature=signature_text,
            issued_at=issued,
            expires_at=expires,
            revoked=False
        )

        db.session.add(salt)
        db.session.commit()

        return salt 
    @staticmethod
    def get_salt_file(device_id):

        salt = SaltFile.query.filter_by(
            device_id=device_id,
            revoked=False
        ).first()

        return salt
