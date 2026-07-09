const fs = require('fs');

let raw = fs.readFileSync('symptoms-data.js', 'utf8');

// Fix syntax missing colons
raw = raw.replace(/"([^"]+)"\s*\{/g, '"$1": {');
raw = raw.replace(/"([^"]+)"\s*\[/g, '"$1": [');
raw = raw.replace(/"([^"]+)"\s*;\s*\[/g, '"$1": [');
raw = raw.replace(/\]\s*"/g, '],\n"');
raw = raw.replace(/\}\s*"/g, '},\n"');

let indexOfConst = raw.indexOf('const SYMPTOM_RELATIONS');
let inner = indexOfConst !== -1 ? raw.substring(0, indexOfConst) : raw;

inner = inner.trim();
if (!inner.startsWith('{')) inner = '{' + inner;
if (inner.endsWith('};')) inner = inner.substring(0, inner.length - 2) + '}';
if (inner.endsWith(';')) inner = inner.substring(0, inner.length - 1);

let wrappedObjStr = inner.replace(/,\s*\}/g, '}').replace(/,\s*\]/g, ']');

let mainObj = {};
try {
   mainObj = new Function('return ' + wrappedObjStr)();
   console.log("Parsed main object fine.");
} catch (e) {
   fs.writeFileSync('error.log', e.message + '\n\n' + wrappedObjStr);
   console.error("Syntax error in wrappedObjStr!", e.message);
   process.exit(1);
}

const parts = ['head', 'neck', 'chest', 'arms', 'abdomen', 'pelvis', 'back', 'buttocks', 'legs', 'general body', 'general health problems'];

function toVarName(str) {
    if (str === 'general body') return 'GENERAL_BODY';
    if (str === 'general health problems') return 'GENERAL_HEALTH';
    return str.replace(/ /g, '_').toUpperCase();
}

parts.forEach(part => {
    let dataObj = mainObj[part] || mainObj[part.toLowerCase()] || mainObj[part.toUpperCase()] || {};
    
    // Check if empty, then check substring matches
    if (Object.keys(dataObj).length === 0) {
        for (let k of Object.keys(mainObj)) {
            if (k.toLowerCase() === part.toLowerCase()) {
                dataObj = mainObj[k];
                break;
            }
        }
    }

    const feelingsObj = {};
    for (let sub in dataObj) {
        feelingsObj[sub] = Object.keys(dataObj[sub]);
    }

    const vn = toVarName(part);
    const code = `export const ${vn}_FEELINGS = ${JSON.stringify(feelingsObj, null, 2)};\n\n` +
                 `export const ${vn}_SYMPTOMS = ${JSON.stringify(dataObj, null, 2)};\n`;

    const fileName = part.replace(/ /g, '-') + '-data.js';
    fs.writeFileSync(fileName, code, 'utf8');
});

const indexCode = `
import * as HeadData from "./head-data.js";
import * as NeckData from "./neck-data.js";
import * as ChestData from "./chest-data.js";
import * as ArmsData from "./arms-data.js";
import * as AbdomenData from "./abdomen-data.js";
import * as PelvisData from "./pelvis-data.js";
import * as BackData from "./back-data.js";
import * as ButtocksData from "./buttocks-data.js";
import * as LegsData from "./legs-data.js";
import * as GeneralBodyData from "./general-body-data.js";
import * as GeneralHealthData from "./general-health-data.js";

export const BODY_DATA = {
  head: HeadData,
  neck: NeckData,
  chest: ChestData,
  arms: ArmsData,
  abdomen: AbdomenData,
  pelvis: PelvisData,
  back: BackData,
  buttocks: ButtocksData,
  legs: LegsData,
  generalBody: GeneralBodyData,
  generalHealth: GeneralHealthData
};
`;
fs.writeFileSync('symptoms-index.js', indexCode.trim(), 'utf8');

console.log("Done extracting.");
