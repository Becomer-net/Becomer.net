export interface ClientOptions {
  /** Default sub-user ID for multi-tenant apps. Applied to all calls unless overridden. */
  userId?: string;
  /** Override the API base URL. Defaults to https://becomer.net */
  baseUrl?: string;
}

export interface CallOptions {
  /** Sub-user ID for this call only. Overrides the constructor-level userId. */
  userId?: string;
}

export interface RecallOptions extends CallOptions {
  /** Number of memories to return. Default: 5 */
  topK?: number;
}

export declare class BecomerError extends Error {
  status?: number;
}

export declare class Client {
  constructor(apiKey: string, options?: ClientOptions);

  /** Store a memory. */
  store(content: string, opts?: CallOptions): Promise<{ ok: boolean }>;

  /** Recall relevant memories for a query. */
  recall(query: string, opts?: RecallOptions): Promise<string[]>;

  /** Delete all memories (or a sub-user's memories if userId is set). */
  forget(opts?: CallOptions): Promise<{ ok: boolean }>;

  /** Consolidate working memory into long-term storage. */
  sync(opts?: CallOptions): Promise<{ ok: boolean }>;
}
