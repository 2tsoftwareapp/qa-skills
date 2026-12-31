import { APIRequestContext, expect } from '@playwright/test';

// Create and delete test data through the app's own API. Replace the path per resource.
export async function createResource<T>(request: APIRequestContext, path: string, data: object): Promise<T> {
  const response = await request.post(`${process.env.API_BASE_URL}${path}`, { data });
  expect(response.ok(), `POST ${path}: ${response.status()}`).toBeTruthy();
  return response.json();
}

export async function deleteResource(request: APIRequestContext, path: string): Promise<void> {
  const response = await request.delete(`${process.env.API_BASE_URL}${path}`);
  expect(response.ok(), `DELETE ${path}: ${response.status()}`).toBeTruthy();
}
