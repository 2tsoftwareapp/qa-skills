import { SqlHelper } from '../utils/sql-helper';
import { UserApi } from '../api/user-api';

const sql = new SqlHelper();
const userApi = new UserApi();

let sqlConnected = false;

async function ensureSql() {
  if (!sqlConnected) {
    await sql.connect();
    sqlConnected = true;
  }
}

export async function executeTool(name: string, input: any): Promise<any> {
  switch (name) {
    case 'sql_query': {
      await ensureSql();
      const rows = await sql.query(input.sql, input.params || []);
      return { rows };
    }

    case 'api_create_user': {
      const user = await userApi.createUser({
        email: input.email,
        password: input.password,
      });
      return user;
    }

    case 'api_delete_user': {
      await userApi.deleteUser(input.id);
      return { success: true, id: input.id };
    }

    default:
      throw new Error(`Unknown tool: ${name}`);
  }
}

// Cleanup helper
export async function closeTools() {
  if (sqlConnected) {
    await sql.disconnect();
    sqlConnected = false;
  }
}
