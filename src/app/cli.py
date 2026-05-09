import argparse
import asyncio
import secrets

from sqlalchemy import select

from app.core.security import hash_api_key
from app.db.session import AsyncSessionLocal
from app.models.api_key import ApiKey


async def create_api_key(name: str, raw_key: str, requests_per_minute: int) -> None:
    key_hash = hash_api_key(raw_key)
    async with AsyncSessionLocal() as db:
        existing = await db.scalar(select(ApiKey).where(ApiKey.key_hash == key_hash))
        if existing is not None:
            raise SystemExit("API key already exists")

        db.add(ApiKey(name=name, key_hash=key_hash, requests_per_minute=requests_per_minute))
        await db.commit()

    print(f"API key: {raw_key}")
    print(f"Key hash: {key_hash}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a development API key")
    parser.add_argument("--name", default="local-dev")
    parser.add_argument("--key", default=None)
    parser.add_argument("--requests-per-minute", type=int, default=10)
    args = parser.parse_args()

    raw_key = args.key or secrets.token_urlsafe(32)
    asyncio.run(create_api_key(args.name, raw_key, args.requests_per_minute))


if __name__ == "__main__":
    main()
