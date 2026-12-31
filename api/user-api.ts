export class UserApi {
  private baseUrl: string;

  constructor() {
    this.baseUrl = process.env.API_BASE_URL || 'http://localhost:3000/api';
  }

  async createUser(data: { email: string; password: string }) {
    const response = await fetch(`${this.baseUrl}/users`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new Error(`Create user failed: ${response.status}`);
    return response.json();
  }

  async deleteUser(id: string) {
    const response = await fetch(`${this.baseUrl}/users/${id}`, {
      method: 'DELETE',
    });
    if (!response.ok) throw new Error(`Delete user failed: ${response.status}`);
  }
}
