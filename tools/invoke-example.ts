/**
 * Example: How an agent (or test) can invoke tools and get real results.
 * 
 * Run with: npx ts-node tools/invoke-example.ts
 */

import { executeTool, closeTools } from './executor';

async function main() {
  try {
    console.log('1. Creating user via API...');
    const user = await executeTool('api_create_user', {
      email: `agent-${Date.now()}@example.com`,
      password: 'Pass123!',
    });
    console.log('Created:', user);

    console.log('\n2. Querying via SQL...');
    const result = await executeTool('sql_query', {
      sql: 'SELECT id, email, status FROM users WHERE id = $1',
      params: [user.id],
    });
    console.log('SQL result:', result);

    console.log('\n3. Cleaning up...');
    const deleted = await executeTool('api_delete_user', { id: user.id });
    console.log('Deleted:', deleted);
  } catch (err) {
    console.error(err);
  } finally {
    await closeTools();
  }
}

main();
