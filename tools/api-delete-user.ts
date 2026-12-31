/**
 * Agent Tool: api_delete_user
 * Delete a user by id through the API (cleanup).
 */

export const apiDeleteUserTool = {
  name: 'api_delete_user',
  description: 'Delete a user by id via API. Use for test data cleanup.',
  parameters: {
    type: 'object',
    properties: {
      id: { type: 'string', description: 'User id to delete' }
    },
    required: ['id']
  }
};
