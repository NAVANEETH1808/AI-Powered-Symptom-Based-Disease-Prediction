import symptomsData from "./symptoms-data.js";

console.log("FULL DATA:");
console.log(symptomsData);

console.log("HEAD:");
console.log(symptomsData.Head);

console.log("HEAD SYMPTOMS:");
console.log(symptomsData.Head.symptoms);

console.log("EYES:");
console.log(symptomsData.Head.symptoms.eyes);

console.log("EYES VISION PROBLEM:");
console.log(
  symptomsData.Head.symptoms.eyes["Vision Problem"]
);

console.log("LIGHT SENSITIVITY:");
console.log(
  symptomsData.Head.symptoms.eyes["Light Sensitivity"]
);