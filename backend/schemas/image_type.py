from pydantic import BaseModel
from models.image import ImageStatus


class CreateJobRequest(BaseModel):
    prompt: str
    num_images: int
    headshot_url: str


class CreateJobResponse(BaseModel):
    status: int
    job_id: str


class ImageResponse(BaseModel):
    id: str
    image_status: str
    style_name: str
    image_url: str
    url: str | None = None
    error_message: str | None = None
    variants: dict | None = None


class JobResponse(BaseModel):
    status: int
    id: str
    prompt: str
    num_images: int
    headshot_url: str
    job_status: str
    images: list[ImageResponse]


# Image Response By Id
class ImageResponseById(BaseModel):
    id: str
    job_id: str
    style_name: str
    image_url: str
    status: ImageStatus
