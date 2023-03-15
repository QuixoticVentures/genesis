import { createEffect, createSignal } from 'qwik';
import { supabase } from '../../services/supabase/supabaseClient';
import { User, AuthChangeEvent, Session, Subscription } from '@supabase/supabase-js';

export default function SupabaseAuth() {
  const [user, setUser] = createSignal<User | null>(null);

  createEffect(() => {
    const authListener: { unsubscribe: () => void } = supabase.auth.onAuthStateChange(async (event: AuthChangeEvent, session: Session | null) => {
      setUser(supabase.auth.user());
    }) as unknown as { unsubscribe: () => void };
  
    return () => {
      authListener.unsubscribe();
    };
  });   

  // Render the component based on the authentication state
  // You can use QwikCity components and the Supabase client to build the authentication flow
}
