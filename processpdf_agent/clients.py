import logging
from typing import Any

from groq import Groq
import requests

from .config import Settings

logger = logging.getLogger(__name__)


class Clients:
    """
    API clients used by the Stable MVP.

    Stable MVP:
    - Groq -> planning, tutorial writing, quality/refinement
    - Serper -> web research

    Not used:
    - Gemini
    - Pinecone
    - YouTube
    """

    def __init__(self, settings: Settings):
        self.settings = settings

        # -------------------------
        # Groq
        # -------------------------
        self.groq = Groq(
            api_key=settings.groq_api_key
        )

        # -------------------------
        # Serper
        # -------------------------
        self.serper_api_key = settings.serper_api_key
        self.serper_url = "https://google.serper.dev/search"

        logger.info("Clients initialized successfully")
        logger.info(
            "Groq model: %s",
            settings.groq_model
        )

    # ============================================================
    # GROQ
    # ============================================================

    def groq_invoke(
        self,
        prompt: str,
        system_prompt: str = "",
        temperature: float = 0.2,
        max_tokens: int = 6000,
    ) -> str:
        """
        Send a prompt to Groq and return plain text.
        """

        messages = []

        if system_prompt:
            messages.append(
                {
                    "role": "system",
                    "content": system_prompt,
                }
            )

        messages.append(
            {
                "role": "user",
                "content": prompt,
            }
        )

        logger.info("Calling Groq...")

        response = self.groq.chat.completions.create(
            model=self.settings.groq_model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )

        content = response.choices[0].message.content

        if not content:
            raise RuntimeError(
                "Groq returned an empty response."
            )

        logger.info(
            "Groq response received: %d characters",
            len(content),
        )

        return content.strip()

    # ============================================================
    # SERPER
    # ============================================================

    def research_web(
        self,
        query: str,
        num_results: int = 3,
    ) -> list[dict[str, Any]]:
        """
        Search the web using Serper.

        Returns normalized results:
        [
            {
                "title": "...",
                "url": "...",
                "snippet": "..."
            }
        ]
        """

        if not query.strip():
            return []

        logger.info(
            "Searching web: %s",
            query
        )

        headers = {
            "X-API-KEY": self.serper_api_key,
            "Content-Type": "application/json",
        }

        payload = {
            "q": query,
            "num": num_results,
        }

        try:
            response = requests.post(
                self.serper_url,
                headers=headers,
                json=payload,
                timeout=30,
            )

            response.raise_for_status()

            data = response.json()

        except requests.RequestException as exc:
            logger.error(
                "Serper request failed: %s",
                exc,
            )
            raise RuntimeError(
                f"Serper web research failed: {exc}"
            ) from exc

        results = []

        for item in data.get("organic", []):
            url = item.get("link", "").strip()

            if not url:
                continue

            results.append(
                {
                    "title": item.get(
                        "title",
                        ""
                    ).strip(),
                    "url": url,
                    "snippet": item.get(
                        "snippet",
                        ""
                    ).strip(),
                }
            )

        logger.info(
            "Serper returned %d results",
            len(results),
        )

        return results