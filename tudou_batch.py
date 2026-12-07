"""
Multimodal Async Batch SDK for OpenAI-Compatible Image & Video APIs.
Tested with Tudou API US high-concurrency node (https://api-us.ai-tudou.net/v1)
supporting Seedance 2.0, Wan 3.0, MiniMax H3, Seedream 5.5, GPT-Image-2.6,
Gemini 3.1 Flash Image, and Ideogram 4.5.
"""

from __future__ import annotations

import asyncio
import os
import random
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import httpx
from dotenv import load_dotenv

load_dotenv()


@dataclass
class BatchJob:
    job_id: str
    model: str
    payload: Dict[str, Any]
    endpoint: str = "/images/generations"


@dataclass
class BatchResult:
    job_id: str
    model: str
    ok: bool
    status_code: int
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    attempts: int = 1


class MultimodalAsyncBatchClient:
    """Async HTTP client with semaphore concurrency control and 429 exponential backoff."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        max_concurrency: int = 10,
        max_retries: int = 4,
        timeout_seconds: float = 120.0,
    ) -> None:
        self.api_key = api_key or os.getenv("MULTIMODAL_API_KEY", "")
        self.base_url = (
            base_url
            or os.getenv("MULTIMODAL_API_BASE_URL", "https://api-us.ai-tudou.net/v1")
        ).rstrip("/")
        self.max_concurrency = max_concurrency
        self.max_retries = max_retries
        self.timeout_seconds = timeout_seconds

        if not self.api_key:
            raise ValueError(
                "Missing API key. Set MULTIMODAL_API_KEY in .env or pass api_key=..."
            )

    def _headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    async def _execute_one(
        self,
        client: httpx.AsyncClient,
        semaphore: asyncio.Semaphore,
        job: BatchJob,
    ) -> BatchResult:
        url = f"{self.base_url}/{job.endpoint.lstrip('/')}"
        body = {"model": job.model, **job.payload}

        async with semaphore:
            for attempt in range(1, self.max_retries + 1):
                try:
                    resp = await client.post(url, headers=self._headers(), json=body)
                    if resp.status_code in (429, 500, 502, 503, 504):
                        if attempt < self.max_retries:
                            backoff = (2 ** (attempt - 1)) + random.uniform(0.1, 0.5)
                            await asyncio.sleep(backoff)
                            continue
                        return BatchResult(
                            job_id=job.job_id,
                            model=job.model,
                            ok=False,
                            status_code=resp.status_code,
                            error=resp.text[:500],
                            attempts=attempt,
                        )

                    if 200 <= resp.status_code < 300:
                        return BatchResult(
                            job_id=job.job_id,
                            model=job.model,
                            ok=True,
                            status_code=resp.status_code,
                            data=resp.json(),
                            attempts=attempt,
                        )

                    return BatchResult(
                        job_id=job.job_id,
                        model=job.model,
                        ok=False,
                        status_code=resp.status_code,
                        error=resp.text[:500],
                        attempts=attempt,
                    )
                except httpx.RequestError as exc:
                    if attempt < self.max_retries:
                        await asyncio.sleep(2 ** (attempt - 1))
                        continue
                    return BatchResult(
                        job_id=job.job_id,
                        model=job.model,
                        ok=False,
                        status_code=0,
                        error=str(exc),
                        attempts=attempt,
                    )

        return BatchResult(
            job_id=job.job_id,
            model=job.model,
            ok=False,
            status_code=0,
            error="Exhausted retries",
            attempts=self.max_retries,
        )

    async def run_batch(self, jobs: List[BatchJob]) -> List[BatchResult]:
        """Submit all jobs concurrently respecting max_concurrency."""
        semaphore = asyncio.Semaphore(self.max_concurrency)
        async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
            tasks = [self._execute_one(client, semaphore, job) for job in jobs]
            return await asyncio.gather(*tasks)

    async def poll_task(
        self,
        task_status_path: str,
        poll_interval: float = 4.0,
        max_wait_seconds: float = 300.0,
    ) -> Dict[str, Any]:
        """
        Generic async task poller for -async video/image jobs.
        Pass the exact status path returned by your gateway (e.g., '/tasks/{task_id}').
        """
        url = f"{self.base_url}/{task_status_path.lstrip('/')}"
        elapsed = 0.0
        async with httpx.AsyncClient(timeout=60.0) as client:
            while elapsed < max_wait_seconds:
                resp = await client.get(url, headers=self._headers())
                resp.raise_for_status()
                payload = resp.json()
                status = str(
                    payload.get("status")
                    or payload.get("data", {}).get("status")
                    or ""
                ).lower()
                if status in {"succeeded", "completed", "success", "done"}:
                    return payload
                if status in {"failed", "error", "cancelled"}:
                    raise RuntimeError(f"Async task failed: {payload}")
                await asyncio.sleep(poll_interval)
                elapsed += poll_interval
        raise TimeoutError(f"Task polling exceeded {max_wait_seconds}s: {url}")
