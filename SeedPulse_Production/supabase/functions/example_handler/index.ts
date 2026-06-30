import { withSupabase } from "@supabase/server";

export default {
  fetch: withSupabase({ auth: "user" }, async (_req, ctx) => {
    // ctx.supabase is a scoped client using the user's JWT
    // ctx.supabaseAdmin is an admin client that bypasses RLS
    const { data } = await ctx.supabase.from("todos").select();
    return Response.json(data);
  }),
};
