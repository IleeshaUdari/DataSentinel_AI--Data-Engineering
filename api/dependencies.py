import os
import secrets
from functools import lru_cache
from fastapi import Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from config import make_engine, make_session_factory

key_header = APIKeyHeader(name='X-API-Key', auto_error=False)

@lru_cache(maxsize=1)
def session_factory():
    return make_session_factory(make_engine())

def get_db():
    with session_factory()() as session:
        yield session

def require_api_key(key: str | None = Security(key_header)):
    expected = os.getenv('API_KEY')
    if not expected:
        raise HTTPException(status_code=503, detail='API key not configured')
    if not key or not secrets.compare_digest(key, expected):
        raise HTTPException(status_code=401, detail='Invalid API key')
    return True
