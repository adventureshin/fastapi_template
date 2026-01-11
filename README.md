# FASTAPI TEMPLATE BY DEVSHIN

## Features
- FastAPI
- Pydantic parsed camel case
- Redis
- Phone Number Verification (Twilio, SENS)
- AWS Client for s3
- JWT Authentication

## ENV
- .env
```
ENVIROMENT
PRIVATE_KEY

# DB Connection
POSTGRES_SERVER
POSTGRES_USER
POSTGRES_PASSWORD
POSTGRES_DB

# Redis Connection
REDIS_HOST
REDIS_PORT

# AWS Configs
AWS_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY
AWS_REGION_NAME
AWS_BUCKET_NAME
AWS_CLOUDFRONT_URL
```


## Create PRIVATE_KEY
```bash
openssl genpkey -algorithm Ed25519 -out private_key.pem
```


## Run
```bash
pip install -r requirements.txt
alembic revision --autogenerate -m "init"
alembic upgrade head
uvicorn app.main:app --reload
```