import httpx
import asyncio

http_client = httpx.AsyncClient(trust_env=False)

if __name__ == "__main__":
    result = asyncio.run(http_client.get("http://localhost:18081/users/u1001/orders"))
    print(result.json())