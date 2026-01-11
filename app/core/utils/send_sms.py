import base64
import hashlib
import hmac
import json
import time
import urllib.request

from twilio.rest import Client

from app.core.config import settings


class NaverSMS:
    def __init__(self):
        self.access_key = settings.NAVER_SMS_ACCESS_KEY
        self.secret_key = settings.NAVER_SMS_SECRET_KEY
        self.service_id = settings.NAVER_SMS_SERVICE_ID
        self.phone_number = settings.NAVER_SMS_PHONE_NUMBER

    def make_signature(self, string):
        secret_key = bytes(self.secret_key, "UTF-8")
        string = bytes(string, "UTF-8")
        string_hmac = hmac.new(secret_key, string, digestmod=hashlib.sha256).digest()
        string_base64 = base64.b64encode(string_hmac).decode("UTF-8")
        return string_base64

    def send(self, message, to_number, country_code="82"):
        # 현재 시간
        timestamp = str(int(time.time() * 1000))

        # 요청 URL
        url = "https://sens.apigw.ntruss.com"
        uri = "/sms/v2/services/{}/messages".format(self.service_id)
        api_url = url + uri

        # 헤더 정보
        headers = {
            "Content-Type": "application/json; charset=utf-8",
            "x-ncp-apigw-timestamp": timestamp,
            "x-ncp-iam-access-key": self.access_key,
            "x-ncp-apigw-signature-v2": self.make_signature(
                "POST" + " " + uri + "\n" + timestamp + "\n" + self.access_key
            ),
        }
        # 메시지 정보
        body = {
            "type": "SMS",
            "contentType": "COMM",
            "countryCode": country_code,
            "from": self.phone_number,
            "content": message,
            "messages": [{"to": to_number}],
        }

        body = json.dumps(body)

        # API 요청
        req = urllib.request.Request(
            api_url, data=body.encode("utf-8"), headers=headers
        )
        res = urllib.request.urlopen(req)
        rescode = res.getcode()

        if rescode == 202:
            return True, "SMS 발송 성공"
        else:
            return False, "SMS 발송 실패. 에러코드 : " + rescode


class TwilioSMS:
    def __init__(self):
        self.account_sid = settings.TWILIO_ACCOUNT_SID
        self.auth_token = settings.TWILIO_AUTH_TOKEN
        self.phone_number = settings.TWILIO_PHONE_NUMBER

    def send(self, message, to_number):
        client = Client(self.account_sid, self.auth_token)
        response = client.messages.create(
            from_=self.phone_number, to=to_number, body=message
        )
        return True, response
