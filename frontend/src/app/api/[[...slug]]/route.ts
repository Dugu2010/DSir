import { NextRequest, NextResponse } from 'next/server';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

async function proxyRequest(request: NextRequest, slug: string[]) {
  const path = slug.join('/');
  const url = `${API_BASE}/${path}${request.nextUrl.search}`;
  
  const token = request.headers.get('authorization')?.replace('Bearer ', '') ||
                request.cookies.get('access_token')?.value;

  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  };

  const body = request.method !== 'GET' && request.method !== 'HEAD' 
    ? await request.text() 
    : undefined;

  try {
    const response = await fetch(url, {
      method: request.method,
      headers,
      body,
    });

    const data = await response.text();
    
    return new NextResponse(data, {
      status: response.status,
      headers: {
        'Content-Type': response.headers.get('Content-Type') || 'application/json',
      },
    });
  } catch (error) {
    return NextResponse.json(
      { success: false, error: { code: 'PROXY_ERROR', message: 'Failed to reach backend' } },
      { status: 502 }
    );
  }
}

export async function GET(request: NextRequest, { params }: { params: { slug: string[] } }) {
  return proxyRequest(request, params.slug);
}

export async function POST(request: NextRequest, { params }: { params: { slug: string[] } }) {
  return proxyRequest(request, params.slug);
}

export async function PUT(request: NextRequest, { params }: { params: { slug: string[] } }) {
  return proxyRequest(request, params.slug);
}

export async function PATCH(request: NextRequest, { params }: { params: { slug: string[] } }) {
  return proxyRequest(request, params.slug);
}

export async function DELETE(request: NextRequest, { params }: { params: { slug: string[] } }) {
  return proxyRequest(request, params.slug);
}

export async function OPTIONS(request: NextRequest, { params }: { params: { slug: string[] } }) {
  return proxyRequest(request, params.slug);
}