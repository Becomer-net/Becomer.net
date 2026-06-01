// LangChain.js + BECOMER — persistent memory adapter
// npm install langchain @langchain/openai becomer
const { BaseMemory } = require('langchain/memory');
const { ConversationChain } = require('langchain/chains');
const { ChatOpenAI } = require('@langchain/openai');
const { Client } = require('becomer');

class BecomerMemory extends BaseMemory {
  constructor(apiKey, options = {}) {
    super();
    this.mem = new Client(apiKey, { userId: options.userId });
    this.memoryKey = options.memoryKey || 'history';
  }

  get memoryVariables() {
    return [this.memoryKey];
  }

  async loadMemoryVariables(inputs) {
    const query = inputs.input || '';
    const memories = await this.mem.recall(query);
    return { [this.memoryKey]: memories.join('\n') };
  }

  async saveContext(inputs, outputs) {
    await this.mem.store(`User: ${inputs.input || ''}`);
    await this.mem.store(`Assistant: ${outputs.response || outputs.output || ''}`);
  }

  async clear() {
    await this.mem.forget();
  }
}

async function main() {
  // ── Single user ─────────────────────────────────────────────────────────────
  const chain = new ConversationChain({
    llm: new ChatOpenAI({ model: 'gpt-4o', apiKey: 'sk-your-openai-key' }),
    memory: new BecomerMemory('bcm_your-api-key'),
  });

  console.log(await chain.call({ input: 'My name is Sarah and I work at Stripe' }));
  console.log(await chain.call({ input: 'What do you know about me?' }));

  // ── Multi-tenant: per-user isolated memory ──────────────────────────────────
  const chainAlice = new ConversationChain({
    llm: new ChatOpenAI({ model: 'gpt-4o', apiKey: 'sk-your-openai-key' }),
    memory: new BecomerMemory('bcm_your-api-key', { userId: 'alice-123' }),
  });
  const chainBob = new ConversationChain({
    llm: new ChatOpenAI({ model: 'gpt-4o', apiKey: 'sk-your-openai-key' }),
    memory: new BecomerMemory('bcm_your-api-key', { userId: 'bob-456' }),
  });
  // Alice and Bob have completely separate memory stores.
}

module.exports = { BecomerMemory };
main().catch(console.error);
