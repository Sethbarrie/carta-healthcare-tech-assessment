import aiohttp
from typing import AsyncGenerator, Dict, List


class APIClient:
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
    
    async def get_export_detail(self, export_id: str) -> Dict:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{self.base_url}/api/export/{export_id}") as response:
                if response.status == 404:
                    raise ValueError(f"Export '{export_id}' not found")
                response.raise_for_status()
                data = await response.json()
                return data["data"]
    
    async def stream_download_data(self, export_id: str, download_id: str) -> AsyncGenerator[str, None]:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.base_url}/api/export/{export_id}/{download_id}/data"
            ) as response:
                response.raise_for_status()
                
                async for line in response.content:
                    line_str = line.decode('utf-8')
                    yield line_str
    
    async def get_download_metadata(self, export_id: str, download_id: str) -> Dict:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"{self.base_url}/api/export/{export_id}/{download_id}"
            ) as response:
                response.raise_for_status()
                data = await response.json()
                return data["data"]
