import asyncio
import logging
import time
from io import BytesIO

from PIL import Image
from transformers import pipeline

logger = logging.getLogger(__name__)


class ImageClassifier:
    def __init__(self, model_name: str, top_k: int = 5) -> None:
        self.model_name = model_name
        self.top_k = top_k
        logger.info("Loading HuggingFace model '%s'...", self.model_name)
        start = time.perf_counter()
        self._pipeline = pipeline(
            "image-classification",
            model=self.model_name,
            top_k=top_k,
        )
        elapsed = time.perf_counter() - start
        logger.info("Model '%s' loaded in %.1fs.", self.model_name, elapsed)
        self.semaphore = asyncio.Semaphore(2)

    def _predict_sync(self, image_bytes: bytes) -> list[dict]:
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
        return self._pipeline(image)

    async def predict(self, image_bytes: bytes) -> list[dict]:
        async with self.semaphore:
            return await asyncio.to_thread(self._predict_sync, image_bytes)
