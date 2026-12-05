import EmbeddedPostgres from 'embedded-postgres';
import { fileURLToPath } from 'node:url';
import { existsSync } from 'node:fs';
const databaseDir = fileURLToPath(new URL('./.data/', import.meta.url));
const pg = new EmbeddedPostgres({
  databaseDir, user: 'companion', password: 'companion_local', port: 55432,
  persistent: true, authMethod: 'scram-sha-256', autoRehydrateSymlinks: true,
  postgresFlags: ['-h', '127.0.0.1'],
  onLog: () => {}, onError: () => {},
});
let stopping = false;
async function stop() { if (stopping) return; stopping = true; await pg.stop(); process.exit(0); }
process.on('SIGINT', stop); process.on('SIGTERM', stop);
try {
  if (!existsSync(`${databaseDir}/PG_VERSION`)) await pg.initialise();
  await pg.start();
  const client = pg.getPgClient(); await client.connect();
  for (const name of ['companion', 'companion_test']) {
    const result = await client.query('SELECT 1 FROM pg_database WHERE datname=$1', [name]);
    if (!result.rowCount) await pg.createDatabase(name);
  }
  await client.end();
  console.log('PostgreSQL ready on 127.0.0.1:55432. Synthetic local data only. Ctrl+C to stop.');
} catch (error) { console.error('Local PostgreSQL failed:', error.message); await pg.stop().catch(() => {}); process.exit(1); }
