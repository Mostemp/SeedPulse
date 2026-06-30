require('dotenv').config({ path: './backend/.env' });
const { createClient } = require('@supabase/supabase-js');

async function testConnection() {
  const supabaseUrl = process.env.SUPABASE_URL;
  const supabaseAnonKey = process.env.SUPABASE_PUBLISHABLE_KEY;

  if (!supabaseUrl || !supabaseAnonKey || supabaseUrl.includes('your_supabase')) {
    console.error("❌ Environment variables are missing or still using placeholders.");
    console.error("Please ensure you have copied .env.example to .env and filled in your Supabase details.");
    process.exit(1);
  }

  console.log("Connecting to Supabase at:", supabaseUrl);
  
  const supabase = createClient(supabaseUrl, supabaseAnonKey);

  try {
    // Attempt to make a simple request, like fetching a single row from a common table (e.g., users or testing auth)
    // We'll just check if we can get the auth configuration or do a simple select
    const { data, error } = await supabase.from('todos').select('*').limit(1);
    
    if (error) {
      // If the table 'todos' doesn't exist, it will throw a PostgrestError, but the network connection itself succeeded
      if (error.code === '42P01') {
        console.log("✅ Successfully connected to Supabase! (Note: The 'todos' table does not exist, but the network connection works)");
      } else {
        console.error("❌ Connected, but encountered an error:", error.message);
      }
    } else {
      console.log("✅ Successfully connected to Supabase and fetched data!");
    }
  } catch (err) {
    console.error("❌ Failed to connect to Supabase:", err.message);
  }
}

testConnection();
