import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import {
  LOOPBACK_HOST,
  parsePort,
  readServerConfig,
} from './serverConfig.js';

describe('server configuration', () => {
  it('uses the loopback interface and default port', () => {
    assert.deepEqual(readServerConfig({}), {
      host: LOOPBACK_HOST,
      port: 3001,
    });
  });

  it('accepts a configured port in range', () => {
    assert.equal(parsePort('8080'), 8080);
    assert.equal(parsePort('65535'), 65535);
  });

  it('rejects invalid ports', () => {
    for (const value of ['', '0', '65536', '3000x', '1.5']) {
      assert.throws(() => parsePort(value), /PORT must be an integer/);
    }
  });
});
