// OpenAI + BECOMER — persistent memory across conversations
// npm install openai becomer
const OpenAI = require('openai');
const { Client } = require('becomer');

const openai = new OpenAI({ apiKey: 'sk-your-openai-key' });

async function chat(message, mem) {
  const context = await mem.recall(message);

  let system = 'You are a helpful assistant.';
  if (context.length) {
    system += '\n\nWhat you remember about this user:\n' + context.map(m => `- ${m}`).join('\n');
  }

  const response = await openai.chat.completions.create({
    model: 'gpt-4o',
    messages: [
      { role: 'system', content: system },
      { role: 'user', content: message },
    ],
  });
  const reply = response.choices[0].message.content;

  await mem.store(`User: ${message}`);
  await mem.store(`Assistant: ${reply}`);

  return reply;
}

async function main() {
  // ── Single user ─────────────────────────────────────────────────────────────
  const mem = new Client('bcm_your-api-key');
  console.log(await chat("My name is Sarah and I'm building a payments dashboard", mem));
  console.log(await chat('What stack should I use?', mem));

  // ── Multi-tenant ────────────────────────────────────────────────────────────
  const memAlice = new Client('bcm_your-api-key', { userId: 'alice-123' });
  const memBob   = new Client('bcm_your-api-key', { userId: 'bob-456' });

  console.log(await chat('I prefer functional programming', memAlice));
  console.log(await chat('I prefer OOP and Java', memBob));
  // Alice and Bob have completely separate memory stores.
}

main().catch(console.error);
