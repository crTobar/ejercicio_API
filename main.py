from fastapi import FastAPI, Response
from videos import videos
from pydantic import BaseModel
from typing import List, Optional


app = FastAPI()

next_id = max(video["id"] for video in videos) + 1


class video(BaseModel):
    id: int
    title : str
    topic : str
    creator : str
    length : int
    views : int
    likes : int
    dislike : int
    tags : List[str]


class VideoCreate(BaseModel):
    title : str
    topic: str
    creator: str
    length: int
    tags: List[str]


@app.get("/videos")
def get_videos(
    creator: Optional[str] = None,
    title: Optional[str] = None,
    tags: Optional[List[str]] = None,
    min_views: Optional[int] = None,
    min_duration: Optional[int] = None,
    positive_like_ratio: Optional[bool] = None,
    positive_dislike_ratio: Optional[bool] = None
):
    if positive_like_ratio and positive_dislike_ratio:
        return Response(
            content="No se puede filtrar por ambos ratios",
            status_code=400
        )

    result = videos
    if creator:
        result = [v for v in result if v['creator'] == creator]
    if title:
        result = [v for v in result if title.lower() in v['title'].lower()]
    if tags:
        result = [v for v in result if all(tag in v['tags'] for tag in tags)]
    if min_views:
        result = [v for v in result if v['views'] >= min_views]
    if min_duration:
        result = [v for v in result if v['length'] >= min_duration]
    if positive_like_ratio:
        result = [v for v in result if v['likes'] > v['dislikes']]
    if positive_dislike_ratio:
        result = [v for v in result if v['dislikes'] > v['likes']]

    return result

# GET /videos/{id}
@app.get("/videos/{video_id}")
def get_video(video_id: int):
    for video in videos:
        if video['id'] == video_id:
            return video
    return Response(content="Video no encontrado", status_code=404)

# POST /videos
@app.post("/videos", status_code=201)
def create_video(video: VideoCreate):
    global next_id
    new_video = {
        "id": next_id,
        "title": video.title,
        "topic": video.topic,
        "creator": video.creator,
        "length": video.length,
        "tags": video.tags,
        "views": 0,
        "likes": 0,
        "dislikes": 0
    }
    videos.append(new_video)
    next_id += 1
    return {"message": "Video creado correctamente", "video": new_video}

# PATCH /videos/{id}
@app.patch("/videos/{video_id}")
def patch_video(video_id: int, video_data: dict):
    for video in videos:
        if video['id'] == video_id:
            if "id" in video_data:
                return Response(content="No se puede actualizar el ID", status_code=400)
            for key, value in video_data.items():
                if key in video:
                    video[key] = value
            return video
    return Response(content="Video no encontrado", status_code=404)

# PUT /videos/{id}
@app.put("/videos/{video_id}")
def put_video(video_id: int, video_data: VideoCreate):
    for video in videos:
        if video['id'] == video_id:
            # Reemplaza toda la información excepto id, views, likes, dislikes
            video.update({
                "title": video_data.title,
                "topic": video_data.topic,
                "creator": video_data.creator,
                "length": video_data.length,
                "tags": video_data.tags
            })
            return video
    return Response(content="Video no encontrado", status_code=404)

# DELETE /videos/{id}?creator={creator}
@app.delete("/videos/{video_id}")
def delete_video(video_id: int, creator: str):
    for idx, video in enumerate(videos):
        if video['id'] == video_id:
            if video['creator'] != creator:
                return Response(content="No autorizado para borrar este video", status_code=403)
            del videos[idx]
            return {"message": "Video eliminado correctamente"}
    return Response(content="Video no encontrado", status_code=404)
