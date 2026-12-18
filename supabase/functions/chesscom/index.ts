// Reads public Chess.com player data for the app. Browsers can't set the User-Agent Chess.com asks for,
// and Chess.com doesn't reliably allow cross-site reads, so the app asks through here.
// Only player profile, stats and game-archive paths are allowed.
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type",
};
const OK = /^player\/[a-z0-9_-]{1,40}(\/stats|\/games\/archives|\/games\/\d{4}\/\d{2}(\/pgn)?)?$/;
const UA = "OpeningTrainer/1.0 (+https://marcussledge144-design.github.io/openingtrainer/; chess training web app)";

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "GET") return new Response("method not allowed", { status: 405, headers: cors });
  const p = (new URL(req.url).searchParams.get("p") ?? "").toLowerCase();
  if (!OK.test(p)) return new Response(JSON.stringify({ error: "bad path" }), { status: 400, headers: { ...cors, "Content-Type": "application/json" } });
  try {
    const r = await fetch("https://api.chess.com/pub/" + p, { headers: { "User-Agent": UA, Accept: p.endsWith("/pgn") ? "application/x-chess-pgn" : "application/json" } });
    const body = await r.arrayBuffer();
    return new Response(body, {
      status: r.status,
      headers: { ...cors, "Content-Type": r.headers.get("content-type") ?? "application/json", "Cache-Control": "public, max-age=300" },
    });
  } catch (_e) {
    return new Response(JSON.stringify({ error: "chess.com unreachable" }), { status: 502, headers: { ...cors, "Content-Type": "application/json" } });
  }
});

