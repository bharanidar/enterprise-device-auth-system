from models import User
from flask import request, jsonify
from database import db
from models import User, Device, AuditLog
from ldap_service import LDAPService
from jwt_service import JWTService
from auth_middleware import token_required
from salt_service import SaltService
from verify_salt import SaltVerifier
from command_service import CommandService


def register_routes(app):

    # ==========================================
    # LDAP LOGIN
    # ==========================================
    @app.route("/login", methods=["POST"])
    def login():

        data = request.get_json()

        username = data.get("username")
        password = data.get("password")

        if LDAPService.authenticate(username, password):

            token = JWTService.generate_token(username)

            return jsonify({
                "status": "success",
                "message": "LDAP Login Successful",
                "token": token
            }), 200

        return jsonify({
            "status": "failed",
            "message": "Invalid LDAP Credentials"
        }), 401


   # ==========================================
# REGISTER DEVICE
# ==========================================
    @app.route("/register-device", methods=["POST"])
    @token_required
    def register_device():
        data = request.get_json()
        username = data.get("username")
        full_name = data.get("full_name")
        email = data.get("email")
        hostname = data.get("hostname")
        os_name = data.get("os_name")
        mac_address = data.get("mac_address")
        cpu_id = data.get("cpu_id")
        disk_serial = data.get("disk_serial")
        device_uuid = data.get("device_uuid")
# Check if user exists
        user = User.query.filter_by(
        ldap_username=username
        ).first()
        if not user:
            user = User(
            ldap_username=username,
            full_name=full_name,
            email=email
        )

        db.session.add(user)
        db.session.commit()

    # -----------------------------------------
    # Check if device already exists
    # -----------------------------------------
        device = Device.query.filter_by(
        device_uuid=device_uuid
        ).order_by(
            Device.id.desc()
            ).first()
        if device:
            return jsonify({
                "status": "success",
                "message": "Device Already Registered",
                "device_id": device.id,
                "approved": device.approved
                }), 200



    # -----------------------------------------
    # Register new device
    # -----------------------------------------
        device = Device(
        user_id=user.id,
        hostname=hostname,
        os_name=os_name,
        mac_address=mac_address,
        cpu_id=cpu_id,
        disk_serial=disk_serial,
        device_uuid=device_uuid
    )

        db.session.add(device)
        db.session.commit()
        print("DEBUG approved =", device.approved)
        return jsonify({
            "status": "success",
            "message": "Device Registered Successfully",
            "device_id": device.id,
            "approved": device.approved
            }), 201

    # ==========================================
    # VERIFY SALT
    # ==========================================
    @app.route("/verify-salt", methods=["POST"])
    def verify_salt():

        data = request.get_json()

        file_path = data.get("file_path")

        status, message = SaltVerifier.verify(file_path)

        if not status:
            return jsonify({
                "status": "failed",
                "message": message
            }), 400

        return jsonify({
            "status": "success",
            "message": message
        }), 200


    # ==========================================
    # EXECUTE COMMAND
    # ==========================================
    @app.route("/execute-command", methods=["POST"])
    @token_required
    def execute_command():

        data = request.get_json()

        file_path = data.get("file_path")
        command = data.get("command")
        device = Device.query.order_by(
            Device.id.desc()
            ).first()
        salt = SaltService.get_salt_file(
            device.id
            )
        if not salt:
            
            return jsonify({
                    "status": "failed",
                    "message": "Salt file not found"
                    }), 404
        file_path = salt.file_path

        if not command:
            return jsonify({
                "status": "failed",
                "message": "Command is required"
            }), 400

        # Verify Salt
        status, message = SaltVerifier.verify(file_path)

        if not status:

            log = AuditLog(
                username="Unknown",
                action=command,
                status="FAILED",
                ip_address=request.remote_addr
            )

            db.session.add(log)
            db.session.commit()

            return jsonify({
                "status": "failed",
                "message": message
            }), 400
                # Check whether device is approved
        with open(file_path, "r") as file:
            for line in file:
                if "hostname:" in line:
                    hostname = line.split(":")[1].strip()
                    break

        device = Device.query.filter_by(
    hostname=hostname
    ).order_by(
        Device.id.desc()
        ).first()
        if not device:
            return jsonify({
                "status": "failed",
                "message": "Device not found"
            }), 404

        if not device.approved:
            return jsonify({
                "status": "failed",
                "message": "Device is waiting for admin approval"
            }), 403

        # Execute Command
        result = CommandService.execute(command)

        # Read username from salt file
        username = "Unknown"

        with open(file_path, "r") as file:
            for line in file:
                if "employee:" in line:
                    username = line.split(":")[1].strip()
                    break

               # Save Audit Log
        log = AuditLog(
            username=username,
            action=command,
            status="SUCCESS",
            ip_address=request.remote_addr
        )

        print("Saving SUCCESS audit log...")

        db.session.add(log)
        db.session.commit()

        print("SUCCESS audit log saved.")
        return jsonify({
            "status": "success",
            "verification": "Salt File Verified Successfully",
            "message": "Command Executed Successfully",
            "output": result
            }), 200
        # ==========================================
    # APPROVE DEVICE
    # ==========================================
    @app.route("/approve-device", methods=["POST"])
    
    def approve_device():

        data = request.get_json()

        device_id = data.get("device_id")

        if not device_id:
            return jsonify({
                "status": "failed",
                "message": "Device ID is required"
            }), 400

        device = Device.query.filter_by(id=device_id).first()

        if not device:
            return jsonify({
                "status": "failed",
                "message": "Device not found"
            }), 404

        device.approved = True
        user = User.query.get(device.user_id)
        print("USER =", user)
        SaltService.generate_salt_file(user, device)
        print("Salt generation finished")

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Device Approved Successfully",
            "device_id": device.id,
            "approved": device.approved
        }), 200
        # ==========================================
    # REJECT DEVICE
    # ==========================================
    @app.route("/reject-device", methods=["POST"])
    @token_required
    def reject_device():

        data = request.get_json()
        device_id = data.get("device_id")

        if not device_id:
            return jsonify({
                "status": "failed",
                "message": "Device ID is required"
            }), 400

        device = Device.query.filter_by(id=device_id).first()

        if not device:
            return jsonify({
                "status": "failed",
                "message": "Device not found"
            }), 404

        device.approved = False

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Device Rejected Successfully",
            "device_id": device.id,
            "approved": device.approved
        }), 200
    @app.route("/check-device-status", methods=["POST"])
    def check_device_status():
        data = request.get_json()
        device_id = data.get("device_id")
        device = Device.query.filter_by(id=device_id).first()
        if not device:
            return jsonify({
            "status": "failed",
            "message": "Device not found"
            }), 404
        return jsonify({
        "status": "success",
        "approved": device.approved
    }), 200
    
        # ==========================================
    # REVOKE DEVICE
    # ==========================================
    @app.route("/revoke-device", methods=["POST"])
    @token_required
    def revoke_device():

        data = request.get_json()

        device_id = data.get("device_id")

        if not device_id:
            return jsonify({
                "status": "failed",
                "message": "Device ID is required"
            }), 400

        device = Device.query.filter_by(id=device_id).first()

        if not device:
            return jsonify({
                "status": "failed",
                "message": "Device not found"
            }), 404

        device.approved = False

        db.session.commit()

        return jsonify({
            "status": "success",
            "message": "Device Revoked Successfully",
            "device_id": device.id,
            "approved": device.approved
        }), 200
        # ==========================================
    # GET ALL DEVICES
    # ==========================================
    @app.route("/devices", methods=["GET"])
    
    def get_devices():

        devices = Device.query.all()

        response = []

        for device in devices:

            user = User.query.filter_by(id=device.user_id).first()

            response.append({

                "device_id": device.id,
                "username": user.ldap_username if user else "Unknown",
                "full_name": user.full_name if user else "Unknown",

                "hostname": device.hostname,
                "os_name": device.os_name,
                "mac_address": device.mac_address,
                "cpu_id": device.cpu_id,
                "disk_serial": device.disk_serial,
                "device_uuid": device.device_uuid,

                "approved": device.approved,
                "registered_at": str(device.registered_at)

            })

        return jsonify({
            "status": "success",
            "count": len(response),
            "devices": response
        }), 200
        # ==========================================
    # GET PENDING DEVICES
    # ==========================================
    @app.route("/pending-devices", methods=["GET"])
    @token_required
    def get_pending_devices():

        devices = Device.query.filter_by(approved=False).all()

        response = []

        for device in devices:

            user = User.query.filter_by(id=device.user_id).first()

            response.append({
                "device_id": device.id,
                "username": user.ldap_username if user else "Unknown",
                "full_name": user.full_name if user else "Unknown",
                "hostname": device.hostname,
                "approved": device.approved,
                "registered_at": str(device.registered_at)
            })

        return jsonify({
            "status": "success",
            "count": len(response),
            "devices": response
        }), 200
        # ==========================================
    # GET APPROVED DEVICES
    # ==========================================
    @app.route("/approved-devices", methods=["GET"])
    
    def get_approved_devices():

        devices = Device.query.filter_by(approved=True).all()

        response = []

        for device in devices:

            user = User.query.filter_by(id=device.user_id).first()

            response.append({
                "device_id": device.id,
                "username": user.ldap_username if user else "Unknown",
                "full_name": user.full_name if user else "Unknown",
                "hostname": device.hostname,
                "approved": device.approved,
                "registered_at": str(device.registered_at)
            })

        return jsonify({
            "status": "success",
            "count": len(response),
            "devices": response
        }), 200
       # ==========================================
    # ADMIN LOGIN
    # ==========================================
    @app.route("/admin-login", methods=["POST"])
    def admin_login():

        data = request.get_json()

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({
                "status": "failed",
                "message": "Username and password are required"
            }), 400

        if not LDAPService.authenticate(username, password):
            return jsonify({
                "status": "failed",
                "message": "Invalid credentials"
            }), 401
        user = User.query.filter_by(
            ldap_username=username,
            role="admin",
            is_active=True
        ).first() 

        if not user or user.role != "admin":
            return jsonify({
                "status": "failed",
                "message": "Admin access denied"
            }), 403

        token = JWTService.generate_token(
            username,
            role="admin"
        )

        return jsonify({
            "status": "success",
            "message": "Admin login successful",
            "token": token
        }), 200