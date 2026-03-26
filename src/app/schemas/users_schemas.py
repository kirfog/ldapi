from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, FieldValidationInfo, field_validator


class ObjectClass(str, Enum):
    top = "top"
    person = "person"
    org_person = "organizationalPerson"
    inet_org = "inetOrgPerson"
    posix = "posixAccount"
    shadow = "shadowAccount"
    gosa = "gosaAccount"
    gosa_mail = "gosaMailAccount"
    samba = "sambaSamAccount"


class UserTemplate(str, Enum):
    user = "user"
    sambauser = "sambauser"


class UserSchema(BaseModel):
    model_config = ConfigDict(extra="allow")
    dn: str
    uid: str
    cn: str
    givenName: str | None = None
    sn: str | None = None
    mail: str | None = None
    userPassword: str
    objectClass: list[ObjectClass]

    uidNumber: int | None = None
    gidNumber: int | None = None
    homeDirectory: str | None = None
    loginShell: str | None = None

    gosaMailServer: str | None = None
    gosaMailDeliveryMode: str | None = None
    gosaMailAlternateAddress: list[str] | str | None = None

    sambaSID: str | None = None
    sambaNTPassword: str | None = None
    sambaLMPassword: str | None = None
    sambaPwdLastSet: int | None = None

    postalAddress: str | None = None
    homePostalAddress: str | None = None

    @field_validator("*", mode="before")
    @classmethod
    def clean_ldap_data(cls, v: Any, info: FieldValidationInfo):
        list_fields = ["objectClass", "gosaMailAlternateAddress"]
        if isinstance(v, list):
            if info.field_name in list_fields:
                return [i.decode("utf-8") if isinstance(i, bytes) else i for i in v]
            if len(v) == 1:
                v = v[0]
            elif len(v) == 0:
                return None
        if isinstance(v, bytes):
            return v.decode("utf-8", errors="ignore")
        if isinstance(v, str) and not v.strip():
            return None
        return v


class UserFilter(BaseModel):
    model_config = ConfigDict(extra="ignore")
    uid: str | None = None
    cn: str | None = None
    mail: str | None = None
    givenName: str | None = None
    sn: str | None = None
