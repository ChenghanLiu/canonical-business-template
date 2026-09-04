const http = require('node:http');
const fs = require('node:fs');
const file = process.env.STATE_FILE || '/tmp/acceptance-counter.json';
function read() { try { return JSON.parse(fs.readFileSync(file)); } catch { return { count: 0 }; } }
function save(value) { fs.writeFileSync(file, JSON.stringify(value)); return value; }
http.createServer((req, res) => {
  let value;
  if (req.url === '/health') value = { ready: true };
  else if (req.url === '/reset' && req.method === 'POST') value = save({ count: 0 });
  else if (req.url === '/counter' && req.method === 'POST') {
    const state = read();
    state.count += 2;
    value = save(state);
  } else if (req.url === '/counter' && req.method === 'GET') value = read();
  else { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': 'application/json' });
  res.end(JSON.stringify(value));
}).listen(Number(process.env.PORT || 8080), '0.0.0.0');
