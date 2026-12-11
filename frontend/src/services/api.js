const API_BASE_URL = '/api/v1'

export class ApiError extends Error {
  constructor(message, status, code = 'api_error', details = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
  }
}

export async function apiRequest(
  path,
  {
    method = 'GET',
    body,
    headers = {},
    ...options
  } = {},
) {
  const requestHeaders = new Headers(headers)

  if (body !== undefined && !(body instanceof FormData)) {
    requestHeaders.set('Content-Type', 'application/json')
  }

  let response

  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      method,
      headers: requestHeaders,
      credentials: 'include',
      body:
        body === undefined
          ? undefined
          : body instanceof FormData
            ? body
            : JSON.stringify(body),
    })
  } catch {
    throw new ApiError(
      'Unable to connect to the server.',
      0,
      'network_error',
    )
  }

  const data =
    response.status === 204
      ? null
      : await response.json().catch(() => null)

  if (!response.ok) {
    throw new ApiError(
      data?.error?.message || 'Request failed.',
      response.status,
      data?.error?.code || 'api_error',
      data?.error?.details || null,
    )
  }

  return data
}
