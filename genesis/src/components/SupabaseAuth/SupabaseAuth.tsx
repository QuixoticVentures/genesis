import { createEffect, createSignal } from 'qwik';
import { supabase } from '../../services/supabase/supabaseClient';
import { User, AuthChangeEvent } from '@supabase/supabase-js';


export default function SupabaseAuth() {
  const [user, setUser] = createSignal<User | null>(null);

  createEffect(() => {
    const { data: authListener } = supabase.auth.onAuthStateChange(async (event: AuthChangeEvent, session) => {
      setUser(supabase.auth.user());
    });
  
    return () => {
      authListener?.unsubscribe(); // Add the optional chaining operator (?.) here
    };
  });  

  // Render the component based on the authentication state
  // You can use QwikCity components and the Supabase client to build the authentication flow
}
