const http = require('node:http');
const fs = require('node:fs');
http.createServer(async (req, res) => {
  if (req.url === '/api/counter') {
    const upstream = await fetch((process.env.BACKEND_URL || 'http://backend:8080') + '/counter', { method: req.method });
    res.writeHead(upstream.status, { 'Content-Type': 'application/json' });
    return res.end(await upstream.text());
  }
  if (req.url === '/favicon.ico') { res.writeHead(204); return res.end(); }
  res.writeHead(200, { 'Content-Type': 'text/html' });
  res.end(fs.readFileSync(__dirname + '/index.html'));
}).listen(Number(process.env.PORT || 8081), '0.0.0.0');
