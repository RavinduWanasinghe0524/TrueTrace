# TrueTrace web

The Next.js frontend lets users select an investigation purpose and review an image report, including evidence, alternate explanations, provenance, and next steps. For the experience and supported files, see the [user guide](USER_GUIDE.md).

## Run locally

Start the [FastAPI backend](../truetrace-api/README.md) first. From `truetrace-web`, use Node.js 22 and run:

```powershell
npm ci
$env:PYTHON_API_URL = 'http://127.0.0.1:8000'
npm run dev
```

Open [localhost:3000](http://localhost:3000). Run `npm run lint` and `npm run build` before deploying. Run the API [release smoke check](../truetrace-api/tools/README.md) after building.

## Deployment

Set the frontend project root to `truetrace-web`. Set the server-only `PYTHON_API_URL` to the FastAPI base URL and `PROXY_SECRET` to the same value as the backend. Forwarded client addresses are used on Vercel when the shared secret is present.

The application accepts up to 10 MiB. Vercel’s default request limit can reject the upload before Next.js receives it. To keep the 10 MiB limit on Vercel, configure and verify the [large request body setting](https://vercel.com/changelog/vercel-functions-now-support-request-bodies-up-to-20mib) in staging, or use a host that accepts that payload through the Next.js proxy. Test a real file near the limit before launch.
