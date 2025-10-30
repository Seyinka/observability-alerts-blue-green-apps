const express = require('express');
const app = express();

const APP_POOL = process.env.APP_POOL || 'unknown';
const RELEASE_ID = process.env.RELEASE_ID || 'v0.0.0';
const PORT = process.env.PORT || 3000;

let chaosMode = null;

app.use(express.json());

app.use((req, res, next) => {
  if (chaosMode === 'error' && !req.path.startsWith('/chaos')) {
    return res.status(500).json({ error: 'Chaos mode active' });
  }
  if (chaosMode === 'timeout' && !req.path.startsWith('/chaos')) {
    return setTimeout(() => {
      res.status(500).json({ error: 'Timeout' });
    }, 30000);
  }
  next();
});

app.use((req, res, next) => {
  res.setHeader('X-App-Pool', process.env.APP_POOL);  
  res.setHeader('X-Release-Id', process.env.RELEASE_ID); 
  next();
});

app.get('/version', (req, res) => {
  res.setHeader('X-App-Pool', APP_POOL);
  res.setHeader('X-Release-Id', RELEASE_ID);
  res.json({ status: 'ok', pool: APP_POOL, release: RELEASE_ID });
});

app.get('/healthz', (req, res) => {
  res.json({ status: 'healthy' });
});

app.post('/chaos/start', (req, res) => {
  chaosMode = req.query.mode || 'error';
  console.log(`Chaos started: ${chaosMode}`);
  res.json({ chaos: 'started', mode: chaosMode });
});

app.post('/chaos/stop', (req, res) => {
  chaosMode = null;
  console.log('Chaos stopped');
  res.json({ chaos: 'stopped' });
});

app.get('/', (req, res) => {
  res.send(`[${APP_POOL}] Hello from the ${APP_POOL} app, this is seyitan's custom blue-green nodejs app, release ${RELEASE_ID}!`);
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`[${APP_POOL}] Server on port ${PORT}`);
});