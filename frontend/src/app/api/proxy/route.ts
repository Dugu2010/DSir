import { NextRequest, NextResponse } from 'next/server';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000/api/v1';

async function proxyRequest(request: NextRequest, path: string) {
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

export async function GET(request: NextRequest) {
  const path = request.nextUrl.pathname.replace('/api/proxy', '');
  return proxyRequest(request, path.substring(1) || '');
}

export async function POST(request: NextRequest) {
  const path = request.nextUrl.pathname.replace('/api/proxy', '');
  return proxyRequest(request, path.substring(1) || '');
}

export async function PUT(request: NextRequest) {
  const path = request.nextUrl.pathname.replace('/api/proxy', '');
  return proxyRequest(request, path.substring(1) || '');
}

export async function DELETE(request: NextRequest) {
  const path = request.nextUrl.pathname.replace('/api/proxy', '');
  return proxyRequest(request, path.substring(1) || '');
}

export async function PATCH(request: NextRequest) {
  const path = request.nextUrl.pathname.replace('/api/proxy', '');
  return proxyRequest(request, path.substring(1) || '');
}

export async function OPTIONS(request: NextRequest) {
  return new NextResponse(null, { status: 200 });
}