// Quickstart — store and recall memories
// Get your free API key at https://becomer.net
const { Client } = require('becomer');

async function main() {
  // ── Single user ─────────────────────────────────────────────────────────────
  const mem = new Client('bcm_your-api-key');

  await mem.store('My name is Sarah and I work at Stripe');
  await mem.store('I prefer concise answers and I use Node.js 20');

  const results = await mem.recall('who is the user?');
  console.log(results);
  // → ['My name is Sarah and I work at Stripe', ...]

  // ── Multi-tenant: one key, many users ───────────────────────────────────────
  const memAlice = new Client('bcm_your-api-key', { userId: 'alice-123' });
  const memBob   = new Client('bcm_your-api-key', { userId: 'bob-456' });

  await memAlice.store('Alice prefers TypeScript');
  await memBob.store('Bob prefers Python');

  console.log(await memAlice.recall('language preference')); // → Alice's only
  console.log(await memBob.recall('language preference'));   // → Bob's only

  // Or override per-call:
  const mem2 = new Client('bcm_your-api-key');
  await mem2.store('Charlie loves Rust', { userId: 'charlie-789' });
  console.log(await mem2.recall('languages', { userId: 'charlie-789' }));
}

main().catch(console.error);
