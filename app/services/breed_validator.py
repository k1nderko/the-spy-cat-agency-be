import httpx
from typing import List, Optional
from app.config import settings


class BreedValidator:
    _cached_breeds: Optional[List[str]] = None
    
    @classmethod
    async def get_valid_breeds(cls) -> List[str]:
        """Fetch and cache valid cat breeds from TheCatAPI"""
        if cls._cached_breeds is not None:
            return cls._cached_breeds
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(settings.cat_api_url)
                response.raise_for_status()
                breeds_data = response.json()
                cls._cached_breeds = [breed.get("name", "").strip() for breed in breeds_data if breed.get("name")]
                return cls._cached_breeds
        except httpx.RequestError as e:
            raise ValueError(f"Unable to validate breed: {str(e)}")
        except Exception as e:
            raise ValueError(f"Error validating breed: {str(e)}")
    
    @classmethod
    async def validate_breed(cls, breed: str) -> bool:
        """Validate if a breed exists in TheCatAPI"""
        valid_breeds = await cls.get_valid_breeds()
        breed_lower = breed.strip().lower()
        return any(b.lower() == breed_lower for b in valid_breeds)
    
    @classmethod
    def clear_cache(cls):
        """Clear the cached breeds (useful for testing or refresh)"""
        cls._cached_breeds = None
