import { pool } from './database';
import fs from 'fs';
import path from 'path';

export async function runMigrations() {
  const filePath = path.join(__dirname, '../sql/createUsersTable.sql');
  const query = fs.readFileSync(filePath, 'utf-8');

  try {
    await pool.query(query);
    console.log('✅ Users table created (if not exists)');
  } catch (error) {
    console.error('❌ Error running migration:', (error as Error).message);
  }
}

