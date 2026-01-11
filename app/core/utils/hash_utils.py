import base64
import os


def generate_url_safe_string(
    length: int,
):
    return base64.urlsafe_b64encode(os.urandom(length)).decode("utf-8")[0:length]
