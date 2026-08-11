import uuid
import socket
import platform
import psutil


class DeviceInfo:

    @staticmethod
    def get_device_details():

        hostname = socket.gethostname()

        os_name = platform.system()

        mac = ':'.join([
            '{:02X}'.format(
                (uuid.getnode() >> ele) & 0xff
            )
            for ele in range(40, -8, -8)
        ])

        cpu = platform.processor()

        if cpu == "":
            cpu = platform.machine()

        disk_serial = "UNKNOWN"

        try:
            partitions = psutil.disk_partitions()

            if len(partitions) > 0:
                disk_serial = partitions[0].device

        except Exception:
            pass

        device_uuid = str(uuid.getnode())

        return {
            "hostname": hostname,
            "os_name": os_name,
            "mac_address": mac,
            "cpu_id": cpu,
            "disk_serial": disk_serial,
            "device_uuid": device_uuid
        }


if __name__ == "__main__":
    details = DeviceInfo.get_device_details()

    for key, value in details.items():
        print(f"{key}: {value}")