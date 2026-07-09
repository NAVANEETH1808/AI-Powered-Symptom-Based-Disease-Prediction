const fs = require('fs');
const raw = fs.readFileSync('symptoms-data.js', 'utf8');
console.log("Length:", raw.length);
console.log("First 300 chars:", raw.substring(0, 300));
