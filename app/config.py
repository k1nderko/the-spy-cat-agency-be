from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite:///./spy_cat_agency.db"
    cat_api_url: str = "https://api.thecatapi.com/v1/breeds"
    
    class Config:
        env_file = ".env"


settings = Settings()
