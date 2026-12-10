/**
 * GET /api/stats
 * Proxies to the Python backend live statistics endpoint.
 */
import { NextResponse } from 'next/server';

export const runtime = 'nodejs';
export const dynamic = 'force-dynamic';

const PYTHON_API_URL = process.env.PYTHON_API_URL || 'http://localhost:8000';

export async function GET() {
    try {
        const res = await fetch(`${PYTHON_API_URL}/api/stats`, {
            next: { revalidate: 60 }, // cache for 60 seconds
        });

        if (!res.ok) {
            throw new Error(`Backend returned ${res.status}`);
        }

        const data = await res.json();
        return NextResponse.json(data);

    } catch (error) {
        console.error('Stats proxy error:', error);
        return NextResponse.json({ error: 'Statistics are temporarily unavailable.' }, { status: 503 });
    }
}
