const http = require('node:http');
const fs = require('node:fs');
const file = process.env.STATE_FILE;
function read() {
  try { return JSON.parse(fs.readFileSync(file)); }
  catch { return {enabled: true, record: {state: 'LOCKED'}, count: 0}; }
}
http.createServer((req, res) => {
  const state = read();
  let status = 200, body = state;
  if (req.url === '/health') body = {ready: true};
  else if (req.url === '/session') status = state.enabled ? 200 : 401;
  else if (req.url === '/disable' && req.method === 'POST') state.enabled = false;
  else if (req.url === '/disconnect-disable' && req.method === 'POST') {
    state.enabled = false;
    fs.writeFileSync(file, JSON.stringify(state));
    return req.socket.destroy();
  }
  else if (req.url === '/unlock' && req.method === 'POST') state.record.state = 'DRAFT';
  else if (req.url === '/record') {
    if (!state.record) status = 404;
    else if (req.method !== 'GET' && state.record.state === 'LOCKED') status = 409;
    else if (req.method === 'DELETE') state.record = null;
    body = state.record;
  } else if (req.url === '/slow') {
    return setTimeout(() => { res.writeHead(200, {'Content-Type': 'application/json'}); res.end(JSON.stringify(state)); }, 800);
  } else if (req.url === '/counter' && req.method === 'POST') state.count += 1;
  else if (req.url !== '/counter') status = 404;
  if (req.method !== 'GET') fs.writeFileSync(file, JSON.stringify(state));
  res.writeHead(status, {'Content-Type': 'application/json'});
  res.end(JSON.stringify(body));
}).listen(Number(process.env.PORT), '127.0.0.1');
