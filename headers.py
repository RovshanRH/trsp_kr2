# Задания 5.4-5.5
from typing import Annotated
from fastapi import APIRouter, Depends, Header, HTTPException, Response
from pydantic import BaseModel, Field, ValidationError, field_validator
from datetime import datetime
import re

router = APIRouter()


class CommonHeaders(BaseModel):
    user_agent: str = Field(alias="User-Agent")
    accept_language: str = Field(alias="Accept-Language")

    @field_validator("accept_language")
    @classmethod
    def validate_language(cls, value: str):
        pattern = r"^[A-Za-z]{2}-[A-Za-z]{2}(,[A-Za-z]{2}(?:-[A-Za-z]{2})?(;q=0(?:\.\d{1,3})?|;q=1(?:\.0{1,3})?)?)*$"
        if not re.fullmatch(pattern, value):
            raise ValueError("Invalid Accept-Language format")
        return value


def get_common_headers(
    user_agent: Annotated[str | None, Header()] = None,
    accept_language: Annotated[str | None, Header()] = None,
) -> CommonHeaders:
    if not user_agent or not accept_language:
        raise HTTPException(status_code=400, detail="Missing headers")

    try:
        return CommonHeaders(
            **{
                "User-Agent": user_agent,
                "Accept-Language": accept_language,
            }
        )
    except ValidationError:
        raise HTTPException(status_code=400, detail="Invalid Accept-Language format")


@router.get("/headers")
def headers(common_headers: Annotated[CommonHeaders, Depends(get_common_headers)]):
    return {
        "User-Agent": common_headers.user_agent,
        "Accept-Language": common_headers.accept_language
    }


@router.get("/info")
def info(
        response: Response,
        common_headers: Annotated[CommonHeaders, Depends(get_common_headers)]
):
    response.headers["X-Server-Time"] = datetime.utcnow().isoformat()

    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": common_headers.user_agent,
            "Accept-Language": common_headers.accept_language
        }
    }