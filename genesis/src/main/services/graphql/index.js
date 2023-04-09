const { ApolloServer } = require('apollo-server');
const typeDefs = require('./schema');
const resolvers = require('./resolvers');
const { createClient: createSupabaseClient } = require('@supabase/supabase-js');
const { createSurrealClient } = require('surreal');

// Replace with your own Supabase and SurrealDB credentials
const supabaseUrl = process.env.SUPABASE_PUBLIC_URL;
const supabaseKey = process.env.ANON_KEY;
const surrealUrl = 'your-surreal-db-url';
const surrealKey = 'your-surreal-db-key';

const supabase = createSupabaseClient(supabaseUrl, supabaseKey);
const surreal = createSurrealClient(surrealUrl, surrealKey);

const server = new ApolloServer({
  typeDefs,
  resolvers,
  context: { supabase, surreal },
});

server.listen().then(({ url }) => {
  console.log(`🚀  Server ready at ${url}`);
});
