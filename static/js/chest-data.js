const bodySymptomsData = {
  "Chest": {
    "All Chest Symptoms": {
      "Pain": ["Sharp Pain", "Dull Pain", "Burning Pain", "Stabbing Pain", "Aching Pain", "Chest Pain", "Muscle Pain", "Rib Pain", "Deep Pain", "Tender Pain"],
      "Tightness": ["Chest Tightness", "Breathing Tightness", "Mild Tightness", "Severe Tightness", "Constant Tightness", "Sudden Tightness", "Exercise Tightness", "Stress Tightness", "Rib Tightness", "Internal Tightness"],
      "Heaviness": ["Heavy Chest", "Chest Heaviness", "Upper Chest Heaviness", "Side Chest Heaviness", "Constant Heaviness", "Breathing Heaviness", "Pressure Feeling", "Weighted Feeling", "Deep Heaviness", "Body Heaviness"],
      "Burning": ["Mild Burning", "Severe Burning", "Internal Burning", "Skin Burning", "Heat Sensation", "Warm Burning", "Burning Tightness", "Sharp Burning", "Acid Burning", "Chest Burning"],
      "Breathing Problem": ["Shortness Of Breath", "Painful Breathing", "Rapid Breathing", "Heavy Breathing", "Breathing Difficulty", "Restricted Breathing", "Deep Breath Pain", "Breathlessness", "Shallow Breathing", "Wheezing"],
      "Fast Heartbeat": ["Fast Heartbeat", "Racing Heart", "Strong Heartbeat", "Irregular Heartbeat", "Pounding Heartbeat", "Skipped Heartbeat", "Chest Fluttering", "Heart Palpitations", "Sudden Heart Racing", "Heavy Heartbeat"],
      "Swelling": ["Mild Swelling", "Severe Swelling", "Soft Swelling", "Hard Swelling", "Tender Swelling", "Painful Swelling", "Warm Swelling", "Red Swelling", "Localized Swelling", "Inflamed Swelling"],
      "Numbness": ["Chest Numbness", "Mild Numbness", "Severe Numbness", "Tingling", "Pins And Needles", "Patchy Numbness", "Burning Numbness", "Skin Numbness", "Side Chest Numbness", "Upper Chest Numbness"],
      "Weakness": ["Chest Weakness", "Body Weakness", "Muscle Weakness", "Low Energy", "Breathing Weakness", "Exercise Weakness", "Sudden Weakness", "Movement Weakness", "Physical Weakness", "Chest Fatigue"],
      "Cold Feeling": ["Cold Chest Feeling", "Cold Sensation", "Chilled Chest", "Cold Tightness", "Cold Burning", "Cold Skin Feeling", "Sudden Cold Feeling", "Cold Numbness", "Internal Cold Feeling", "Cool Chest Sensation"]
    },
    "Upper Chest": {
      "Pain": ["Sharp Pain", "Dull Pain", "Burning Pain", "Stabbing Pain", "Aching Pain", "Upper Chest Pain", "Muscle Pain", "Deep Pain", "Tender Pain", "Movement Pain"],
      "Tightness": ["Chest Tightness", "Upper Tightness", "Breathing Tightness", "Exercise Tightness", "Stress Tightness", "Sudden Tightness", "Constant Tightness", "Internal Tightness", "Rib Tightness", "Mild Tightness"],
      "Heaviness": ["Heavy Chest", "Upper Chest Heaviness", "Pressure Feeling", "Weighted Feeling", "Breathing Heaviness", "Constant Heaviness", "Deep Heaviness", "Movement Heaviness", "Stress Heaviness", "Body Heaviness"],
      "Burning": ["Mild Burning", "Severe Burning", "Internal Burning", "Skin Burning", "Heat Sensation", "Warm Burning", "Burning Tightness", "Sharp Burning", "Chest Burning", "Acid Burning"],
      "Breathing Problem": ["Shortness Of Breath", "Painful Breathing", "Rapid Breathing", "Heavy Breathing", "Breathing Difficulty", "Restricted Breathing", "Deep Breath Pain", "Breathlessness", "Shallow Breathing", "Wheezing"],
      "Fast Heartbeat": ["Fast Heartbeat", "Racing Heart", "Strong Heartbeat", "Irregular Heartbeat", "Pounding Heartbeat", "Skipped Heartbeat", "Chest Fluttering", "Heart Palpitations", "Sudden Heart Racing", "Heavy Heartbeat"],
      "Swelling": ["Mild Swelling", "Severe Swelling", "Soft Swelling", "Hard Swelling", "Tender Swelling", "Painful Swelling", "Warm Swelling", "Red Swelling", "Localized Swelling", "Inflamed Swelling"],
      "Collar Tightness": ["Collar Tightness", "Neck Base Tightness", "Upper Chest Pulling", "Collar Pressure", "Collar Muscle Tightness", "Shoulder Tightness", "Front Neck Tightness", "Upper Muscle Tightness", "Bone Tightness", "Movement Tightness"],
      "Numbness": ["Chest Numbness", "Upper Chest Numbness", "Mild Numbness", "Severe Numbness", "Tingling", "Pins And Needles", "Patchy Numbness", "Burning Numbness", "Skin Numbness", "Cold Numbness"],
      "Weakness": ["Chest Weakness", "Body Weakness", "Muscle Weakness", "Low Energy", "Breathing Weakness", "Exercise Weakness", "Sudden Weakness", "Movement Weakness", "Physical Weakness", "Chest Fatigue"]
    },
    "Side Chest": {
      "Pain": ["Sharp Pain", "Dull Pain", "Burning Pain", "Stabbing Pain", "Aching Pain", "Side Chest Pain", "Rib Pain", "Muscle Pain", "Tender Pain", "Movement Pain"],
      "Rib Tightness": ["Rib Tightness", "Side Tightness", "Breathing Tightness", "Pulling Tightness", "Exercise Tightness", "Constant Tightness", "Sudden Tightness", "Muscle Tightness", "Deep Tightness", "Internal Tightness"],
      "Burning": ["Mild Burning", "Severe Burning", "Internal Burning", "Skin Burning", "Heat Sensation", "Warm Burning", "Burning Tightness", "Sharp Burning", "Side Burning", "Rib Burning"],
      "Swelling": ["Mild Swelling", "Severe Swelling", "Soft Swelling", "Hard Swelling", "Tender Swelling", "Painful Swelling", "Warm Swelling", "Red Swelling", "Localized Swelling", "Inflamed Swelling"],
      "Numbness": ["Chest Numbness", "Side Chest Numbness", "Mild Numbness", "Severe Numbness", "Tingling", "Pins And Needles", "Patchy Numbness", "Burning Numbness", "Skin Numbness", "Cold Numbness"],
      "Muscle Pulling": ["Pulling Pain", "Stretching Pain", "Muscle Pulling", "Side Muscle Tightness", "Movement Pulling", "Exercise Pulling", "Sharp Pulling", "Deep Muscle Pulling", "Twisting Pain", "Rib Pulling"],
      "Tenderness": ["Touch Tenderness", "Muscle Tenderness", "Rib Tenderness", "Skin Tenderness", "Bone Tenderness", "Painful Touch", "Localized Tenderness", "Warm Tenderness", "Deep Tenderness", "Sharp Tenderness"],
      "Breathing Problem": ["Shortness Of Breath", "Painful Breathing", "Rapid Breathing", "Heavy Breathing", "Breathing Difficulty", "Restricted Breathing", "Deep Breath Pain", "Breathlessness", "Shallow Breathing", "Wheezing"],
      "Side Heaviness": ["Heavy Side Chest", "Weighted Feeling", "Pressure Feeling", "Constant Heaviness", "Deep Heaviness", "Breathing Heaviness", "Movement Heaviness", "Internal Heaviness", "Muscle Heaviness", "Rib Heaviness"],
      "Cold Feeling": ["Cold Chest Feeling", "Cold Sensation", "Chilled Chest", "Cold Tightness", "Cold Burning", "Cold Skin Feeling", "Sudden Cold Feeling", "Cold Numbness", "Internal Cold Feeling", "Cool Chest Sensation"]
    },
    "Sternum": {
      "Pain": ["Sharp Pain", "Dull Pain", "Burning Pain", "Stabbing Pain", "Aching Pain", "Center Chest Pain", "Bone Pain", "Tender Pain", "Movement Pain", "Deep Pain"],
      "Heaviness": ["Heavy Chest", "Center Heaviness", "Pressure Feeling", "Weighted Feeling", "Breathing Heaviness", "Constant Heaviness", "Deep Heaviness", "Movement Heaviness", "Bone Heaviness", "Internal Heaviness"],
      "Burning": ["Mild Burning", "Severe Burning", "Internal Burning", "Skin Burning", "Heat Sensation", "Warm Burning", "Burning Tightness", "Sharp Burning", "Center Burning", "Bone Burning"],
      "Bone Clicking": ["Bone Clicking", "Chest Clicking", "Popping Feeling", "Cracking Feeling", "Movement Clicking", "Stretching Clicking", "Bone Friction", "Grinding Feeling", "Repeated Clicking", "Deep Clicking"],
      "Tenderness": ["Touch Tenderness", "Bone Tenderness", "Muscle Tenderness", "Skin Tenderness", "Painful Touch", "Localized Tenderness", "Warm Tenderness", "Deep Tenderness", "Sharp Tenderness", "Center Tenderness"],
      "Center Tightness": ["Center Tightness", "Chest Tightness", "Breathing Tightness", "Internal Tightness", "Bone Tightness", "Constant Tightness", "Sudden Tightness", "Movement Tightness", "Pressure Tightness", "Deep Tightness"],
      "Swelling": ["Mild Swelling", "Severe Swelling", "Soft Swelling", "Hard Swelling", "Tender Swelling", "Painful Swelling", "Warm Swelling", "Red Swelling", "Localized Swelling", "Inflamed Swelling"],
      "Breathing Problem": ["Shortness Of Breath", "Painful Breathing", "Rapid Breathing", "Heavy Breathing", "Breathing Difficulty", "Restricted Breathing", "Deep Breath Pain", "Breathlessness", "Shallow Breathing", "Wheezing"],
      "Warm Feeling": ["Warm Chest Feeling", "Heat Sensation", "Internal Warmth", "Bone Warmth", "Skin Warmth", "Localized Heat", "Burning Warmth", "Center Warmth", "Sudden Warm Feeling", "Constant Warmth"],
      "Numbness": ["Chest Numbness", "Center Chest Numbness", "Mild Numbness", "Severe Numbness", "Tingling", "Pins And Needles", "Patchy Numbness", "Burning Numbness", "Skin Numbness", "Cold Numbness"]
    },
    "Rib Cage": {
      "Rib Pain": ["Sharp Rib Pain", "Dull Rib Pain", "Burning Rib Pain", "Stabbing Rib Pain", "Aching Rib Pain", "Side Rib Pain", "Movement Rib Pain", "Touch Rib Pain", "Deep Rib Pain", "Tender Rib Pain"],
      "Bone Clicking": ["Bone Clicking", "Rib Clicking", "Popping Feeling", "Cracking Feeling", "Movement Clicking", "Stretching Clicking", "Bone Friction", "Grinding Feeling", "Repeated Clicking", "Deep Clicking"],
      "Tenderness": ["Touch Tenderness", "Rib Tenderness", "Bone Tenderness", "Muscle Tenderness", "Painful Touch", "Localized Tenderness", "Warm Tenderness", "Deep Tenderness", "Sharp Tenderness", "Side Tenderness"],
      "Muscle Pulling": ["Pulling Pain", "Stretching Pain", "Muscle Pulling", "Rib Muscle Tightness", "Movement Pulling", "Exercise Pulling", "Sharp Pulling", "Deep Muscle Pulling", "Twisting Pain", "Side Pulling"],
      "Burning": ["Mild Burning", "Severe Burning", "Internal Burning", "Skin Burning", "Heat Sensation", "Warm Burning", "Burning Tightness", "Sharp Burning", "Rib Burning", "Side Burning"],
      "Rib Tightness": ["Rib Tightness", "Side Tightness", "Breathing Tightness", "Pulling Tightness", "Exercise Tightness", "Constant Tightness", "Sudden Tightness", "Muscle Tightness", "Deep Tightness", "Internal Tightness"],
      "Swelling": ["Mild Swelling", "Severe Swelling", "Soft Swelling", "Hard Swelling", "Tender Swelling", "Painful Swelling", "Warm Swelling", "Red Swelling", "Localized Swelling", "Inflamed Swelling"],
      "Breathing Problem": ["Shortness Of Breath", "Painful Breathing", "Rapid Breathing", "Heavy Breathing", "Breathing Difficulty", "Restricted Breathing", "Deep Breath Pain", "Breathlessness", "Shallow Breathing", "Wheezing"],
      "Numbness": ["Rib Numbness", "Side Numbness", "Mild Numbness", "Severe Numbness", "Tingling", "Pins And Needles", "Patchy Numbness", "Burning Numbness", "Skin Numbness", "Cold Numbness"],
      "Cold Feeling": ["Cold Rib Feeling", "Cold Sensation", "Chilled Ribs", "Cold Tightness", "Cold Burning", "Cold Skin Feeling", "Sudden Cold Feeling", "Cold Numbness", "Internal Cold Feeling", "Cool Rib Sensation"]
    },
    "Breasts": {
      "Pain": ["Sharp Pain", "Dull Pain", "Burning Pain", "Stabbing Pain", "Aching Pain", "Breast Pain", "Touch Pain", "Movement Pain", "Deep Pain", "Tender Pain"],
      "Tenderness": ["Touch Tenderness", "Skin Tenderness", "Muscle Tenderness", "Painful Touch", "Localized Tenderness", "Warm Tenderness", "Deep Tenderness", "Sharp Tenderness", "Breast Tenderness", "Sensitive Tenderness"],
      "Swelling": ["Mild Swelling", "Severe Swelling", "Soft Swelling", "Hard Swelling", "Tender Swelling", "Painful Swelling", "Warm Swelling", "Red Swelling", "Localized Swelling", "Inflamed Swelling"],
      "Burning": ["Mild Burning", "Severe Burning", "Internal Burning", "Skin Burning", "Heat Sensation", "Warm Burning", "Burning Tightness", "Sharp Burning", "Breast Burning", "Deep Burning"],
      "Skin Changes": ["Redness", "Rash", "Itching", "Dry Skin", "Peeling Skin", "Dark Patches", "Sensitive Skin", "Warm Skin", "Skin Irritation", "Skin Thickening"],
      "Heaviness": ["Heavy Feeling", "Breast Heaviness", "Weighted Feeling", "Constant Heaviness", "Movement Heaviness", "Deep Heaviness", "Pressure Feeling", "Internal Heaviness", "Body Heaviness", "Warm Heaviness"],
      "Warm Feeling": ["Warm Breast Feeling", "Heat Sensation", "Internal Warmth", "Skin Warmth", "Localized Heat", "Burning Warmth", "Sudden Warm Feeling", "Constant Warmth", "Deep Warmth", "Inflamed Warmth"],
      "Numbness": ["Breast Numbness", "Mild Numbness", "Severe Numbness", "Tingling", "Pins And Needles", "Patchy Numbness", "Burning Numbness", "Skin Numbness", "Cold Numbness", "Deep Numbness"],
      "Lump Feeling": ["Small Lump", "Hard Lump", "Soft Lump", "Movable Lump", "Tender Lump", "Painful Lump", "Deep Lump", "Round Lump", "Swollen Lump", "Localized Lump"],
      "Tightness": ["Breast Tightness", "Skin Tightness", "Internal Tightness", "Movement Tightness", "Constant Tightness", "Sudden Tightness", "Pressure Tightness", "Muscle Tightness", "Deep Tightness", "Stretching Tightness"]
    },
    "Nipples": {
      "Pain": ["Sharp Pain", "Burning Pain", "Touch Pain", "Sensitive Pain", "Stabbing Pain", "Aching Pain", "Deep Pain", "Movement Pain"],
      "Tenderness": ["Painful Touch", "Skin Tenderness", "Warm Tenderness", "Sensitive Skin", "Deep Tenderness", "Localized Tenderness", "Soft Tenderness", "Sharp Tenderness"],
      "Burning": ["Skin Burning", "Heat Sensation", "Warm Burning", "Sharp Burning", "Deep Burning", "Constant Burning", "Irritated Burning", "Burning Tightness"],
      "Itching": ["Mild Itching", "Severe Itching", "Dry Itching", "Burning Itching", "Constant Itching", "Deep Itching", "Skin Itching", "Irritated Itching"],
      "Discharge Feeling": ["Clear Discharge", "White Discharge", "Yellow Discharge", "Sticky Discharge", "Watery Discharge", "Bloody Discharge", "Sudden Discharge", "Continuous Discharge"],
      "Swelling": ["Mild Swelling", "Tender Swelling", "Warm Swelling", "Painful Swelling", "Red Swelling", "Soft Swelling", "Hard Swelling", "Inflamed Swelling"],
      "Warm Feeling": ["Warm Skin Feeling", "Localized Heat", "Internal Warmth", "Burning Warmth", "Sudden Warm Feeling", "Constant Warmth", "Deep Warmth", "Inflamed Warmth"],
      "Skin Changes": ["Redness", "Dry Skin", "Peeling Skin", "Dark Patches", "Skin Irritation", "Cracked Skin", "Sensitive Skin", "Rough Skin"],
      "Numbness": ["Mild Numbness", "Severe Numbness", "Tingling", "Pins And Needles", "Patchy Numbness", "Burning Numbness", "Cold Numbness", "Skin Numbness"],
      "Sensitivity": ["Touch Sensitivity", "Cold Sensitivity", "Heat Sensitivity", "Pressure Sensitivity", "Fabric Sensitivity", "Movement Sensitivity", "Pain Sensitivity", "Burning Sensitivity"]
    },
    "Heart Area": {
      "Pain": ["Sharp Pain", "Dull Pain", "Burning Pain", "Stabbing Pain", "Aching Pain", "Heart Area Pain", "Deep Pain", "Pressure Pain", "Movement Pain", "Sudden Pain"],
      "Fast Heartbeat": ["Fast Heartbeat", "Racing Heart", "Strong Heartbeat", "Irregular Heartbeat", "Pounding Heartbeat", "Skipped Heartbeat", "Rapid Heartbeat", "Heavy Heartbeat", "Sudden Heart Racing", "Heart Palpitations"],
      "Fluttering": ["Chest Fluttering", "Heart Fluttering", "Rapid Fluttering", "Mild Fluttering", "Strong Fluttering", "Sudden Fluttering", "Constant Fluttering", "Deep Fluttering", "Irregular Fluttering", "Quick Fluttering"],
      "Heaviness": ["Heavy Chest", "Heart Heaviness", "Pressure Feeling", "Weighted Feeling", "Constant Heaviness", "Breathing Heaviness", "Deep Heaviness", "Internal Heaviness", "Movement Heaviness", "Sudden Heaviness"],
      "Breathing Problem": ["Shortness Of Breath", "Painful Breathing", "Rapid Breathing", "Heavy Breathing", "Breathing Difficulty", "Restricted Breathing", "Deep Breath Pain", "Breathlessness", "Shallow Breathing", "Wheezing"],
      "Burning": ["Mild Burning", "Severe Burning", "Internal Burning", "Heat Sensation", "Warm Burning", "Burning Tightness", "Sharp Burning", "Heart Burning", "Deep Burning", "Chest Burning"],
      "Tightness": ["Chest Tightness", "Heart Tightness", "Breathing Tightness", "Internal Tightness", "Constant Tightness", "Sudden Tightness", "Pressure Tightness", "Movement Tightness", "Deep Tightness", "Heavy Tightness"],
      "Weakness": ["Chest Weakness", "Body Weakness", "Muscle Weakness", "Low Energy", "Breathing Weakness", "Exercise Weakness", "Sudden Weakness", "Movement Weakness", "Physical Weakness", "Heart Weakness"],
      "Numbness": ["Chest Numbness", "Heart Area Numbness", "Mild Numbness", "Severe Numbness", "Tingling", "Pins And Needles", "Patchy Numbness", "Burning Numbness", "Skin Numbness", "Cold Numbness"],
      "Cold Feeling": ["Cold Chest Feeling", "Cold Sensation", "Chilled Chest", "Cold Tightness", "Cold Burning", "Cold Skin Feeling", "Sudden Cold Feeling", "Cold Numbness", "Internal Cold Feeling", "Cool Chest Sensation"]
    },
    "Lung Area": {
      "Breathing Problem": ["Shortness Of Breath", "Painful Breathing", "Heavy Breathing", "Rapid Breathing", "Restricted Breathing", "Deep Breath Pain", "Breathlessness", "Shallow Breathing"],
      "Burning": ["Chest Burning", "Internal Burning", "Heat Sensation", "Warm Burning", "Sharp Burning", "Deep Burning", "Breathing Burning", "Burning Tightness"],
      "Tightness": ["Chest Tightness", "Breathing Tightness", "Lung Tightness", "Internal Tightness", "Constant Tightness", "Sudden Tightness", "Heavy Tightness", "Deep Tightness"],
      "Cough Feeling": ["Dry Cough", "Wet Cough", "Continuous Cough", "Deep Cough", "Painful Cough", "Night Cough", "Sudden Cough", "Mucus Cough"],
      "Heaviness": ["Heavy Chest", "Breathing Heaviness", "Pressure Feeling", "Weighted Feeling", "Constant Heaviness", "Deep Heaviness", "Internal Heaviness", "Movement Heaviness"],
      "Cold Feeling": ["Cold Chest Feeling", "Cold Sensation", "Chilled Chest", "Cold Tightness", "Cold Burning", "Cold Numbness", "Internal Cold Feeling", "Cool Chest Sensation"],
      "Pain": ["Sharp Pain", "Burning Pain", "Stabbing Pain", "Aching Pain", "Deep Pain", "Breathing Pain", "Movement Pain", "Chest Pain"],
      "Chest Congestion": ["Blocked Chest Feeling", "Heavy Congestion", "Mucus Feeling", "Chest Fullness", "Wet Chest Feeling", "Chest Rattling", "Phlegm Feeling", "Congested Breathing"],
      "Weakness": ["Chest Weakness", "Breathing Weakness", "Body Weakness", "Low Energy", "Physical Weakness", "Exercise Weakness", "Sudden Weakness", "Chest Fatigue"],
      "Swelling": ["Mild Swelling", "Tender Swelling", "Warm Swelling", "Painful Swelling", "Red Swelling", "Soft Swelling", "Hard Swelling", "Inflamed Swelling"]
    }
  }
};