'use strict';

const BASE_URL = 'https://becomer.net';

class BecomerError extends Error {
  constructor(message, status) {
    super(message);
    this.name = 'BecomerError';
    this.status = status;
  }
}

class Client {
  /**
   * @param {string} apiKey - Your BECOMER API key (starts with bcm_)
   * @param {object} [options]
   * @param {string} [options.userId] - Default sub-user ID for multi-tenant apps
   * @param {string} [options.baseUrl] - Override API base URL
   */
  constructor(apiKey, options = {}) {
    if (!apiKey) throw new BecomerError('apiKey is required');
    this._key = apiKey;
    this._userId = options.userId || null;
    this._base = (options.baseUrl || BASE_URL).replace(/\/$/, '');
  }

  _body(base, opts = {}) {
    const uid = opts.userId !== undefined ? opts.userId : this._userId;
    if (uid) return { ...base, user_id: uid };
    return base;
  }

  async _request(method, path, body) {
    const url = this._base + path;
    const res = await fetch(url, {
      method,
      headers: {
        Authorization: `Bearer ${this._key}`,
        'Content-Type': 'application/json',
      },
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      throw new BecomerError(`HTTP ${res.status}: ${text}`, res.status);
    }
    return res.json();
  }

  /**
   * Store a memory.
   * @param {string} content
   * @param {object} [opts]
   * @param {string} [opts.userId] - Override sub-user for this call
   */
  async store(content, opts = {}) {
    return this._request('POST', '/v1/store', this._body({ content }, opts));
  }

  /**
   * Recall relevant memories for a query.
   * @param {string} query
   * @param {object} [opts]
   * @param {number} [opts.topK=5]
   * @param {string} [opts.userId]
   * @returns {Promise<string[]>}
   */
  async recall(query, opts = {}) {
    const { topK = 5, userId } = opts;
    const result = await this._request(
      'POST', '/v1/recall',
      this._body({ query, top_k: topK }, { userId })
    );
    return result.memories || [];
  }

  /**
   * Delete all memories (or a sub-user's memories if userId is set).
   * @param {object} [opts]
   * @param {string} [opts.userId]
   */
  async forget(opts = {}) {
    return this._request('POST', '/v1/forget', this._body({ forget_all: true }, opts));
  }

  /**
   * Consolidate working memory into long-term storage.
   * @param {object} [opts]
   * @param {string} [opts.userId]
   */
  async sync(opts = {}) {
    return this._request('POST', '/v1/sync', this._body({}, opts));
  }
}

module.exports = { Client, BecomerError };
