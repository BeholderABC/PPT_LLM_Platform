"""
Image Generator Module
Supports multiple image generation backends including NanoBanana and OpenAI-compatible APIs.
"""

import base64
import io
import time
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import Optional, List, Dict, Any
from pathlib import Path
from PIL import Image
from config import Config


def _make_retry_session(total_retries: int = 3) -> requests.Session:
    """Create a requests Session with retry on SSL and connection errors."""
    session = requests.Session()
    retry = Retry(
        total=total_retries,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST"]
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


class BaseImageGenerator:
    """Base class for image generators."""

    def __init__(self):
        self._last_error: Optional[str] = None

    @property
    def last_error(self) -> Optional[str]:
        """The last error message, if any. Cleared on success."""
        return self._last_error

    def generate_image(
        self,
        prompt: str,
        negative_prompt: str = "",
        width: int = 1024,
        height: int = 1024,
        style: str = "professional",
        **kwargs
    ) -> Optional[Image.Image]:
        """Generate a single image from a text prompt."""
        raise NotImplementedError

    def generate_slide_images(
        self,
        slide_titles: List[str],
        slide_contents: List[List[str]],
        theme: str = "business",
        **kwargs
    ) -> List[Optional[Image.Image]]:
        """Generate images for multiple slides in batch."""
        images = []
        for i, (title, content) in enumerate(zip(slide_titles, slide_contents)):
            prompt = self._build_slide_prompt(title, content, theme, i)
            img = self.generate_image(prompt, **kwargs)
            images.append(img)
        return images

    def _build_slide_prompt(
        self,
        title: str,
        content: List[str],
        theme: str,
        index: int
    ) -> str:
        """Build an image generation prompt from slide content."""
        if not content:
            content_summary = title
        elif len(content) <= 3:
            content_summary = "; ".join(content)
        else:
            selected = [content[0]]
            if len(content) > 4:
                mid_indices = [len(content) // 2]
                for mi in mid_indices:
                    if content[mi] not in selected:
                        selected.append(content[mi])
            selected.append(content[-1])
            content_summary = "; ".join(selected)

        return (
            f"Professional presentation slide illustration. "
            f"Slide title: {title}. "
            f"Content themes: {content_summary}. "
            f"Style: {theme}, clean, modern, suitable for a business presentation. "
            f"High quality, well-composed, professional graphic design. "
            f"No text or labels in the image."
        )


class NanoBananaGenerator(BaseImageGenerator):
    """
    Image generator using NanoBanana via imini.ai async task API.

    Flow:
      1. POST /imini/router/v1/images/generate → { "task_id": "..." }
      2. Poll GET /imini/router/v1/images/tasks/{task_id} until status=succeeded
      3. Download image from returned URL
    """

    DEFAULT_BASE_URL = "https://openapi.imini.ai"
    DEFAULT_MODEL = "google/nano-banana-2"
    POLL_INTERVAL = 2       # seconds between polls
    POLL_TIMEOUT = 300      # max total wait seconds

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ):
        super().__init__()
        self.api_key = api_key or Config.IMAGE_GEN_API_KEY
        raw_url = base_url or Config.IMAGE_GEN_BASE_URL or self.DEFAULT_BASE_URL
        self.base_url = raw_url.rstrip("/")
        self.model = model or Config.IMAGE_GEN_MODEL or self.DEFAULT_MODEL

        # Normalize: if base_url already contains the API path, use it as-is;
        # otherwise treat it as a root and construct the full path.
        if "/imini/router" in self.base_url:
            self._api_root = self.base_url
        else:
            self._api_root = self.base_url + "/imini/router"

        # Session with retry for flaky SSL connections
        self._session = _make_retry_session(total_retries=3)

    def generate_image(
        self,
        prompt: str,
        negative_prompt: str = "",
        width: int = 1024,
        height: int = 1024,
        style: str = "professional",
        **kwargs
    ) -> Optional[Image.Image]:
        """Submit async task → poll → download. Falls back on failure."""
        if not self.api_key:
            self._last_error = "API key is not configured"
            print(f"[NanoBanana] {self._last_error}, using fallback image")
            return self._generate_fallback_image(prompt, width, height)

        try:
            # Step 1: Submit generation task
            task_id = self._submit_task(prompt, width, height)
            if not task_id:
                return self._generate_fallback_image(prompt, width, height)

            # Step 2: Poll until complete
            image_url = self._poll_task(task_id)
            if not image_url:
                return self._generate_fallback_image(prompt, width, height)

            # Step 3: Download image with manual retry for CDN IncompleteRead
            download_retries = 3
            for attempt in range(download_retries):
                try:
                    img_response = self._session.get(image_url, timeout=60)
                    if img_response.status_code == 200:
                        self._last_error = None
                        return Image.open(io.BytesIO(img_response.content))
                    else:
                        self._last_error = f"Image download failed: HTTP {img_response.status_code}"
                        print(f"[NanoBanana] {self._last_error}")
                except Exception as dl_err:
                    if attempt < download_retries - 1:
                        wait = (attempt + 1) * 2
                        print(f"[NanoBanana] Download attempt {attempt+1} failed: {dl_err}, retrying in {wait}s...")
                        time.sleep(wait)
                    else:
                        raise dl_err

            return self._generate_fallback_image(prompt, width, height)

        except Exception as e:
            self._last_error = str(e)
            print(f"[NanoBanana] Generation failed: {e}")
            return self._generate_fallback_image(prompt, width, height)

    def _submit_task(self, prompt: str, width: int, height: int) -> Optional[str]:
        """Submit image generation task, return task_id."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        aspect = "16:9" if width > height else "1:1"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "aspect_ratio": aspect,
            "resolution": "512"
        }

        print(payload)

        try:
            resp = self._session.post(
                f"{self._api_root}/v1/images/generate",
                headers=headers,
                json=payload,
                timeout=30
            )
            print(f"[NanoBanana] Submit status={resp.status_code} body={resp.text[:300]}")
            if resp.status_code == 200:
                data = resp.json()
                task_id = data.get("task_id")
                if task_id:
                    print(f"[NanoBanana] Task submitted: {task_id}")
                    return task_id
                else:
                    self._last_error = f"No task_id in response: {data}"
                    print(f"[NanoBanana] {self._last_error}")
                    return None
            else:
                error_msg = ""
                try:
                    err_data = resp.json()
                    error_msg = err_data.get("error", {}).get("message", resp.text[:200])
                except Exception:
                    error_msg = resp.text[:200]
                self._last_error = f"API error {resp.status_code}: {error_msg}"
                print(f"[NanoBanana] {self._last_error}")
                return None
        except Exception as e:
            self._last_error = str(e)
            print(f"[NanoBanana] Submit error: {e}")
            return None

    def _poll_task(self, task_id: str) -> Optional[str]:
        """Poll task status until succeeded or timeout. Returns image URL."""
        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }
        elapsed = 0

        while elapsed < self.POLL_TIMEOUT:
            try:
                resp = self._session.get(
                    f"{self._api_root}/v1/images/tasks/{task_id}",
                    headers=headers,
                    timeout=15
                )
                if resp.status_code == 200:
                    data = resp.json()
                    status = data.get("status", "")
                    print(f"[NanoBanana] Poll {task_id}: status={status} (elapsed={elapsed}s)")

                    if status == "succeeded":
                        images = data.get("images", [])
                        if images and images[0].get("url"):
                            return images[0]["url"]
                        else:
                            self._last_error = f"No image URL in response: {data}"
                            print(f"[NanoBanana] {self._last_error}")
                            return None

                    elif status in ("failed", "cancelled"):
                        error = data.get("error", "unknown error")
                        self._last_error = f"Task {task_id} {status}: {error}"
                        print(f"[NanoBanana] {self._last_error}")
                        return None

                else:
                    print(f"[NanoBanana] Poll HTTP error: {resp.status_code}")
            except Exception as e:
                self._last_error = str(e)
                print(f"[NanoBanana] Poll error: {e}")

            time.sleep(self.POLL_INTERVAL)
            elapsed += self.POLL_INTERVAL

        self._last_error = f"Task {task_id} timed out after {elapsed}s"
        print(f"[NanoBanana] {self._last_error}")
        return None

    def _generate_fallback_image(
        self,
        prompt: str,
        width: int = 1024,
        height: int = 1024
    ) -> Image.Image:
        """Generate a placeholder gradient image when API is unavailable."""
        from PIL import ImageDraw

        img = Image.new("RGB", (width, height), (240, 240, 245))
        draw = ImageDraw.Draw(img)
        for y in range(height):
            r = int(200 + 30 * (y / height))
            g = int(180 + 40 * (y / height))
            b = int(220 + 20 * (y / height))
            for x in range(0, width, 4):
                draw.rectangle([x, y, x + 4, y], fill=(r, g, b))
        return img


class OpenAIImageGenerator(BaseImageGenerator):
    """
    Image generator using OpenAI DALL-E API or compatible endpoints.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: str = "dall-e-3"
    ):
        super().__init__()
        self.api_key = api_key or Config.LLM_API_KEY
        self.base_url = base_url or Config.LLM_BASE_URL
        self.model = model

    def generate_image(
        self,
        prompt: str,
        negative_prompt: str = "",
        width: int = 1024,
        height: int = 1024,
        style: str = "vivid",
        **kwargs
    ) -> Optional[Image.Image]:
        """Generate image using DALL-E compatible API."""
        if not self.api_key:
            self._last_error = "No API key configured"
            print("[OpenAIImage] No API key, using fallback")
            return self._generate_fallback(prompt, width, height)

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }

            payload = {
                "model": self.model,
                "prompt": prompt,
                "n": 1,
                "size": f"{width}x{height}",
                "response_format": "b64_json"
            }

            response = requests.post(
                f"{self.base_url}/v1/images/generations",
                headers=headers,
                json=payload,
                timeout=Config.IMAGE_GEN_TIMEOUT
            )

            if response.status_code == 200:
                data = response.json()
                b64_data = data["data"][0].get("b64_json", "")
                if b64_data:
                    self._last_error = None
                    return Image.open(io.BytesIO(base64.b64decode(b64_data)))
                url = data["data"][0].get("url", "")
                if url:
                    img_response = requests.get(url, timeout=30)
                    if img_response.status_code == 200:
                        self._last_error = None
                        return Image.open(io.BytesIO(img_response.content))

            self._last_error = f"API error: HTTP {response.status_code}"
            print(f"[OpenAIImage] {self._last_error}")
            return self._generate_fallback(prompt, width, height)

        except Exception as e:
            self._last_error = str(e)
            print(f"[OpenAIImage] Error: {e}")
            return self._generate_fallback(prompt, width, height)

    def _generate_fallback(self, prompt: str, width: int, height: int) -> Image.Image:
        """Generate placeholder image."""
        from PIL import ImageDraw
        img = Image.new("RGB", (width, height), (245, 245, 250))
        draw = ImageDraw.Draw(img)
        for y in range(0, height, 8):
            alpha = int(220 + 30 * (y / height))
            draw.line([(0, y), (width, y)], fill=(alpha, alpha, alpha + 5))
        return img


class ImageGeneratorFactory:
    """Factory for creating image generators."""

    PROVIDERS = {
        "nanobanana": NanoBananaGenerator,
        "openai": OpenAIImageGenerator,
        "default": NanoBananaGenerator,
    }

    @staticmethod
    def create(provider: str = "default", **kwargs) -> BaseImageGenerator:
        generator_class = ImageGeneratorFactory.PROVIDERS.get(
            provider, ImageGeneratorFactory.PROVIDERS["default"]
        )
        return generator_class(**kwargs)

    @staticmethod
    def create_from_config() -> BaseImageGenerator:
        """Create image generator from Config settings."""
        provider = getattr(Config, 'IMAGE_GEN_PROVIDER', 'default')
        return ImageGeneratorFactory.create(provider=provider)