// Anthropic Claude + BECOMER — persistent memory across conversations
// npm install @anthropic-ai/sdk becomer
const Anthropic = require('@anthropic-ai/sdk');
const { Client } = require('becomer');

const claude = new Anthropic({ apiKey: 'sk-ant-your-key' });

async function chat(message, mem) {
  const context = await mem.recall(message);

  let system = 'You are a helpful assistant.';
  if (context.length) {
    system += '\n\nWhat you remember about this user:\n' + context.map(m => `- ${m}`).join('\n');
  }

  const response = await claude.messages.create({
    model: 'claude-opus-4-8',
    max_tokens: 1024,
    system,
    messages: [{ role: 'user', content: message }],
  });
  const reply = response.content[0].text;

  await mem.store(`User: ${message}`);
  await mem.store(`Assistant: ${reply}`);

  return reply;
}

async function main() {
  // ── Single user ─────────────────────────────────────────────────────────────
  const mem = new Client('bcm_your-api-key');
  console.log(await chat("I'm Aravind, I'm building an AI memory product", mem));
  console.log(await chat('What should I focus on for launch?', mem));

  // ── Multi-tenant ────────────────────────────────────────────────────────────
  const memAlice = new Client('bcm_your-api-key', { userId: 'alice-123' });
  const memBob   = new Client('bcm_your-api-key', { userId: 'bob-456' });

  console.log(await chat('I love Rust and systems programming', memAlice));
  console.log(await chat("I'm a data scientist, I use Python daily", memBob));
}

main().catch(console.error);
