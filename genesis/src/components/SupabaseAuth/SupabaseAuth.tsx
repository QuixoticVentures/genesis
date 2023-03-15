import { createEffect, createSignal } from 'qwik';
import supabase from '../../services/supabase/supabaseClient';

export default function SupabaseAuth() {
  const [user, setUser] = createSignal(null);

  createEffect(() => {
    const { data: authListener } = supabase.auth.onAuthStateChange(async (event, session) => {
      setUser(supabase.auth.user());
    });

    return () => {
      authListener.unsubscribe();
    };
  });

  // Render the component based on the authentication state
  // You can use QwikCity components and the Supabase client to build the authentication flow
}
