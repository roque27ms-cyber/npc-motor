// Despertador del motor de NPC Latino (Cloudflare Worker «despertador-npc», cuenta npclatinord).
// Cada 15 minutos lanza el workflow motor.yml de GitHub. GitHub no dispara su propio horario en este repo.
// Secreto del Worker: GH_TOKEN = token fine-grained «Despertador motor NPC» (solo npc-motor, Actions: lectura y escritura).
const REPO = 'roque27ms-cyber/npc-motor';

async function despertar(env) {
  const r = await fetch(`https://api.github.com/repos/${REPO}/actions/workflows/motor.yml/dispatches`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${env.GH_TOKEN}`,
      Accept: 'application/vnd.github+json',
      'User-Agent': 'npclatino-despertador',
      'X-GitHub-Api-Version': '2022-11-28',
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ ref: 'main' }),
  });
  return r.status;
}

export default {
  async scheduled(event, env, ctx) {
    const s = await despertar(env);
    console.log(`motor NPC: GitHub respondió ${s}`);
    if (s !== 204) throw new Error(`GitHub respondió ${s}`);
  },
  async fetch() {
    return new Response('Despertador del motor NPC Latino: activo (corre cada 15 min).');
  },
};
