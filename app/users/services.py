from typing import Optional

import phonenumbers
from fastapi import HTTPException, Header

from app.core.security import UserToken


def get_user_id_by_authorization(
    authorization: str, raise_exception: bool = True
) -> Optional[int]:
    if not authorization or "Bearer " not in authorization:
        if raise_exception:
            raise HTTPException(status_code=401, detail="Unauthorized")
        return None
    token = authorization.split("Bearer ")[1]
    if not token:
        if raise_exception:
            raise HTTPException(status_code=401, detail="Unauthorized")
        return None
    try:
        user_id = int(UserToken().decode_token(token))
    except Exception:
        if raise_exception:
            raise HTTPException(status_code=401, detail="Invalid token")
        return None
    return user_id


def get_region_code_and_parse_and_format_number(
    phone_number: str, raise_exception: bool = True
) -> (str, phonenumbers.PhoneNumber, str):
    try:
        if phone_number[0] != "+":
            phone_number = f"+{phone_number}"
        parse_number = phonenumbers.parse(phone_number)
    except phonenumbers.phonenumberutil.NumberParseException:
        if raise_exception:
            raise HTTPException(status_code=400, detail="Invalid phone number")
        return None, None, None
    except KeyError:
        if raise_exception:
            raise HTTPException(status_code=400, detail="Invalid phone number")
        return None, None, None
    if not phonenumbers.is_valid_number(parse_number):
        if raise_exception:
            raise HTTPException(status_code=400, detail="Invalid phone number")
        return None, None, None
    format_number = phonenumbers.format_number(
        parse_number, phonenumbers.PhoneNumberFormat.E164
    )
    region_code = phonenumbers.region_code_for_number(parse_number)
    return region_code, parse_number, format_number
