/**
 * Agent Tool: sql_query
 * Run a parameterized SQL query safely.
 */

export const sqlQueryTool = {
  name: 'sql_query',
  description: 'Execute a parameterized SQL query and return the rows. Use for verifying database state.',
  parameters: {
    type: 'object',
    properties: {
      sql: {
        type: 'string',
        description: 'SQL query with placeholders ($1, $2, ...)'
      },
      params: {
        type: 'array',
        description: 'Parameter values in order',
        items: {}
      }
    },
    required: ['sql']
  }
};

// Implementation reference (actual execution lives in utils/sql-helper.ts)
export async function executeSqlQuery(sql: string, params: any[] = []) {
  // Agent should call the real SqlHelper
  // This file defines the tool schema for the agent
  return { sql, params, note: 'Use SqlHelper from utils/sql-helper.ts' };
}
