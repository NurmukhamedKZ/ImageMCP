from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="IMG_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    model_id: str = "black-forest-labs/FLUX.2-klein-4B"
    device: str = "cuda"
    low_vram: bool = True
    cache_dir: str = "./models"

    host: str = "0.0.0.0"
    port: int = 8765

    output_dir: Path = Path("./generated")
    default_width: int = 1024
    default_height: int = 1024
    default_steps: int = 4
    default_guidance: float = 1.0


settings = Settings()
settings.output_dir.mkdir(parents=True, exist_ok=True)
Path(settings.cache_dir).mkdir(parents=True, exist_ok=True)
