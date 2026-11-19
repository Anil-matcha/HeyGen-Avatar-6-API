// Minimal HeyGen Avatar 6 client for the Muapi API (Node 18+).
const BASE = "https://api.muapi.ai/api/v1";

function headers() {
  const key = process.env.MUAPI_API_KEY;
  if (!key) throw new Error("Set MUAPI_API_KEY first");
  return { "x-api-key": key, "Content-Type": "application/json" };
}

async function submitAndWait(endpoint, body, { pollMs = 3000, timeoutMs = 1200000 } = {}) {
  const submit = await fetch(`${BASE}/${endpoint}`, { method: "POST", headers: headers(), body: JSON.stringify(body) });
  if (!submit.ok) throw new Error(`Submit failed: ${submit.status} ${await submit.text()}`);
  const { request_id: requestId } = await submit.json();

  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    const res = await fetch(`${BASE}/predictions/${requestId}/result`, { headers: headers() });
    if (!res.ok) throw new Error(`Poll failed: ${res.status} ${await res.text()}`);
    const data = await res.json();
    if (data.status === "completed") return data.outputs[0];
    if (data.status === "failed") throw new Error(`Request ${requestId} failed: ${data.error ?? JSON.stringify(data)}`);
    await new Promise((r) => setTimeout(r, pollMs));
  }
  throw new Error(`Request ${requestId} did not finish in time; check it before resubmitting`);
}

const endpoint = (turbo) => (turbo ? "heygen-avatar-6-turbo" : "heygen-avatar-6");

export function photoToVideo(photoUrl, audioUrl, { turbo = false, resolution = "1080p", prompt } = {}) {
  const body = { images_list: [photoUrl], audio_url: audioUrl, resolution };
  if (prompt) body.prompt = prompt;
  return submitAndWait(endpoint(turbo), body);
}

export function publicAvatarVideo(avatar, { text, audioUrl, voice = "Warm Pro Narrator", aspectRatio = "16:9", turbo = false, resolution = "1080p", prompt } = {}) {
  if (Boolean(text) === Boolean(audioUrl)) throw new Error("send exactly one of text or audioUrl");
  const body = { avatar, aspect_ratio: aspectRatio, resolution };
  if (text) Object.assign(body, { text, voice });
  else body.audio_url = audioUrl;
  if (prompt) body.prompt = prompt;
  return submitAndWait(endpoint(turbo), body);
}

if (import.meta.url === `file://${process.argv[1]}`) {
  console.log(await publicAvatarVideo("Abigail Office Front", { text: "Welcome to our product tour.", turbo: true }));
}
