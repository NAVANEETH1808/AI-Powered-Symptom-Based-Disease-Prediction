const fs = require('fs');
let data = fs.readFileSync('symptoms-data.js', 'utf8');

// The original file is not valid JS/JSON because it has missing colons.
// Let's systematically fix it.
data = data.replace(/"([a-zA-Z\s]+)"\s+\{/g, '"$1": {');
data = data.replace(/"([a-zA-Z\s]+)"\s+\[/g, '"$1": [');
data = data.replace(/"([a-zA-Z\s]+)"\s*;/g, '"$1":');
data = data.replace(/\]\s*"/g, '],\n"');
data = data.replace(/\}\s*"/g, '},\n"');
data = data.replace(/"buttocks" \{/g, '"buttocks": {'); // specific fallback
data = data.replace(/"head" \{/g, '"head": {');
data = data.replace(/"neck" \{/g, '"neck": {');
data = data.replace(/"chest" \{/g, '"chest": {');
data = data.replace(/"arms" \{/g, '"arms": {');
data = data.replace(/"abdomen" \{/g, '"abdomen": {');
data = data.replace(/"pelvis" \{/g, '"pelvis": {');
data = data.replace(/"back" \{/g, '"back": {');
data = data.replace(/"legs" \{/g, '"legs": {');
data = data.replace(/"face" \{/g, '"face": {');
data = data.replace(/"cheeks" \{/g, '"cheeks": {');
data = data.replace(/"mouth" \{/g, '"mouth": {');
data = data.replace(/"lips" \{/g, '"lips": {');

fs.writeFileSync('symptoms-data-fixed.txt', data);
