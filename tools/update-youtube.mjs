#!/usr/bin/env node
/**
 * Updates an already uploaded video from its JSON (youtube.url must be set):
 *   node tools/update-youtube.mjs youtube/<file>.json [--description] [--thumbnail]
 * --description  replaces the description with youtube.description (needs the youtube or
 *                youtube.force-ssl scope; the upload-only key is refused with 403)
 * --thumbnail    re-uploads youtube.thumbnail
 * Needs IPM_YOUTUBE_CLIENT_ID, IPM_YOUTUBE_CLIENT_SECRET, IPM_YOUTUBE_REFRESH_TOKEN.
 */
import { readFileSync } from "node:fs";
const [jsonPath] = process.argv.slice(2);
const yt = JSON.parse(readFileSync(jsonPath, "utf8")).youtube;
const id = (yt.url ?? "").split("/").pop();
if (!id) { console.error("youtube.url missing"); process.exit(2); }
const res = await fetch("https://oauth2.googleapis.com/token", { method: "POST", headers: { "Content-Type": "application/x-www-form-urlencoded" },
  body: new URLSearchParams({ client_id: process.env.IPM_YOUTUBE_CLIENT_ID, client_secret: process.env.IPM_YOUTUBE_CLIENT_SECRET, refresh_token: process.env.IPM_YOUTUBE_REFRESH_TOKEN, grant_type: "refresh_token" }) });
const access = (await res.json()).access_token;
if (!access) { console.error("login failed"); process.exit(1); }
const H = { Authorization: `Bearer ${access}` };
if (process.argv.includes("--thumbnail")) {
  const img = readFileSync(yt.thumbnail);
  const r = await fetch(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${id}&uploadType=media`, { method: "POST", headers: { ...H, "Content-Type": "image/jpeg" }, body: img });
  console.log(r.ok ? `OK   thumbnail replaced (${yt.thumbnail})` : `FAIL thumbnail ${r.status} ${(await r.text()).slice(0, 300)}`);
}
if (process.argv.includes("--description")) {
  const g = await (await fetch(`https://www.googleapis.com/youtube/v3/videos?part=snippet&id=${id}`, { headers: H })).json();
  const sn = g.items?.[0]?.snippet;
  if (!sn) { console.log("FAIL could not read the video", JSON.stringify(g).slice(0, 300)); process.exit(1); }
  const body = { id, snippet: { title: sn.title, categoryId: sn.categoryId, tags: sn.tags, defaultLanguage: sn.defaultLanguage, description: yt.description } };
  const r = await fetch("https://www.googleapis.com/youtube/v3/videos?part=snippet", { method: "PUT", headers: { ...H, "Content-Type": "application/json" }, body: JSON.stringify(body) });
  console.log(r.ok ? "OK   description updated" : `FAIL description ${r.status} ${(await r.text()).slice(0, 300)}`);
}
