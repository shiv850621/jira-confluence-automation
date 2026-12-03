export const LOOPBACK_HOST = '127.0.0.1';

const DEFAULT_PORT = 3001;

export function parsePort(value) {
  if (typeof value !== 'string' || !/^\d+$/.test(value)) {
    throw new TypeError('PORT must be an integer from 1 through 65535.');
  }

  const port = Number(value);
  if (!Number.isSafeInteger(port) || port < 1 || port > 65535) {
    throw new RangeError('PORT must be an integer from 1 through 65535.');
  }

  return port;
}

export function readServerConfig(environment = process.env) {
  const portValue = environment.PORT ?? String(DEFAULT_PORT);

  return {
    host: LOOPBACK_HOST,
    port: parsePort(portValue),
  };
}
