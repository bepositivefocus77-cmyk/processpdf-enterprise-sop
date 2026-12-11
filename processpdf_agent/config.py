import os
import logging
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=os.environ.get("LOG_LEVEL", "INFO"),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)


def _require(name: str) -> str:
    value = os.environ.get(name)

    if not value:
        raise RuntimeError(
            f"Missing required environment variable: {name}"
        )

    return value


@dataclass(frozen=True)
class Settings:
    # Required APIs for Stable MVP
    groq_api_key: str
    serper_api_key: str

    # Groq model
    groq_model: str = os.environ.get(
        "GROQ_MODEL",
        "openai/gpt-oss-120b"
    )

    # Research settings
    max_search_queries: int = int(
        os.environ.get("MAX_SEARCH_QUERIES", "5")
    )

    max_results_per_query: int = int(
        os.environ.get("MAX_RESULTS_PER_QUERY", "3")
    )

    # Quality settings
    quality_pass_score: int = int(
        os.environ.get("QUALITY_PASS_SCORE", "80")
    )

    max_refine_attempts: int = int(
        os.environ.get("MAX_REFINE_ATTEMPTS", "2")
    )

    # Output
    assets_dir: str = os.environ.get(
        "ASSETS_DIR",
        "processpdf_assets"
    )


def load_settings() -> Settings:

    return Settings(
        groq_api_key=_require("GROQ_API_KEY"),
        serper_api_key=_require("SERPER_API_KEY"),
    )