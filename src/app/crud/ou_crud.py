from ldap3 import SUBTREE, Connection

from src.app.config import settings
from src.app.ldap import with_ldap_connection
from src.app.schemas.ou_schemas import OUSchema


@with_ldap_connection
def get_ou(
    filters: dict = None, limit: int = 50, *, conn: Connection
) -> list[OUSchema]:
    if not filters:
        ldap_filter = "(objectClass=organizationalUnit)"
    else:
        filter_parts = []
        for key, value in filters.items():
            val = f"{value}*" if isinstance(value, str) else value
            filter_parts.append(f"({key}={val})")

        ldap_filter = f"(&(objectClass=organizationalUnit){''.join(filter_parts)})"

    entries = conn.extend.standard.paged_search(
        search_base=settings.SEARCH_BASE,
        search_filter=ldap_filter,
        search_scope=SUBTREE,
        attributes="*",
        paged_size=100,
        generator=True,
    )

    ous = []
    for entry in entries:
        if len(ous) >= limit:
            break

        if "attributes" not in entry:
            continue

        try:
            data = dict(entry["attributes"])
            data["dn"] = entry["dn"]
            if isinstance(data.get("ou"), list):
                data["ou"] = data["ou"][0]

            ous.append(OUSchema(**data))
        except Exception as e:
            print(f"Validation error: {e}")

    return ous


@with_ldap_connection
def post_ou(
    ou: str, description: str, parent_dn: str = None, *, conn: Connection
) -> bool:
    if parent_dn:
        new_ou_dn = f"ou={ou},{parent_dn}"
    else:
        new_ou_dn = f"ou={ou},{settings.SEARCH_BASE}"

    attrs = {
        "ou": ou,
        "description": description,
    }

    object_class = ["top", "organizationalUnit", "gosaDepartment"]

    success = conn.add(dn=new_ou_dn, object_class=object_class, attributes=attrs)

    if success:

        conn.add(
            dn=f"ou=people,{new_ou_dn}",
            object_class=["organizationalUnit"],
            attributes={"ou": "people", "description": f"Users of {ou}"},
        )

        conn.add(
            dn=f"ou=groups,{new_ou_dn}",
            object_class=["organizationalUnit"],
            attributes={"ou": "groups", "description": f"Groups of {ou}"},
        )

        return OUSchema(
            dn=new_ou_dn, ou=ou, description=description, objectClass=object_class
        )

    print(f"LDAP Error: {conn.result}")
    return None
