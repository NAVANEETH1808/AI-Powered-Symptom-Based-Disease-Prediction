const fs = require('fs');
let raw = fs.readFileSync('symptoms-data.js', 'utf8');

const regex = new RegExp('"{0,1}buttocks"{0,1}\\s*[:]?\\s*\\{[\\s\\S]*?(?="\\w+"\\s*[:]?\\s*\\{|const [A-Z_]+\\s*=|$)', 'i');
let chunk = raw.match(regex)[0];
console.log("Chunk length:", chunk.length);

chunk = chunk.replace(/"([^"]+)"\s*\{/g, '"$1": {');
chunk = chunk.replace(/"([^"]+)"\s*\[/g, '"$1": [');
chunk = chunk.replace(/"([^"]+)"\s*;/g, '"$1":');

let wrapped = `{ ${chunk} }`;
wrapped = wrapped.replace(/\]\s*"/g, '],\n"');
wrapped = wrapped.replace(/\}\s*"/g, '},\n"');
wrapped = wrapped.replace(/,\s*\}/g, '}');
wrapped = wrapped.replace(/,\s*\]/g, ']');

try {
    let obj = new Function('return ' + wrapped)();
    console.log("Parsed OK!");
} catch (err) {
    console.log("Error:", err.message);
    const lines = wrapped.split('\n');
    lines.forEach((l, i) => console.log(i+1, l.trim()));
}
