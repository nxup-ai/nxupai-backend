require('dotenv').config();


console.log('SUPABASE_URL set?', !!process.env.SUPABASE_URL);
console.log('SUPABASE_ANON_KEY set?', !!process.env.SUPABASE_ANON_KEY);
console.log('SUPABASE_SERVICE_ROLE_KEY set?', !!process.env.SUPABASE_SERVICE_ROLE_KEY);

// try to create a supabase client (no network call performed here)
const { createClient } = require('@supabase/supabase-js');
const supabase = createClient(process.env.SUPABASE_URL, process.env.SUPABASE_SERVICE_ROLE_KEY);
console.log('Supabase client created (server-mode).');
