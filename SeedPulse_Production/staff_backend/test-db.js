const { Client } = require('pg');

const client = new Client({
  host: 'aws-1-eu-central-1.pooler.supabase.com',
  port: 5432,
  user: 'postgres.xfkcyxwhvjvpuzmxhvhe',
  password: 'SeedPulse2026Admin!',
  database: 'postgres',
});

client.connect()
  .then(() => {
    console.log("Connected successfully to session pooler!");
    client.end();
  })
  .catch(err => {
    console.error("Connection error on session pooler:", err);
  });
