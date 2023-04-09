const { ApolloServer } = require('apollo-server');
const typeDefs = require('./schema');
const resolvers = require('./resolvers');

const server = new ApolloServer({
  typeDefs,
  resolvers,
});

server.listen().then(({ url }) => {
  console.log(`🚀  Server ready at ${url}`);
});

const { createClient: createSupabaseClient } = require('@supabase/supabase-js');
const { createSurrealClient } = require('surreal');

// Replace with your own Supabase and SurrealDB credentials
const supabaseUrl = 'https://your-supabase-url.supabase.co';
const supabaseKey = 'your-supabase-key';
const surrealUrl = 'your-surreal-db-url';
const surrealKey = 'your-surreal-db-key';

const supabase = createSupabaseClient(supabaseUrl, supabaseKey);
const surreal = createSurrealClient(surrealUrl, surrealKey);

const server = new ApolloServer({
  typeDefs,
  resolvers,
  context: { supabase, surreal },
});
