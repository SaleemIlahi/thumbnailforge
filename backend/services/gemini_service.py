from google import genai
from google.genai import types
import httpx
from core.config import GEMINI_API_KEY


class Generate_Image:
    def __init__(self):
        # API Key
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        # Gemini image gen model
        self.model_id = "gemini-2.5-flash-image"

    # convert image to bytes
    async def _fetch_image_bytes(self, url: str):
        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.get(url)
            response.raise_for_status()

            mime_type = response.headers.get("content-type", "image/jpeg")

            return response.content, mime_type

    # generate image
    async def generate_image(self, style_prompt: str, headshot_url: str, prompt: str):
        parts = []

        full_prompt = (
            f"{style_prompt}\n\n"
            f"User request: {prompt}"
            "IMPORTANT: The generated thumbnail must prominently feature the person "
            "Shown in the provided reference headshot photo. Keep their likeness accurate."
        )

        parts.append(types.Part.from_text(text=full_prompt))

        if headshot_url:
            image_bytes, mime_type = await self._fetch_image_bytes(headshot_url)
            parts.append(
                types.Part.from_bytes(
                    data=image_bytes, mime_type=mime_type.split(";")[0]
                )
            )

        if not parts:
            raise Exception("Prompt list is empty")

        response = self.client.models.generate_content(
            model=self.model_id,
            contents=[types.Content(role="user", parts=parts)],
            config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
        )

        generated_images = []

        for part in response.candidates[0].content.parts:

            if part.inline_data:
                generated_images.append(part.inline_data.data)

        if not generated_images:
            raise Exception("No image generated")

        return generated_images
