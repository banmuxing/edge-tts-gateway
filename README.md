# Edge TTS Gateway

A lightweight Docker gateway for Microsoft Edge online text-to-speech. It keeps the legacy `/tts` endpoint and adds an OpenAI-compatible `POST /v1/audio/speech` endpoint for Nestor and other clients.

## Features

- FastAPI HTTP service, MP3 output
- Chinese voice list endpoint (`/voices`)
- Legacy API: `POST /tts` with `{ "text": "你好" }`
- OpenAI-compatible API: `POST /v1/audio/speech` with `model`, `input`, `voice`, `response_format`, and `speed`
- Optional Bearer API key authentication
- Persistent voice cache under `/app/data`
- Health endpoint at `/health`
- GitHub Actions builds and publishes `linux/amd64` and `linux/arm64` images to GHCR

## OpenAI-compatible request

```bash
curl http://127.0.0.1:3978/v1/audio/speech \
  -H 'Content-Type: application/json' \
  -d '{"model":"tts-1","input":"你好，我是桂芬儿。","voice":"zh-CN-XiaoxiaoNeural","response_format":"mp3","speed":1.0}' \
  --output speech.mp3
```

If `API_KEY` is set, add `-H 'Authorization: Bearer YOUR_API_KEY'`.

## Legacy request

```bash
curl http://127.0.0.1:3978/tts \
  -H 'Content-Type: application/json' \
  -d '{"text":"你好，我是桂芬儿。","voice":"zh-CN-XiaoxiaoNeural","rate":"+0%","pitch":"+0Hz","volume":"+0%"}' \
  --output speech.mp3
```

## Docker Compose

Replace `YOUR_GITHUB_USERNAME` in `docker-compose.yml` after creating the GitHub repository and publishing the first image.

```yaml
services:
  edge-tts-gateway:
    image: ghcr.io/YOUR_GITHUB_USERNAME/edge-tts-gateway:latest
    container_name: edge-tts-gateway
    restart: unless-stopped
    ports:
      - "3978:3978"
    environment:
      TZ: Asia/Shanghai
      DEFAULT_VOICE: zh-CN-XiaoxiaoNeural
      DEFAULT_RATE: +0%
      DEFAULT_PITCH: +0Hz
      DEFAULT_VOLUME: +0%
      API_KEY: ""
    volumes:
      - ./data:/app/data
```

## Publish to GHCR

1. Create a GitHub repository named `edge-tts-gateway`.
2. Upload/push this project to the repository's `main` branch.
3. In repository **Settings → Actions → General**, allow GitHub Actions to run (default settings are usually sufficient).
4. The workflow in `.github/workflows/docker-publish.yml` builds and publishes the image automatically.
5. The first package may be private. In GitHub Packages, open the package settings and change visibility to Public if you want to pull it without logging in.

Image name:

```text
ghcr.io/YOUR_GITHUB_USERNAME/edge-tts-gateway:latest
```

## API endpoints

| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Service information |
| GET | `/health` | Health check |
| GET | `/voices` | Chinese voices |
| GET | `/stats` | Runtime counters |
| POST | `/tts` | Legacy TTS API |
| POST | `/v1/audio/speech` | OpenAI-compatible TTS API |
| GET | `/docs` | Swagger API docs |

## Configuration

| Variable | Default | Description |
|---|---|---|
| `HOST` | `0.0.0.0` | Listen address |
| `PORT` | `3978` | Listen port |
| `DEFAULT_VOICE` | `zh-CN-XiaoxiaoNeural` | Default voice |
| `DEFAULT_RATE` | `+0%` | Default speaking rate |
| `DEFAULT_PITCH` | `+0Hz` | Default pitch |
| `DEFAULT_VOLUME` | `+0%` | Default volume |
| `API_KEY` | empty | Optional Bearer token |
| `MAX_TEXT_LENGTH` | `5000` | Maximum input characters |
| `VOICE_CACHE_EXPIRE` | `86400` | Voice cache lifetime in seconds |

## Notes

This project uses the third-party `edge-tts` Python package to access Microsoft's online speech service. It is not an official Microsoft API and requires outbound network access. Availability and behavior depend on Microsoft's service and the upstream `edge-tts` project.
