import io
import os
from typing import List
from urllib.parse import urljoin

import boto3
import pillow_avif  # noqa
from PIL import Image
from botocore.exceptions import ClientError
from fastapi import UploadFile
from starlette.datastructures import UploadFile as StarletteUploadFile

from app.core.config import settings


def compress_image(
    image_content: UploadFile | Image.Image | bytes,
    quality: int = 100,
    image_format: str = "jpeg",
) -> io.BytesIO:
    if image_format not in ["avif", "png", "jpg", "jpeg", "webp"]:
        raise Exception(f"Not supported image format: {image_format}")
    if isinstance(image_content, UploadFile) or isinstance(
        image_content, StarletteUploadFile
    ):
        image_content = image_content.file.read()
        img = Image.open(io.BytesIO(image_content))
    elif isinstance(image_content, bytes):
        img = Image.open(io.BytesIO(image_content))
    else:
        img = image_content
    if img.mode == "RGBA" and image_format in ["jpg", "jpeg"]:
        img = img.convert("RGB")
    output_image = io.BytesIO()
    img.save(output_image, format=image_format, quality=quality)
    output_image.seek(0)
    return output_image


class AWSClient:
    def __init__(self):
        self.client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION_NAME,
        )
        self.bucket_name = settings.AWS_BUCKET_NAME
        self.cloudfront_url = settings.AWS_CLOUDFRONT_URL

    def upload_file(self, key: str, file: io.BytesIO, content_type: str):
        self.client.put_object(
            Bucket=self.bucket_name,
            Key=key,
            Body=file,
            ContentType=content_type,
        )
        return self.get_file_url(key=key)

    def delete_file(self, key: str):
        self.client.delete_object(Bucket=self.bucket_name, Key=key)

    def get_file_url(self, key: str):
        return urljoin(
            f"https://{self.bucket_name}.s3.ap-northeast-2.amazonaws.com/", key
        )

    def check_file_exists(self, key: str):
        try:
            self.client.head_object(Bucket=self.bucket_name, Key=key)
            return True
        except ClientError:
            return False

    def get_file_cloudfront_url(self, key: str):
        return urljoin(self.cloudfront_url, key)

    def get_file(self, key: str = None, url: str = None):
        if url:
            cloudfront_url = urljoin(self.cloudfront_url, "/")
            key = url.replace(cloudfront_url, "")
        return self.client.get_object(Bucket=self.bucket_name, Key=key)["Body"]

    def make_presigned_post(
        self,
        key: str,
        content_type: str,
        expiration: int = 60 * 5,
        size_range: List[int] = None,
    ) -> dict:
        conditions = []
        if size_range:
            conditions.append(["content-length-range", size_range[0], size_range[1]])
        url_dict = self.client.generate_presigned_post(
            Bucket=self.bucket_name,
            Key=key,
            Fields={"Content-Type": content_type},
            Conditions=conditions,
            ExpiresIn=expiration,
        )
        return url_dict

    def compress_and_upload_file(
        self,
        unique_key: int | str,
        content_type: str,
        filename: str,
        image: UploadFile | Image.Image,
        parent_id: int = None,
    ):
        download_image = compress_image(
            image_content=image,
            quality=100,
            image_format="jpeg",
        )
        if isinstance(image, UploadFile) or isinstance(image, StarletteUploadFile):
            image.file.seek(0)
        thumbnail_image = compress_image(
            image_content=image,
            quality=60,
            image_format="jpeg",
        )
        filename = os.path.splitext(filename)[0]
        image_key = (
            f"{content_type}/{unique_key}/{parent_id}/{filename}.jpeg"
            if parent_id
            else f"{content_type}/{unique_key}/{filename}.jpeg"
        )
        thumbnail_jpg_key = (
            f"{content_type}/{unique_key}/{parent_id}/thumbnail/{filename}.jpeg"
            if parent_id
            else f"{content_type}/{unique_key}/thumbnail/{filename}.jpeg"
        )

        self.upload_file(
            key=image_key,
            file=download_image,
            content_type="image/jpeg",
        )

        self.upload_file(
            key=thumbnail_jpg_key,
            file=thumbnail_image,
            content_type="image/jpeg",
        )
        return image_key, thumbnail_jpg_key


aws_client = AWSClient()
