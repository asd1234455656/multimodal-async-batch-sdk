"""
Example: Bulk e-commerce image generation using gpt-image-2.6-async (~$0.0021/image)
or gemini-3.1-flash-image-preview-async (~$0.0108/image, 4K).
"""

import asyncio
import json
from tudou_batch import BatchJob, MultimodalAsyncBatchClient

PROMPTS = [
    "Minimalist studio product photography of a matte black insulated tumbler on travertine stone, soft morning light, 4k",
    "Editorial e-commerce shot of wireless noise-canceling headphones floating above pastel linen fabric, crisp shadows",
    "Luxury skincare serum glass dropper bottle on wet slate surface with water droplets, commercial macro lighting",
]


async def main() -> None:
    client = MultimodalAsyncBatchClient(max_concurrency=5)
    jobs = [
        BatchJob(
            job_id=f"sku-{idx + 1}",
            model="gpt-image-2.6-async",
            endpoint="/images/generations",
            payload={
                "prompt": prompt,
                "size": "1024x1024",
                "n": 1,
            },
        )
        for idx, prompt in enumerate(PROMPTS)
    ]

    results = await client.run_batch(jobs)
    for res in results:
        print(json.dumps({
            "job_id": res.job_id,
            "model": res.model,
            "ok": res.ok,
            "status_code": res.status_code,
            "attempts": res.attempts,
            "preview": res.data if res.ok else res.error,
        }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
