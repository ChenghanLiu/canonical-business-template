const fs = require('fs');
const files = fs.readdirSync('src/customer');
if (!files.some((f) => f.endsWith('.vue'))) process.exit(1);
console.log('fixture frontend build ok');
