/**
 * Agent Tool: api_create_user
 * Create a user through the API for test data setup.
 */

export const apiCreateUserTool = {
  name: 'api_create_user',
  description: 'Create a new user via API and return the created user object (including id).',
  parameters: {
    type: 'object',
    properties: {
      email: { type: 'string', description: 'User email' },
      password: { type: 'string', description: 'User password' }
    },
    required: ['email', 'password']
  }
};
