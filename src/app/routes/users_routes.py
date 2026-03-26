from fastapi import APIRouter, Depends, HTTPException, Query, status

from src.app.crud.users_crud import get_user, post_user
from src.app.schemas.users_schemas import UserFilter, UserSchema, UserTemplate

router = APIRouter()


@router.get("/get", response_model=list[UserSchema], response_model_exclude_none=True)
def get_user_api(
    filters: UserFilter = Depends(),
    limit: int = Query(50, ge=1, le=5000),
):
    query_params = filters.model_dump(exclude_none=True, exclude_unset=True)
    return get_user(filters=query_params, limit=limit)


@router.post("/post", response_model=UserSchema, status_code=status.HTTP_201_CREATED)
def post_user_api(
    template: UserTemplate,
    uid: str,
    mail: str,
    givenname: str,
    sn: str,
    password: str,
    ou: str = "",
):
    new_user = post_user(
        uid=uid,
        mail=mail,
        givenname=givenname,
        sn=sn,
        password=password,
        template=template,
        ou=ou,
    )

    if not new_user:
        raise HTTPException(
            status_code=400,
        )

    return new_user
