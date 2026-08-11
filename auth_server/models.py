from datetime import datetime
from database import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    ldap_username = db.Column(db.String(100), unique=True, nullable=False)

    full_name = db.Column(db.String(150))

    email = db.Column(db.String(150))

    role = db.Column(db.String(50), default="intern")

    is_active = db.Column(db.Boolean, default=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Device(db.Model):
    __tablename__ = "devices"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))

    hostname = db.Column(db.String(150))

    os_name = db.Column(db.String(50))

    mac_address = db.Column(db.String(50))

    cpu_id = db.Column(db.String(200))

    disk_serial = db.Column(db.String(200))

    device_uuid = db.Column(db.String(200))

    approved = db.Column(db.Boolean, default=False)

    registered_at = db.Column(db.DateTime, default=datetime.utcnow)


class SaltFile(db.Model):
    __tablename__ = "salt_files"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))

    device_id = db.Column(db.Integer, db.ForeignKey("devices.id"))

    salt_id = db.Column(db.String(100), unique=True)

    file_path = db.Column(db.String(300))

    signature = db.Column(db.Text)

    issued_at = db.Column(db.DateTime, default=datetime.utcnow)

    expires_at = db.Column(db.DateTime)

    revoked = db.Column(db.Boolean, default=False)


class AllowedIP(db.Model):
    __tablename__ = "allowed_ips"

    id = db.Column(db.Integer, primary_key=True)

    device_id = db.Column(db.Integer, db.ForeignKey("devices.id"))

    ip_address = db.Column(db.String(100))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AuditLog(db.Model):
    __tablename__ = "audit_logs"

    id = db.Column(db.Integer, primary_key=True)

    username = db.Column(db.String(150))

    action = db.Column(db.String(200))

    status = db.Column(db.String(50))

    ip_address = db.Column(db.String(100))

    created_at = db.Column(db.DateTime, default=datetime.utcnow)