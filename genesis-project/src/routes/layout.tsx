import SupabaseAuth from '../components/SupabaseAuth/SupabaseAuth';

export default function Layout({ children }) {
  return (
    <>
      <SupabaseAuth />
      {children}
    </>
  );
}
