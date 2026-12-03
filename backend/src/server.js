import { createApp } from './app.js';
import { readServerConfig } from './config/serverConfig.js';

const { host, port } = readServerConfig();
const app = createApp();

app.listen(port, host, () => {
  console.info(`Weekly status report backend listening on http://${host}:${port}`);
});
