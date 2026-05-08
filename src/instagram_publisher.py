import math
import time
from pathlib import Path

import requests


def _upload_to_imgbb(image_path: Path, api_key: str) -> str:
    with open(image_path, "rb") as f:
        response = requests.post(
            "https://api.imgbb.com/1/upload",
            params={"key": api_key},
            files={"image": f},
        )
    response.raise_for_status()
    return response.json()["data"]["url"]


def _create_container(ig_user_id: str, token: str, **params) -> str:
    response = requests.post(
        f"https://graph.facebook.com/v25.0/{ig_user_id}/media",
        params={"access_token": token, **params},
    )
    if not response.ok:
        raise RuntimeError(f"Container creation failed ({response.status_code}): {response.text}")
    return response.json()["id"]


def _wait_for_ready(container_id: str, token: str, retries: int = 10, delay: int = 3) -> None:
    for _ in range(retries):
        response = requests.get(
            f"https://graph.facebook.com/v25.0/{container_id}",
            params={"fields": "status_code", "access_token": token},
        )
        response.raise_for_status()
        status = response.json().get("status_code")
        if status == "FINISHED":
            return
        if status == "ERROR":
            raise RuntimeError(f"Container {container_id} failed with ERROR status")
        time.sleep(delay)
    raise RuntimeError(f"Container {container_id} not ready after {retries} retries")


def _publish(ig_user_id: str, token: str, container_id: str) -> str:
    response = requests.post(
        f"https://graph.facebook.com/v25.0/{ig_user_id}/media_publish",
        params={"access_token": token, "creation_id": container_id},
    )
    response.raise_for_status()
    return response.json()["id"]


def post_single(image_path: Path, caption: str, ig_user_id: str, token: str, imgbb_key: str) -> str:
    image_url = _upload_to_imgbb(image_path, imgbb_key)
    container_id = _create_container(ig_user_id, token, image_url=image_url, caption=caption)
    _wait_for_ready(container_id, token)
    return _publish(ig_user_id, token, container_id)


_CAROUSEL_MAX = 10


def _post_carousel_batch(image_paths: list[Path], caption: str, ig_user_id: str, token: str, imgbb_key: str) -> str:
    item_ids = []
    for path in image_paths:
        image_url = _upload_to_imgbb(path, imgbb_key)
        item_id = _create_container(ig_user_id, token, image_url=image_url, is_carousel_item="true")
        _wait_for_ready(item_id, token)
        item_ids.append(item_id)

    children = ",".join(item_ids)
    container_id = _create_container(
        ig_user_id, token, media_type="CAROUSEL", children=children, caption=caption
    )
    _wait_for_ready(container_id, token)
    return _publish(ig_user_id, token, container_id)


def post_carousel(image_paths: list[Path], caption: str, ig_user_id: str, token: str, imgbb_key: str) -> None:
    n = len(image_paths)
    num_batches = math.ceil(n / _CAROUSEL_MAX)
    batch_size = math.ceil(n / num_batches)
    batches = [image_paths[i:i + batch_size] for i in range(0, n, batch_size)]
    for idx, batch in enumerate(batches):
        batch_caption = f"{caption} ({idx + 1}/{len(batches)})" if len(batches) > 1 else caption
        _post_carousel_batch(batch, batch_caption, ig_user_id, token, imgbb_key)
