// Test-only HTTP boundary for Docker-free regressions; not shipped with the fixture.
const http = require('node:http');
const fs = require('node:fs');
const path = require('node:path');
const root = process.argv[2];
const files = { '/': ['index.html', 'text/html'], '/app.js': ['app.js', 'text/javascript'], '/style.css': ['style.css', 'text/css'] };
http.createServer((req, res) => {
  if (req.url === '/api/counter') {
    const proxy = http.request(`${process.env.BACKEND_URL}/counter`, { method: req.method }, upstream => {
      res.writeHead(upstream.statusCode, upstream.headers);
      upstream.pipe(res);
    });
    proxy.on('error', () => { res.writeHead(502); res.end(); });
    req.pipe(proxy);
  } else if (files[req.url]) {
    const [name, type] = files[req.url];
    res.writeHead(200, { 'Content-Type': type });
    res.end(fs.readFileSync(path.join(root, name)));
  } else {
    res.writeHead(req.url === '/favicon.ico' ? 204 : 404);
    res.end();
  }
}).listen(Number(process.env.PORT), '127.0.0.1');
