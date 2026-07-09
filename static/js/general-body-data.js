const symptomData = {
  "General Body": {
    "Pain": ["Body Pain", "Sharp Pain", "Deep Ache", "Throbbing Pain", "Burning Pain", "Stabbing Pain", "Sore Feeling", "Tender Pain"],
    "Weakness": ["Weak Feeling", "Low Energy", "Heavy Body", "Shaky Feeling", "Giving Out", "Low Strength"],
    "Fatigue": ["Extreme Tiredness", "Daytime Sleepiness", "Drained Feeling", "No Energy", "Exhausted Feeling"],
    "Fever Changes": ["Fever", "Chills", "Hot Body", "Cold Feeling", "Night Sweats"],
    "Skin Changes": ["Rash", "Red Skin", "Dry Skin", "Peeling Skin", "Bruising", "Dark Patches"],
    "Swelling": ["Body Swelling", "Puffy Feeling", "Fluid Buildup", "Warm Swelling", "Tender Swelling"],
    "Numbness": ["Tingling", "Pins And Needles", "Numb Feeling", "Electric Feeling", "Reduced Feeling"],
    "Muscle Issues": ["Muscle Pain", "Muscle Tightness", "Cramping", "Muscle Twitching", "Muscle Weakness"],
    "Joint Issues": ["Joint Pain", "Joint Stiffness", "Locked Joint", "Joint Swelling", "Clicking Joints"],
    "Bone Issues": ["Bone Pain", "Deep Bone Ache", "Tender Bones", "Weak Bones"],
    "Circulation Changes": ["Cold Hands", "Cold Feet", "Bulging Veins", "Pale Skin", "Blue Skin"],
    "Balance Issues": ["Poor Balance", "Unsteady Walking", "Dizzy Feeling", "Faint Feeling"],
    "Breathing Changes": ["Short Breathing", "Fast Breathing", "Heavy Breathing", "Breathlessness"],
    "Heart Feelings": ["Heart Racing", "Skipping Beats", "Pounding Chest", "Uneven Heartbeat", "Heart Fluttering"],
    "Body Sensations": ["Body Heaviness", "Warm Feeling", "Cold Feeling", "Crawling Feeling", "Pressure Feeling"]
  },
  "Skin": {
    "Rash": ["Red Rash", "Bumpy Rash", "Spreading Rash", "Patchy Rash", "Blister Rash"],
    "Itching": ["Mild Itching", "Intense Itching", "Persistent Itching", "Crawling Feeling", "Tickling Feeling"],
    "Burning": ["Burning Skin", "Hot Feeling", "Stinging", "Raw Skin", "Warm Skin"],
    "Pain": ["Skin Pain", "Tender Skin", "Sharp Pain", "Sore Feeling", "Throbbing Pain"],
    "Swelling": ["Puffy Skin", "Warm Swelling", "Tender Swelling", "Raised Skin", "Fluid Buildup"],
    "Dryness": ["Dry Skin", "Flaky Skin", "Peeling Skin", "Cracked Skin", "Rough Skin"],
    "Color Changes": ["Red Skin", "Dark Patches", "Pale Skin", "Blue Skin", "Yellow Skin"],
    "Texture Changes": ["Bumpy Skin", "Hard Skin", "Thin Skin", "Loose Skin", "Shiny Skin"],
    "Bleeding": ["Skin Bleeding", "Blood Spots", "Easy Bleeding", "Cracked Bleeding"],
    "Discharge": ["Clear Discharge", "Pus Discharge", "Sticky Discharge", "Wet Skin"],
    "Spots And Marks": ["Red Dots", "White Patches", "Dark Spots", "Bruising", "New Mole"],
    "Temperature Changes": ["Warm Skin", "Cold Skin", "Hot Skin", "Cold To Touch"]
  },
  "Muscles": {
    "Pain": ["Muscle Pain", "Sharp Pain", "Deep Ache", "Sore Feeling", "Throbbing Pain", "Pulling Pain", "Tender Pain", "Burning Pain"],
    "Tightness": ["Muscle Tightness", "Stiff Feeling", "Tight Pull", "Hard Muscle", "Locked Feeling"],
    "Weakness": ["Muscle Weakness", "Weak Feeling", "Low Strength", "Heavy Feeling", "Giving Out", "Shaky Muscles"],
    "Cramping": ["Muscle Cramp", "Night Cramps", "Sudden Cramp", "Tight Cramp", "Muscle Spasm"],
    "Swelling": ["Muscle Swelling", "Puffy Feeling", "Warm Swelling", "Tender Swelling", "Hard Lump"],
    "Numbness": ["Tingling", "Pins And Needles", "Numb Feeling", "Electric Feeling", "Reduced Feeling"],
    "Movement Issues": ["Hard To Move", "Pain Walking", "Pain Lifting", "Pain Stretching", "Pain Bending", "Limited Movement"],
    "Twitching": ["Muscle Twitching", "Muscle Jerking", "Shaking Muscles", "Muscle Jumping"],
    "Burning": ["Hot Feeling", "Warm Muscle", "Stinging", "Burning Muscle"],
    "Skin Changes": ["Red Skin", "Warm Skin", "Bruising", "Rash"],
    "Fatigue": ["Tired Muscles", "Drained Feeling", "Low Energy", "Heavy Body"],
    "Pressure Feeling": ["Pressure Pain", "Pain On Touch", "Deep Pressure"]
  },
  "Bones": {
    "Pain": ["Bone Pain", "Sharp Pain", "Deep Bone Ache", "Throbbing Pain", "Tender Bones", "Stabbing Pain", "Pressure Pain", "Sore Feeling"],
    "Weakness": ["Weak Bones", "Giving Out", "Low Strength", "Heavy Feeling", "Shaky Feeling"],
    "Swelling": ["Bone Swelling", "Puffy Feeling", "Warm Swelling", "Tender Swelling", "Hard Lump"],
    "Stiffness": ["Stiff Feeling", "Hard To Move", "Locked Feeling", "Tight Feeling"],
    "Movement Issues": ["Pain Walking", "Pain Standing", "Pain Lifting", "Pain Bending", "Limited Movement", "Limping"],
    "Burning": ["Burning Pain", "Hot Feeling", "Warm Area", "Stinging"],
    "Numbness": ["Tingling", "Pins And Needles", "Numb Feeling", "Electric Feeling"],
    "Bone Changes": ["Bone Clicking", "Grinding Feeling", "Cracking Sound", "Bone Deformity"],
    "Skin Changes": ["Bruising", "Red Skin", "Warm Skin", "Swollen Skin"],
    "Pressure Feeling": ["Pain On Touch", "Deep Pressure", "Heavy Pressure"],
    "Fracture Feelings": ["Sudden Pain", "Snapping Feeling", "Unable To Move", "Severe Tenderness"],
    "Temperature Changes": ["Warm Bones", "Cold Feeling", "Hot Area"]
  },
  "Joints": {
    "Pain": ["Joint Pain", "Sharp Pain", "Deep Ache", "Throbbing Pain", "Stabbing Pain", "Tender Joint", "Pressure Pain", "Sore Feeling"],
    "Stiffness": ["Joint Stiffness", "Locked Joint", "Hard To Move", "Hard To Bend", "Tight Feeling"],
    "Swelling": ["Joint Swelling", "Puffy Feeling", "Warm Swelling", "Fluid Buildup", "Tender Swelling"],
    "Weakness": ["Weak Joint", "Giving Out", "Low Strength", "Shaky Joint", "Heavy Feeling"],
    "Movement Issues": ["Pain Walking", "Pain Standing", "Pain Bending", "Pain Lifting", "Limited Movement", "Limping"],
    "Clicking": ["Joint Clicking", "Popping Sound", "Grinding Feeling", "Cracking Sound"],
    "Burning": ["Burning Pain", "Hot Feeling", "Warm Joint", "Stinging"],
    "Numbness": ["Tingling", "Pins And Needles", "Numb Feeling", "Electric Feeling"],
    "Skin Changes": ["Red Skin", "Warm Skin", "Bruising", "Rash"],
    "Balance Issues": ["Poor Balance", "Unsteady Walking", "Wobbly Joint"],
    "Pressure Feeling": ["Pain On Touch", "Heavy Pressure", "Deep Pressure"],
    "Temperature Changes": ["Warm Joint", "Cold Joint", "Cold To Touch"]
  },
  "Nerves": {
    "Numbness": ["Numb Feeling", "Reduced Feeling", "Pins And Needles", "Tingling", "Electric Feeling"],
    "Pain": ["Burning Pain", "Sharp Pain", "Stabbing Pain", "Shooting Pain", "Deep Ache", "Tender Pain"],
    "Weakness": ["Weak Feeling", "Giving Out", "Low Strength", "Heavy Feeling", "Shaky Feeling"],
    "Twitching": ["Muscle Twitching", "Muscle Jerking", "Shaking Feeling", "Muscle Jumping"],
    "Sensitivity": ["Pain On Touch", "Sensitive Skin", "Cold Sensitivity", "Heat Sensitivity"],
    "Movement Issues": ["Hard To Move", "Poor Coordination", "Unsteady Walking", "Balance Problems", "Limping"],
    "Burning": ["Hot Feeling", "Warm Feeling", "Stinging", "Crawling Feeling"],
    "Pressure Feeling": ["Pressure Pain", "Tight Feeling", "Heavy Pressure"],
    "Skin Changes": ["Pale Skin", "Blue Skin", "Cold Skin", "Dry Skin"],
    "Temperature Changes": ["Cold Feeling", "Warm Feeling", "Cold To Touch", "Hot Feeling"],
    "Reflex Changes": ["Slow Reflexes", "Jumping Reflexes", "Weak Reflexes"],
    "Balance Issues": ["Poor Balance", "Dizzy Feeling", "Faint Feeling", "Wobbly Feeling"]
  },
  "Blood Vessels": {
    "Pain": ["Vein Pain", "Sharp Pain", "Throbbing Pain", "Burning Pain", "Pressure Pain", "Tender Veins"],
    "Swelling": ["Vein Swelling", "Puffy Feeling", "Bulging Veins", "Warm Swelling", "Fluid Buildup"],
    "Circulation Changes": ["Cold Hands", "Cold Feet", "Cold To Touch", "Blue Skin", "Pale Skin", "Poor Circulation"],
    "Burning": ["Burning Feeling", "Hot Feeling", "Warm Veins", "Stinging"],
    "Pressure Feeling": ["Heavy Pressure", "Pounding Feeling", "Tight Feeling", "Full Feeling"],
    "Skin Changes": ["Red Skin", "Dark Patches", "Shiny Skin", "Bruising", "Warm Skin"],
    "Bleeding": ["Easy Bleeding", "Blood Spots", "Slow Bleeding", "Frequent Bleeding"],
    "Numbness": ["Tingling", "Pins And Needles", "Numb Feeling", "Reduced Feeling"],
    "Weakness": ["Heavy Limbs", "Weak Feeling", "Low Energy", "Tired Legs"],
    "Temperature Changes": ["Cold Skin", "Hot Skin", "Warm Feeling", "Chilly Feeling"],
    "Movement Issues": ["Pain Walking", "Pain Standing", "Leg Heaviness", "Hard To Move"],
    "Visible Vein Changes": ["Twisted Veins", "Bulging Veins", "Spider Veins", "Dark Veins"]
  },
  "Swelling": {
    "General Swelling": ["Body Swelling", "Puffy Feeling", "Fluid Buildup", "Full Feeling", "Heavy Feeling"],
    "Painful Swelling": ["Tender Swelling", "Pressure Pain", "Throbbing Swelling", "Pain On Touch"],
    "Warm Swelling": ["Warm Swelling", "Hot Feeling", "Red Swelling", "Burning Swelling"],
    "Localized Swelling": ["Small Lump", "Hard Lump", "Raised Area", "Bulging"],
    "Soft Tissue Swelling": ["Soft Swelling", "Squishy Feeling", "Loose Swelling", "Moving Lump"],
    "Tightness": ["Tight Skin", "Stretching Feeling", "Pressure Feeling", "Skin Tightness"],
    "Movement Issues": ["Hard To Move", "Pain Walking", "Pain Bending", "Limited Movement"],
    "Skin Changes": ["Red Skin", "Shiny Skin", "Warm Skin", "Dark Patches", "Peeling Skin"],
    "Circulation Changes": ["Cold To Touch", "Pale Skin", "Blue Skin", "Bulging Veins"],
    "Numbness": ["Tingling", "Pins And Needles", "Numb Feeling", "Reduced Feeling"],
    "Fluid Changes": ["Water Retention", "Leaking Fluid", "Wet Skin", "Clear Discharge"],
    "Pressure Changes": ["Heavy Pressure", "Deep Pressure", "Pounding Feeling", "Fullness"]
  },
  "Body Pain": {
    "Sharp Pain": ["Stabbing Pain", "Sudden Pain", "Shooting Pain", "Piercing Pain"],
    "Deep Pain": ["Deep Ache", "Heavy Pain", "Pressure Pain", "Throbbing Pain"],
    "Burning": ["Burning Pain", "Hot Feeling", "Stinging", "Raw Feeling"],
    "Muscle Pain": ["Muscle Soreness", "Pulling Pain", "Cramping", "Tight Pain"],
    "Bone Pain": ["Bone Pain", "Deep Bone Ache", "Tender Bones", "Pain On Touch"],
    "Joint Pain": ["Joint Pain", "Pain Bending", "Locked Joint", "Grinding Feeling"],
    "Nerve Pain": ["Electric Feeling", "Pins And Needles", "Burning Nerves", "Shooting Pain"],
    "Movement Issues": ["Pain Walking", "Pain Standing", "Pain Sitting", "Hard To Move", "Limited Movement"],
    "Weakness": ["Weak Feeling", "Heavy Body", "Giving Out", "Low Strength", "Shaky Feeling"],
    "Stiffness": ["Stiff Feeling", "Tight Body", "Locked Feeling", "Hard To Stretch"],
    "Swelling": ["Tender Swelling", "Warm Swelling", "Puffy Feeling", "Fluid Buildup"],
    "Skin Changes": ["Red Skin", "Bruising", "Warm Skin", "Sensitive Skin"],
    "Fatigue": ["Low Energy", "Drained Feeling", "Extreme Tiredness", "Exhausted Feeling"],
    "Temperature Changes": ["Cold Feeling", "Hot Body", "Chills", "Warm Feeling"]
  }
};

// Export for Node.js
if (typeof module !== 'undefined' && module.exports) {
  module.exports = symptomData;
}

// Log to verify
console.log("Symptoms loaded. Categories:", Object.keys(symptomData));