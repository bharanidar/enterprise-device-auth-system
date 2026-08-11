from ldap3 import Server, Connection, ALL
from config import Config



class LDAPService:

    @staticmethod
    def authenticate(username, password):

        server = Server(
            Config.LDAP_HOST,
            port=int(Config.LDAP_PORT),
            get_info=ALL
        )

        user_dn = f"uid={username},ou=users,{Config.LDAP_BASE_DN}"

        try:
            conn = Connection(
                server,
                user=user_dn,
                password=password,
                auto_bind=True
            )

            conn.unbind()
            return True

        except Exception:
            return False