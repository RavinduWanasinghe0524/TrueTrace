# TrueTrace API

The FastAPI backend processes JPEG and PNG uploads up to 10 MiB and 25 megapixels. It checks metadata, compression, noise, and image patterns, and verifies embedded Content Credentials separately. The image findings are heuristic and still need calibration against representative labeled data.

## Run locally

From `truetrace-api`, use Python 3.11 in a virtual environment. These commands are for PowerShell.

```powershell
py -3.11 -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

On macOS or Linux, use `python3.11 -m venv venv` and `./venv/bin/python` in the remaining commands. Development uploads work without MongoDB and Redis. Stats, caching, and rate limiting require their corresponding services. Copy `.env.example` to a local `.env` if you need to configure those services.

| Route | Purpose |
| --- | --- |
| `GET /health` | Process health and Redis connection status |
| `POST /api/analyze` | Analyze multipart field `image` |
| `GET /api/stats` | Anonymous counts from the last 30 days |

## Optional local AI origin model

The [pinned ONNX model](https://huggingface.co/Loke-60000/slop-detect-vit-s-onnx/resolve/3bed6a1/model.onnx) runs on the API server. Save it as `models/ai-origin/slop-detect-vit-s.onnx`. From `truetrace-api`, set the path before starting Uvicorn:

```powershell
$env:AI_ORIGIN_MODEL_PATH = 'models/ai-origin/slop-detect-vit-s.onnx'
```

The API checks the model's SHA-256 before loading it. Reports use the label “Possible AI Signals” when the model crosses its published threshold. Leave the production setting empty until representative evaluation, model licensing review, and hosted memory checks are complete. See the [pilot results](tools/phase2-pilot.md).

## Checks

```powershell
.\venv\Scripts\python.exe -m pip check
.\venv\Scripts\python.exe -m unittest discover -v
```

Manual checks are under `tools/`. Run them separately with `python -m tools.check_db`, `python -m tools.check_detectors`, or `python -m tools.check_api_client` in the virtual environment. Benchmarks and the release smoke check are documented in [tools/README.md](tools/README.md).

## Deployment

For a Render Blueprint, select `truetrace-api/render.yaml` from the repository. The service root is `truetrace-api`, and `.python-version` selects Python 3.11. Set `MONGODB_URI`, `UPSTASH_REDIS_URL`, `PROXY_SECRET`, and `ALLOWED_ORIGINS` in Render. Match the proxy secret in the frontend configuration. The backend runs with `APP_ENV=production` and returns 503 for uploads when Redis is unavailable.

Verify a staging upload through the actual frontend proxy, a Redis cache hit, a file near the upload limit, and the deployed memory and latency before release. The local smoke suite uses test storage and temporary loopback servers.
