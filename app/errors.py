from fastapi import HTTPException
from googleapiclient.errors import HttpError


def raise_for_http_error(e: HttpError) -> None:
    status = e.resp.status if e.resp else 500
    raise HTTPException(status, str(e))
