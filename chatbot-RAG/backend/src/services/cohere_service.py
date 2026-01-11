import asyncio
import cohere
from typing import List, Optional
from src.config.settings import settings
from src.core.exceptions import CohereAPIError
from src.core.logging import get_logger

logger = get_logger(__name__)


class CohereService:
    def __init__(self):
        self.client = cohere.Client(settings.cohere_api_key)
        self.model = settings.embedding_model

    async def embed_text(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts using Cohere's API
        """
        try:
            logger.info(f"Generating embeddings for {len(texts)} texts using model {self.model}")

            # Use asyncio to run the synchronous Cohere API call in a thread pool
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None,
                lambda: self.client.embed(
                    texts=texts,
                    model=self.model
                )
            )

            logger.info(f"Successfully generated embeddings for {len(response.embeddings)} texts")
            return [embedding for embedding in response.embeddings]

        except Exception as e:
            logger.error(f"Failed to generate embeddings: {str(e)}")
            raise CohereAPIError(f"Failed to generate embeddings: {str(e)}")

    async def embed_single_text(self, text: str) -> List[float]:
        """
        Generate embedding for a single text
        """
        logger.info(f"Generating embedding for single text of length {len(text)}")
        embeddings = await self.embed_text([text])
        return embeddings[0] if embeddings else []

    async def batch_embed_texts(self, texts: List[str], batch_size: Optional[int] = None) -> List[List[float]]:
        """
        Generate embeddings for texts in batches to handle large inputs
        """
        if batch_size is None:
            batch_size = settings.batch_size

        logger.info(f"Starting batch embedding for {len(texts)} texts with batch size {batch_size}")

        all_embeddings = []

        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            logger.info(f"Processing batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1}")
            batch_embeddings = await self.embed_text(batch)
            all_embeddings.extend(batch_embeddings)

        logger.info(f"Completed batch embedding for {len(all_embeddings)} texts")
        return all_embeddings

    async def get_model_info(self):
        """
        Get information about the current embedding model
        """
        try:
            logger.info(f"Getting model info for {self.model}")
            # Note: Cohere API doesn't have a direct model info endpoint
            # We'll return basic info based on the model name
            return {
                "model": self.model,
                "dimensions": 4096 if "large" in self.model.lower() else 1024,  # Approximate dimensions
                "provider": "Cohere"
            }
        except Exception as e:
            logger.error(f"Failed to get model info: {str(e)}")
            raise CohereAPIError(f"Failed to get model info: {str(e)}")