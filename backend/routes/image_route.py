import logging
import asyncio
import json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Depends, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlmodel import Session, select
from sqlalchemy import func

from core.database import get_session
from models.job import Job
from models.image import Image, ImageStatus
from models.subscription import Subscription, SubscriptionStatus
from schemas.image_type import (
    ImageResponseById,
    CreateJobRequest,
    CreateJobResponse,
    ImageResponse,
    JobResponse,
)
from models.user import User, Role
from models.usage import Usage
from utils.jwt import verify_token
from schemas.common import ApiErrorResponse, ApiSuccessResponse

from services.generator import process_job, STYLE_ORDER
from services.imagekit_service import upload_file, get_variants

from datetime import datetime

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


@router.post("/upload-headshot")
async def upload_headshot(
    file: UploadFile = File(...), current_user: User = Depends(verify_token(Role.USER))
):
    if not current_user.get("access_token"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated",
        )

    if not current_user.get("access_token").get("sub") or not current_user.get(
        "access_token"
    ).get("jti"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    content = await file.read()
    url = upload_file(
        file_bytes=content,
        filename=file.filename or "headshot.jpeg",
        folder="/headshots",
        content_type=file.content_type or "image/jpeg",
    )

    return {"url": url}


@router.post("/jobs", response_model=CreateJobResponse)
async def create_job(
    request: CreateJobRequest,
    session: Session = Depends(get_session),
    current_user: User = Depends(verify_token(Role.USER)),
):
    if not current_user.get("access_token"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated",
        )

    if not current_user.get("access_token").get("sub") or not current_user.get(
        "access_token"
    ).get("jti"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if request.num_images < 1 and request.num_images > 3:
        raise HTTPException(status_code=400, detail="Variant must between 1 to 3")

    job = Job(
        prompt=request.prompt,
        num_images=request.num_images,
        headshot_url=request.headshot_url,
    )
    session.add(job)

    styles = STYLE_ORDER[: request.num_images]

    for style in styles:
        image = Image(job_id=job.id, style_name=style)
        session.add(image)

    subscription = session.exec(
        select(Subscription)
        .where(Subscription.user_id == current_user.id)
        .where(
            func.year(Subscription.current_period_end) == func.year(func.now()),
            func.month(Subscription.current_period_end) == func.month(func.now()),
        )
    ).first()

    if not subscription:
        raise HTTPException(status_code=400, detail="Subscription not found")

    if (
        subscription.status == SubscriptionStatus.EXPIRED
        or subscription.status == SubscriptionStatus.CANCELLED
    ):
        raise HTTPException(
            status_code=400,
            detail=f"Subscription {subscription.status} please renew your subscription",
        )

    if subscription.remaining_credits < 1:
        raise HTTPException(status_code=400, detail="Insufficient credits")

    subscription.remaining_credits -= 1
    session.add(subscription)

    usage = Usage(
        user_id=current_user.id,
        credits_used=1,
    )
    session.add(usage)

    session.commit()

    asyncio.create_task(process_job(job.id))

    return CreateJobResponse(status=200, job_id=job.id)


@router.get("/job/{job_id}", response_model=JobResponse)
def get_job(
    job_id=str,
    session: Session = Depends(get_session),
    current_user: User = Depends(verify_token(Role.USER)),
):
    if not current_user.get("access_token"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated",
        )

    if not current_user.get("access_token").get("sub") or not current_user.get(
        "access_token"
    ).get("jti"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    job = session.get(Job, job_id)

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    images = session.exec(select(Image).where(Image.job_id == job_id)).all()
    thumb_response = []
    for t in images:
        variants = get_variants(t.image_url) if t.image_url else None
        thumb_response.append(
            ImageResponse(
                id=t.id,
                style_name=t.style_name,
                image_status=t.status,
                image_url=t.image_url,
                error_message=t.error_messsage,
                variants=variants,
            )
        )
    return JobResponse(
        status=200,
        id=job.id,
        prompt=job.prompt,
        num_images=job.num_images,
        headshot_url=job.headshot_url,
        job_status=job.status,
        images=thumb_response,
    )


@router.get("/job/{job_id}/stream")
async def stream_jobs(
    job_id: str, current_user: User = Depends(verify_token(Role.USER))
):
    if not current_user.get("access_token"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not authenticated",
        )

    if not current_user.get("access_token").get("sub") or not current_user.get(
        "access_token"
    ).get("jti"):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    async def event_generator():
        from core.database import engine

        sent_image = set()

        while True:
            with Session(engine) as session:
                job = session.get(Job, job_id)
                if not job:
                    yield f"event: error\ndata: {json.dump({'error':'Job not found'})}"
                    return
                all_images = session.exec(
                    select(Image).where(Image.job_id == job_id)
                ).all()

                for i in all_images:
                    if i.id in sent_image:
                        continue
                    if i.status == "uploaded":
                        variants = get_variants(i.image_url)
                        data = json.dumps(
                            {
                                "image_id": i.id,
                                "style_name": i.style_name,
                                "image_url": i.image_url,
                                "variants": variants,
                            }
                        )
                        yield f"event: image ready\ndata:{data}"
                        sent_image.add(i.id)
                    elif i.status == "failed":
                        data = json.dumps(
                            {
                                "image_id": i.id,
                                "style_name": i.style_name,
                                "error": i.error_messsage,
                            }
                        )
                        yield f"event: image failed\ndata:{data}"
                        sent_image.add(i.id)

                all_done = all(i.status in ("uploaded", "failed") for i in all_images)
                if all_done and len(sent_image) == len(all_images):
                    data = json.dumps({"job_id": job_id, "job_status": job.status})
                    yield f"event: job completed\ndata: {data}"
                    return
            await asyncio.sleep(1.5)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Content": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@router.get(
    "/job/imageby_userid/{user_id}",
    response_model=ApiSuccessResponse[ImageResponseById] | ApiErrorResponse,
)
async def get_image_by_userid(
    user_id: str,
    session: Session = Depends(get_session),
    current_user: User = Depends(verify_token(Role.USER)),
):
    try:
        if not current_user.get("access_token"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not authenticated",
            )

        if not current_user.get("access_token").get("sub") or not current_user.get(
            "access_token"
        ).get("jti"):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        image = session.exec(
            select(Image).where(
                Image.user_id == user_id, Image.status == ImageStatus.COMPLETED
            )
        ).all()
        if not image:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No image found",
            )

        return ApiSuccessResponse(
            data=image, message="Image fetched successfully", status_code=200
        )

    except Exception as e:
        return ApiErrorResponse(
            message="Failed to get image by user id", error=str(e), status_code=500
        )
