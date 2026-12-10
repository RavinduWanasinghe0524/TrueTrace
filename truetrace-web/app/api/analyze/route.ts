/**
 * POST /api/analyze
 *
 * Proxies image uploads to the TrueTrace Python backend (FastAPI).
 * The Python backend runs heuristic image checks and reads Content Credentials.
 *
 * Falls back to a helpful error message if the backend is unreachable.
 */
import { NextRequest, NextResponse } from 'next/server';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';

const PYTHON_API_URL = process.env.PYTHON_API_URL || 'http://localhost:8000';
const MAX_FILE_BYTES = 10 * 1024 * 1024;

export async function POST(request: NextRequest) {
    try {
        const contentType = request.headers.get('content-type') || '';
        if (!contentType.startsWith('multipart/form-data;') || !request.body) {
            return NextResponse.json({ error: 'Upload a JPEG or PNG image.' }, { status: 400 });
        }
        const contentLength = Number(request.headers.get('content-length'));
        if (contentLength > MAX_FILE_BYTES + 64 * 1024) {
            return NextResponse.json({ error: 'Image must be under 10 MB.' }, { status: 413 });
        }
        const chunks: Uint8Array[] = [];
        const reader = request.body.getReader();
        let total = 0;
        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            total += value.byteLength;
            if (total > MAX_FILE_BYTES + 64 * 1024) {
                await reader.cancel();
                return NextResponse.json({ error: 'Image must be under 10 MB.' }, { status: 413 });
            }
            chunks.push(value);
        }
        const body = new Uint8Array(total);
        let offset = 0;
        for (const chunk of chunks) {
            body.set(chunk, offset);
            offset += chunk.byteLength;
        }
        let formData: FormData;
        try {
            formData = await new Response(body, { headers: { 'content-type': contentType } }).formData();
        } catch {
            return NextResponse.json({ error: 'Invalid upload form.' }, { status: 400 });
        }
        const file = formData.get('image');

        if (!(file instanceof File)) {
            return NextResponse.json({ error: 'No file provided' }, { status: 400 });
        }
        if (file.size > MAX_FILE_BYTES) {
            return NextResponse.json({ error: 'Image must be under 10 MB.' }, { status: 413 });
        }

        // Validate file type
        const validTypes = ['image/jpeg', 'image/jpg', 'image/png'];
        if (!validTypes.includes(file.type)) {
            return NextResponse.json(
                { error: 'Invalid file type. Please upload a JPEG or PNG image.' },
                { status: 400 }
            );
        }

        // Forward the file to the Python backend
        const backendForm = new FormData();
        backendForm.append('image', file);
        const purpose = formData.get('purpose');
        if (purpose === 'receipt') backendForm.append('purpose', purpose);
        const proxySecret = process.env.PROXY_SECRET;
        if (process.env.VERCEL && !proxySecret) {
            return NextResponse.json({ error: 'Analysis service is not configured.' }, { status: 503 });
        }
        const clientIp = process.env.VERCEL ? request.headers.get('x-vercel-forwarded-for') : null;

        const backendResponse = await fetch(`${PYTHON_API_URL}/api/analyze`, {
            method: 'POST',
            body: backendForm,
            headers: proxySecret && clientIp ? {
                'X-TrueTrace-Proxy-Secret': proxySecret,
                'X-TrueTrace-Client-IP': clientIp,
            } : undefined,
            signal: AbortSignal.timeout(60_000),
        }).catch((error: unknown) => {
            console.error('Analysis backend unavailable:', error);
            return null;
        });

        if (!backendResponse) {
            return NextResponse.json(
                { error: 'Analysis service is unavailable. Please try again shortly.' },
                { status: 503 }
            );
        }

        if (!backendResponse.ok) {
            const errorText = await backendResponse.text();
            console.error(`Backend error ${backendResponse.status}:`, errorText);

            if (backendResponse.status === 429) {
                return NextResponse.json(
                    { error: 'Rate limit exceeded. You can analyze up to 10 images per hour.' },
                    { status: 429 }
                );
            }

            return NextResponse.json(
                { error: `Analysis failed (${backendResponse.status}). Please try again.` },
                { status: backendResponse.status }
            );
        }

        const analysisResult = await backendResponse.json();

        // Forward rate limit headers to the browser
        const headers: Record<string, string> = {};
        ['X-RateLimit-Limit', 'X-RateLimit-Remaining', 'X-RateLimit-Reset', 'X-Cache'].forEach(h => {
            const v = backendResponse.headers.get(h);
            if (v) headers[h] = v;
        });

        return NextResponse.json(analysisResult, { headers });

    } catch (error: unknown) {
        console.error('Proxy error:', error);

        return NextResponse.json({ error: 'Failed to analyze image' }, { status: 500 });
    }
}
