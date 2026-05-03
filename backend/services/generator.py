import asyncio
import logging

from sqlmodel import Session, select
from core.database import engine
from models.job import Job
from models.image import Image

from services.gemini_service import Generate_Image
from services.imagekit_service import upload_file

logger = logging.getLogger(__name__)

STYLES = {
    "bold_dramatic": (
        "Create a bold, dramatic YouTube thumbnail with high contrast, "
        "cinematic lighting, dark moody background, and powerful composition."
        "The person's face should be prominent with a dramatic expression."
    ),
    "clean_minimal": (
        "Create a clean, minimal YouTube thumbnail with bright lighting, "
        "white/light background, modern professional aesthetic, plenty of "
        "whitespace, and sharp clean composition. The person should look "
        "approachable and professional."
    ),
    "vibrant_energetic": (
        "Create a vibrant, energetic YouTube thumbnail with colorful gradients,"
        "dynamic angles, eye-catching pop-art style colors, and energetic "
        "composition. The person should have an excited or engaging expression."
    ),
}

STYLE_ORDER = ["bold_dramatic", "clean_minimal", "vibrant_energetic"]


async def generate_single_thumbnail(
    image_id: str, headshot_url: str, prompt: str, num_images: int
):
    # DB mark -> generating
    with Session(engine) as session:
        image = session.get(Image, image_id)
        image.status = "generating"
        session.add(image)
        session.commit()

    style_prompt = STYLE_ORDER[num_images]
    # AI call
    try:
        generate = Generate_Image()
        images_bytes = await generate.generate_image(
            style_prompt,
            headshot_url,
            prompt,
        )

        with Session(engine) as session:
            image = session.get(Image, image_id)
            job_id = image.job_id
        # upload image
        uploaded_image_url = upload_file(
            file_bytes=images_bytes[0],
            filename=f"{image_id}.png",
            folder=f"thumbnail/{job_id}/",
        )
        # DB call save the url + mark uploaded
        with Session(engine) as session:
            image = session.get(Image, image_id)
            image.image_url = uploaded_image_url
            image.status = "uploaded"
            session.add(image)
            session.commit()

        logger.info(f"Tumbnail {image_id} generated and uploaded successfully")
    except Exception as e:
        logger.error(f"Error generating thumbnail {image_id}: {e}")
        with Session(engine) as session:
            image = session.get(Image, image_id)
            image.status = "failed"
            image.error_message = str(e)[:500]
            session.add(image)
            session.commit()


async def process_job(job_id: str):
    with Session(engine) as session:
        job = session.get(Job, job_id)
        job.status = "processing"
        prompt = job.prompt
        num_images = job.num_images
        headshot_url = job.headshot_url
        session.add(job)
        session.commit()

        images = session.exec(select(Image).where(Image.job_id == job_id))

        images_ids = [image.id for image in images]

        task = [
            generate_single_thumbnail(image_id, headshot_url, prompt, num_images)
            for image_id in images_ids
        ]

        await asyncio.gather(*task, return_exceptions=True)

        with Session(engine) as session:
            all_images = session.exec(select(Image).where(Image.job_id == job_id)).all()

            all_failed = all(image.status == "failed" for image in all_images)

            job = session.get(Job, job_id)
            job.status = "failed" if all_failed else "completed"
            session.add(job)
            session.commit()
