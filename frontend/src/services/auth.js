import { apiRequest } from './api'

export function register(payload) {
  return apiRequest('/auth/register', {
    method: 'POST',
    body: payload,
  })
}

export function login(payload) {
  return apiRequest('/auth/login', {
    method: 'POST',
    body: payload,
  })
}

export function refreshAccessToken() {
  return apiRequest('/auth/refresh', {
    method: 'POST',
  })
}

export function logout() {
  return apiRequest('/auth/logout', {
    method: 'POST',
  })
}
