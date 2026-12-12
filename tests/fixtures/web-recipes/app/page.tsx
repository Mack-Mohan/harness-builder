import { createClient } from "@/lib/supabase";

export default async function Home() {
  const supabase = await createClient();
  const { data: recipes } = await supabase.from("recipes").select("id, title").limit(20);
  return (
    <main className="mx-auto max-w-2xl p-6">
      <h1 className="text-2xl font-semibold">Pantry</h1>
      <ul>{recipes?.map((r) => <li key={r.id}>{r.title}</li>)}</ul>
    </main>
  );
}
