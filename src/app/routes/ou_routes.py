from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.app.crud.ou_crud import get_ou, post_ou
from src.app.schemas.ou_schemas import OUFilter, OUSchema

router = APIRouter()


@router.get("/get", response_model=list[OUSchema], response_model_exclude_none=True)
def get_ou_api(
    filters: OUFilter = Depends(),
    limit: int = Query(50, ge=1, le=5000),
):
    query_params = filters.model_dump(exclude_none=True, exclude_unset=True)
    return get_ou(filters=query_params, limit=limit)


@router.post("/post", response_model=OUSchema, status_code=status.HTTP_201_CREATED)
def post_ou_api(
    ou: str,
    description: str = "",
    parent_dn: str = "",
):
    new_ou = post_ou(
        ou=ou,
        description=description,
        parent_dn=parent_dn,
    )

    if not new_ou:
        raise HTTPException(
            status_code=400,
        )

    return new_ou
