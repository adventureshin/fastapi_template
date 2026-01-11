from random import randint

from fastapi import HTTPException

from app.core.clients.redis_client import redis_client
from app.users.services import get_region_code_and_parse_and_format_number
from app.core.utils.send_sms import NaverSMS
from app.core.utils.ip_utils import get_client_ip


IP_LIMIT = 50
IP_EXPIRE = 60 * 60
PHONE_NUMBER_LIMIT = 20
PHONE_NUMBER_EXPIRE = 60 * 60

ADMIN_PHONE_NUMBERS = {f"+821000000{str(i).zfill(3)}" for i in range(0, 99)}
ADMIN_PHONE_NUMBERS.add("+821088526938")


def make_verification_code():
    return str(randint(100000, 999999))


class PhoneNumberVerification:
    def __init__(self, request, phone_number: str):
        self.region_code, self.parse_number, self.format_number = (
            get_region_code_and_parse_and_format_number(phone_number)
        )
        self.request_ip = get_client_ip(request)

    def check_ip_count(self):
        ip_count = redis_client.get(f"{self.request_ip}_count")
        if not ip_count:
            redis_client.set(self.request_ip, 1, ex=IP_EXPIRE)
        else:
            ip_count = int(ip_count)
            if ip_count >= IP_LIMIT:
                raise HTTPException(status_code=429, detail="Too many requests")
            redis_client.set(self.request_ip, ip_count + 1, ex=IP_EXPIRE)

    def check_phone_number_count(self):
        phone_number_count = redis_client.get(f"{self.format_number}_count")
        if not phone_number_count:
            redis_client.set(self.format_number, 1, ex=PHONE_NUMBER_EXPIRE)
        else:
            phone_number_count = int(phone_number_count)
            if phone_number_count >= PHONE_NUMBER_LIMIT:
                raise HTTPException(status_code=429, detail="Too many requests")
            redis_client.set(
                self.format_number, phone_number_count + 1, ex=PHONE_NUMBER_EXPIRE
            )

    def set_verification_code(self, verification_code: str, expire=300):
        redis_client.set(self.format_number, verification_code, ex=expire)

    def get_verification_code(self):
        return redis_client.get(self.format_number)

    def send_verification_code(self):
        if self.format_number in ADMIN_PHONE_NUMBERS:
            verification_code = "000000"
            self.set_verification_code(verification_code)
            return verification_code
        verification_code = make_verification_code()
        if self.region_code == "KR":
            message = f"[CELEBRATE] 인증번호는 {verification_code} 입니다."
            country_code = "82"
        elif self.region_code == ["US", "CA"]:
            message = f"[CELEBRATE] Your verification code is {verification_code}."
            country_code = "1"
        else:
            raise HTTPException(status_code=400, detail="Unsupported region code")
        try:
            is_send, response = NaverSMS().send(
                message, self.parse_number.national_number, country_code
            )
        except Exception:
            raise HTTPException(
                status_code=500, detail="Failed to send verification code"
            )
        if not is_send:
            raise HTTPException(
                status_code=500, detail="Failed to send verification code"
            )
        self.set_verification_code(verification_code)
        return verification_code

    def check_verification_code(self, verification_code: str):
        saved_verification_code = self.get_verification_code()
        if not saved_verification_code:
            raise HTTPException(status_code=400, detail="Verification code is expired")
        if verification_code != saved_verification_code:
            raise HTTPException(status_code=400, detail="Invalid verification code")
        return True
