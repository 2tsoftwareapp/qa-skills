export { sqlQueryTool } from './sql-query';
export { apiCreateUserTool } from './api-create-user';
export { apiDeleteUserTool } from './api-delete-user';

import { sqlQueryTool } from './sql-query';
import { apiCreateUserTool } from './api-create-user';
import { apiDeleteUserTool } from './api-delete-user';

export const agentTools = [
  sqlQueryTool,
  apiCreateUserTool,
  apiDeleteUserTool,
];
