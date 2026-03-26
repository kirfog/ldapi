import base64
import hashlib
import os
from datetime import datetime

from ldap3 import MODIFY_REPLACE, SUBTREE, Connection
from passlib.hash import nthash

from src.app.config import settings
from src.app.ldap import with_ldap_connection
from src.app.schemas.users_schemas import UserSchema, UserTemplate


@with_ldap_connection
def get_user(filters: dict, limit: int = 50, *, conn: Connection) -> list[UserSchema]:
    if not filters:
        ldap_filter = "(uid=*)"
    else:
        filter_parts = []
        for key, value in filters.items():
            if isinstance(value, str):
                filter_parts.append(f"({key}={value}*)")
            else:
                filter_parts.append(f"({key}={value})")

        ldap_filter = f"(&{''.join(filter_parts)})" if filter_parts else "(uid=*)"

    entries = conn.extend.standard.paged_search(
        search_base=settings.SEARCH_BASE,
        search_filter=ldap_filter,
        search_scope=SUBTREE,
        attributes="*",
        paged_size=100,
        generator=True,
    )

    users = []
    for entry in entries:
        if len(users) >= limit:
            break

        if "attributes" not in entry:
            continue

        try:
            data = dict(entry["attributes"])
            data["dn"] = entry["dn"]
            users.append(UserSchema(**data))
        except Exception as e:
            print(f"Validation error: {e}")

    return users


def get_ssha_hash(password: str) -> str:
    salt = os.urandom(4)
    h = hashlib.sha1(password.encode("utf-8"))
    h.update(salt)
    ssha = base64.b64encode(h.digest() + salt).decode("utf-8")
    return f"{{SSHA}}{ssha}"


def get_nt_hash(password: str) -> str:
    return nthash.hash(password).upper()


@with_ldap_connection
def post_user(
    uid: str,
    mail: str,
    givenname: str,
    sn: str,
    password: str,
    template: UserTemplate = UserTemplate.user,
    ou: str = None,
    *,
    conn: Connection,
) -> UserSchema | None:
    cn = f"{givenname} {sn}"

    if ou:
        user_dn = f"cn={cn},ou=people,ou={ou},{settings.SEARCH_BASE}"
    else:
        user_dn = f"cn={cn},ou=people,{settings.SEARCH_BASE}"

    object_classes = [
        "top",
        "person",
        "organizationalPerson",
        "inetOrgPerson",
        "posixAccount",
        "shadowAccount",
        "gosaAccount",
        "gosaMailAccount",
    ]

    attrs = {
        "uid": uid,
        "givenName": givenname,
        "sn": sn,
        "cn": cn,
        "userPassword": get_ssha_hash(password),
        "homeDirectory": f"/home/{uid}",
        "loginShell": "/bin/bash",
        "uidNumber": 1000,
        "gidNumber": 1000,
        "mail": mail,
        "gosaMailServer": settings.GOSA_MAIL,
        "gosaMailDeliveryMode": "[L]",
    }

    if template == UserTemplate.sambauser:
        object_classes.append("sambaSamAccount")
        user_rid = 1000
        attrs.update(
            {
                "sambaSID": f"{settings.SAMBA_SID}-{user_rid}",
                "sambaAcctFlags": "[U          ]",
                "sambaNTPassword": get_nt_hash(password),
                "sambaLMPassword": "abunchofinvalidjunk!",
                "sambaPwdLastSet": int(datetime.now().timestamp()),
                "sambaPrimaryGroupSID": f"{settings.SAMBA_SID}-513",
            }
        )

    success = conn.add(dn=user_dn, object_class=object_classes, attributes=attrs)

    if success:
        conn.search(
            search_base=user_dn, search_filter="(objectClass=*)", attributes="*"
        )
        if conn.entries:
            entry = conn.entries[0]
            data = dict(entry.entry_attributes_as_dict)
            data["dn"] = entry.entry_dn
            return UserSchema(**data)

    print(f"LDAP Error: {conn.result}")
    return None


@with_ldap_connection
def set_ldap_password(uid: str, new_password: str, *, conn: Connection) -> bool:
    nt_hash = get_nt_hash(new_password)
    user_password = get_ssha_hash(new_password)

    search_filter = f"(uid={uid})"
    conn.search(
        search_base=settings.SEARCH_BASE,
        search_scope=SUBTREE,
        search_filter=search_filter,
        attributes="*",
    )
    if not conn.entries:
        return False
    user_dn = conn.entries[0].entry_dn
    changes = {
        "userPassword": [(MODIFY_REPLACE, [user_password])],
        "sambaNTPassword": [(MODIFY_REPLACE, [nt_hash])],
        "sambaPwdLastSet": [(MODIFY_REPLACE, [int(datetime.now().timestamp())])],
    }
    return conn.modify(user_dn, changes)
