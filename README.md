# Multimodal Async Batch SDK (Seedance 2.0, Wan 3.0, MiniMax H3, Seedream 5.5, GPT-Image-2.6)

A lightweight, production-ready Python async batch client for high-concurrency **AI image and video generation** via OpenAI-compatible gateways—pre-configured for **[Tudou API's US high-concurrency node (`https://api-us.ai-tudou.net/v1`)](https://api-us.ai-tudou.net)**.

## Why This SDK Exists

Calling Chinese flagship video/image models (**ByteDance Seedance 2.0 / 2.5**, **Alibaba Wan 3.0**, **Seedream 5.5**, **MiniMax H3**) alongside Western models (**GPT-Image-2.6**, **Gemini 3.1 Flash Image 4K**, **Ideogram 4.5**, **Grok Imagine Video 1.5**) normally requires separate regional accounts, Chinese enterprise KYC, and custom retry logic for 429 rate limits.

This SDK gives you:
- **Unified OpenAI-compatible interface** (swap `MULTIMODAL_API_BASE_URL` to any compatible gateway).
- **Semaphore-based concurrency control** (`max_concurrency`) for bulk generation pipelines.
- **Automatic exponential backoff + jitter** on `429` / `5xx` responses.
- **Built-in async task poller** for `-async` image and video jobs.

---

## Quickstart

```bash
git clone https://github.com/asd1234455656/multimodal-async-batch-sdk.git
cd multimodal-async-batch-sdk
pip install -r requirements.txt
cp .env.example .env
# Edit .env and paste your API key
python3 examples/batch_images.py
```

---

## 3-Step English Onboarding Guide for Tudou API (`api-us.ai-tudou.net`)

> **Transparency Note:** The Tudou API web dashboard is currently in Simplified Chinese and bills in RMB (`¥`), though the API itself is standard OpenAI/Anthropic/Gemini JSON. Follow these 3 steps to get your API key in under 2 minutes:

1. **Create an Account**
   - Visit **[https://api-us.ai-tudou.net/sign-up](https://api-us.ai-tudou.net/sign-up)** (recommended US high-concurrency domain for international traffic).
   - Enter `Username`, `Password`, and `Email` → click the verification code button (`获取验证码`) → submit. No Chinese phone number or corporate KYC is required.
2. **Top Up Credits (RMB Billing)**
   - Log in to the Dashboard (`/dashboard`) → open **Wallet / 钱包**.
   - **Supported payment methods:** Alipay / WeChat Pay in the dashboard, or fast international assisted top-up & enterprise onboarding via **Telegram ([@potato20261015](https://t.me/potato20261015))**, **Discord (`tudouapi`)**, or **WeChat (`potaoto123`)**.
   - Reference conversion: `¥72 RMB ≈ $10 USD` (enough for ~4,800 `gpt-image-2.6-async` images or ~800 seconds of `seedance-2.0-mini` 720p video).
3. **Create an API Key & Copy Base URL**
   - Go to **API Tokens / 令牌** → **Add Token / 添加令牌** → copy your `sk-...` key into `.env`.
   - Use `https://api-us.ai-tudou.net/v1` as your `base_url`.
   - *Tip:* Exact request/response schemas for `-async` endpoints are available inside the logged-in dashboard under **Docs / 文档**.

---

## Supported Model Highlights (Verified December 2026)

| Category | Model ID | Approx. USD Cost | Key Use Case |
| :--- | :--- | :---: | :--- |
| **Video** | `seedance-2.0-mini` | ~$0.0125/sec | Bulk 720p TikTok/Reels/Shorts automation |
| **Video** | `seedance-2.0` | ~$0.046/sec (720p) | 4–15s clips with 9 ref images + 3 audio + 3 video |
| **Video** | `wan3.0` | ~$0.042/req | Cinematic Alibaba Wan 3.0 video generation |
| **Video** | `minimax-h3` | ~$0.007/req | Ultra-low-cost multimodal reference video |
| **Video** | `grok-imagine-video-1.5` | ~$0.014/req | xAI video generation |
| **Image** | `gpt-image-2.6-async` | ~$0.0021/req | High-concurrency e-commerce batch images |
| **Image** | `gemini-3.1-flash-image-preview-async` | ~$0.0108/req | 4K output, 14 reference images, 99.23% success |
| **Image** | `ideogram-4.5-async` | ~$0.0111/req | Ad posters, logos, accurate text rendering |
| **Image** | `seedream-5.5-async` | ~$0.0167/req | Photorealistic commercial campaigns |

## License

MIT
