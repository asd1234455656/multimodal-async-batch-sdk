"""
Example: High-concurrency batch video generation using Seedance 2.0 Mini (~$0.0125/sec)
and Alibaba Wan 3.0 (~$0.042/req) through an OpenAI-compatible US endpoint.

Note: Check your gateway dashboard's exact async video endpoint path (e.g. /videos/generations
or /video/generations) and update `endpoint` below if required.
"""

import asyncio
import json
from tudou_batch import BatchJob, MultimodalAsyncBatchClient

SCENES = [
    ("scene-01", "seedance-2.0-mini", "Slow dolly-in shot of a futuristic Tokyo ramen bar in rain, neon reflections on wet asphalt, cinematic 24fps"),
    ("scene-02", "wan3.0", "Aerial drone shot gliding over terraced emerald tea plantations in morning mist, golden hour light"),
    ("scene-03", "minimax-h3", "Close-up slow motion of espresso pouring into a chilled glass with swirling oat milk, commercial food videography"),
]


async def main() -> None:
    client = MultimodalAsyncBatchClient(max_concurrency=3)
    jobs = [
        BatchJob(
            job_id=job_id,
            model=model,
            endpoint="/videos/generations",
            payload={
                "prompt": prompt,
                "duration": 5,
                "resolution": "720p",
            },
        )
        for job_id, model, prompt in SCENES
    ]

    results = await client.run_batch(jobs)
    for res in results:
        print(json.dumps({
            "job_id": res.job_id,
            "model": res.model,
            "ok": res.ok,
            "status_code": res.status_code,
            "preview": res.data if res.ok else res.error,
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
