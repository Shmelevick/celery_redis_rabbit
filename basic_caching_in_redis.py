from typing import Any, Annotated

import uvicorn
import redis.asyncio as redis
import asyncpg
import pickle

from fastapi import FastAPI, Query


app = FastAPI()


async def connect_to_postgres() -> asyncpg.Connection:
    conn = await asyncpg.connect(
        database="postgres",
        user="postgres",
        password="password",
        port=5045,
        host="localhost",
    )
    return conn


def connect_to_redis() -> redis.Redis:
    return redis.Redis(host="localhost", port=6379, db=0)


async def get_data_from_postgres(conn: asyncpg.Connection, key: str) -> dict | None:
    result = await conn.fetchrow("select * from users where name = $1", key)
    if result:
        return dict(result)
    return None


async def cache_data_in_redis(redis_conn: redis.Redis, key: str, data: Any) -> None:
    await redis_conn.set(key, pickle.dumps(data))
    print(f"Added data '{data}' to cache")


async def get_data_from_redis(redis_conn: redis.Redis, key: str) -> Any | None:
    cached_data_bytes = await redis_conn.get(key)
    if cached_data_bytes:
        cached_data = pickle.loads(cached_data_bytes)
        print(f"{cached_data=}")
        return cached_data
    print("No cached data!")
    return None


async def get_data(
    conn_pg: asyncpg.Connection, conn_redis: redis.Redis, key: str
) -> Any | None:
    cached_data = await get_data_from_redis(conn_redis, key)
    if cached_data:
        return cached_data
    data_db: dict | None = await get_data_from_postgres(conn_pg, key)
    if data_db:
        print(f"Got data from DB! {data_db=}")
        await cache_data_in_redis(conn_redis, key, data_db)
        return data_db
    print(f"There is no data with the key '{key}' in db or cache")
    return None


async def create_data(conn_pg: asyncpg.Connection, name: str, age: int) -> None:
    await conn_pg.execute("insert into users(name, age) values ($1, $2)", name, age)


@app.get("/get_user")
async def get_user(name: Annotated[str, Query(...)]):
    pg_conn = await connect_to_postgres()
    try:
        return await get_data(pg_conn, connect_to_redis(), name)
    finally:
        await pg_conn.close()


@app.post("/create_user")
async def create_user(
    name: Annotated[str, Query(...)], age: Annotated[int, Query(...)]
):
    pg_conn = await connect_to_postgres()
    user_already_in_db = await get_data(pg_conn, connect_to_redis(), name)
    if user_already_in_db:
        return {"user_already_there"}
    await create_data(pg_conn, name, age)
    return {"succes": "ok"}


if __name__ == "__main__":
    uvicorn.run("basic_caching_in_redis:app", host="localhost", port=8000, reload=True)
