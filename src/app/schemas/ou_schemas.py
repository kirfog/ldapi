from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, FieldValidationInfo, field_validator


class ObjectClass(str, Enum):
    top = "top"
    unit = "organizationalUnit"
    dep = "gosaDepartment"


class OUSchema(BaseModel):
    model_config = ConfigDict(extra="allow")
    dn: str
    ou: str
    description: str | None = None
    objectClass: list[ObjectClass]

    @field_validator("*", mode="before")
    @classmethod
    def clean_ldap_data(cls, v: Any, info: FieldValidationInfo):
        list_fields = ["objectClass"]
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


class OUFilter(BaseModel):
    model_config = ConfigDict(extra="ignore")
    ou: str | None = None
    description: str | None = None
