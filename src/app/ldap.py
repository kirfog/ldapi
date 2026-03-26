from functools import wraps

from ldap3 import ALL, Connection, Server

from src.app.config import settings

server = Server(settings.LDAP_SERVER, use_ssl=True, get_info=ALL)


def with_ldap_connection(method):
    @wraps(method)
    def wrapper(*args, **kwargs):
        try:
            with Connection(
                server,
                user=settings.USER_DN,
                password=settings.PASSWORD,
                auto_bind=True,
            ) as conn:
                return method(*args, conn=conn, **kwargs)
        except Exception as e:
            print(f"LDAP Error {method.__name__}: {e}")
            return []

    return wrapper
