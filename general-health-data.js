```javascript
const bodySymptomsData = {
  "General Health Problems": {
    "Fever & Chills": {
      "Hot Feeling": ["High Fever", "Warm Skin", "Face Heat", "Body Heat", "Burning Skin", "Flushed Face"],
      "Cold Feeling": ["Shivering", "Cold Hands", "Cold Feet", "Chills", "Goosebumps", "Feeling Frozen"],
      "Sweating": ["Night Sweats", "Cold Sweat", "Heavy Sweating", "Sticky Skin", "Sudden Sweating", "Sweaty Palms"],
      "Weak Feeling": ["Body Weakness", "Low Energy", "Heavy Body", "Tired Feeling", "Drained Feeling", "Slow Movement"]
    },
    "Fatigue & Weakness": {
      "Tiredness": ["Always Tired", "Low Energy", "Exhausted", "Daytime Sleepiness", "Heavy Eyelids", "Hard To Focus"],
      "Weakness": ["Body Weakness", "Leg Weakness", "Arm Weakness", "Shaky Body", "Poor Strength", "Easy Fatigue"],
      "Heavy Feeling": ["Heavy Arms", "Heavy Legs", "Heavy Body", "Slow Movement", "Dragging Feeling", "Physical Slowness"],
      "Energy Drops": ["Sudden Fatigue", "Morning Fatigue", "Afternoon Crash", "Energy Swings", "Quick Exhaustion", "Weak After Activity"]
    },
    "Weight Changes": {
      "Weight Loss": ["Sudden Weight Loss", "Loose Clothes", "Thin Appearance", "Rapid Slimming", "Reduced Body Size", "Shrinking Muscles"],
      "Weight Gain": ["Rapid Weight Gain", "Puffy Body", "Bloating", "Tight Clothes", "Body Swelling", "Face Puffiness"],
      "Appetite Changes": ["Eating Less", "Eating More", "Frequent Hunger", "Food Cravings", "Loss Of Appetite", "Quick Fullness"],
      "Body Changes": ["Muscle Loss", "Belly Growth", "Water Retention", "Body Softness", "Fat Build Up", "Swollen Appearance"]
    },
    "Sleep Problems": {
      "Trouble Sleeping": ["Cannot Sleep", "Light Sleep", "Broken Sleep", "Restless Sleep", "Late Sleep", "Early Waking"],
      "Sleepiness": ["Daytime Sleepiness", "Constant Yawning", "Hard To Stay Awake", "Sudden Sleepiness", "Heavy Eyelids", "Sleep Attacks"],
      "Disturbed Sleep": ["Frequent Waking", "Nightmares", "Sleep Talking", "Night Confusion", "Sleep Walking", "Jerking Awake"],
      "Poor Rest": ["Unrefreshed Sleep", "Morning Fatigue", "Tired After Sleep", "Brain Fog", "Slow Morning", "Low Morning Energy"]
    },
    "Dizziness": {
      "Spinning Feeling": ["Room Spinning", "Balance Loss", "Tilting Feeling", "Floating Feeling", "Motion Feeling", "Head Spinning"],
      "Lightheaded": ["Faint Feeling", "Head Rush", "Unsteady Feeling", "Weak Knees", "Near Fainting", "Blurred Feeling"],
      "Balance Problems": ["Walking Unsteady", "Stumbling", "Poor Balance", "Swaying", "Falling Feeling", "Standing Instability"],
      "Head Symptoms": ["Heavy Head", "Head Pressure", "Foggy Feeling", "Slow Thinking", "Confusion", "Disoriented Feeling"]
    },
    "Fainting": {
      "Passing Out": ["Sudden Collapse", "Blackout", "Loss Of Consciousness", "Brief Fainting", "Near Collapse", "Body Giving Out"],
      "Before Fainting": ["Blurred Vision", "Cold Sweat", "Weak Feeling", "Tunnel Vision", "Shaky Feeling", "Head Rush"],
      "After Fainting": ["Confusion", "Body Weakness", "Extreme Fatigue", "Slow Recovery", "Dazed Feeling", "Memory Gap"],
      "Body Sensations": ["Sudden Warmth", "Numb Feeling", "Heavy Body", "Loss Of Strength", "Loose Legs", "Body Draining"]
    },
    "Dehydration": {
      "Dry Feeling": ["Dry Mouth", "Dry Lips", "Dry Tongue", "Dry Skin", "Sticky Mouth", "Cracked Lips"],
      "Thirst": ["Extreme Thirst", "Constant Thirst", "Dry Throat", "Wanting Water", "Frequent Drinking", "Unquenched Thirst"],
      "Weakness": ["Low Energy", "Dizziness", "Body Weakness", "Shaky Feeling", "Heavy Body", "Muscle Weakness"],
      "Urine Changes": ["Dark Urine", "Low Urine", "Strong Smell", "Dry Bladder Feeling", "Burning Urine", "Cloudy Urine"]
    },
    "Allergy Problems": {
      "Itching": ["Itchy Skin", "Itchy Eyes", "Itchy Nose", "Itchy Throat", "Ear Itching", "Lip Itching"],
      "Swelling": ["Puffy Eyes", "Swollen Lips", "Face Swelling", "Tongue Swelling", "Skin Puffiness", "Throat Swelling"],
      "Breathing Issues": ["Sneezing", "Runny Nose", "Blocked Nose", "Wheezing", "Short Breathing", "Chest Tightness"],
      "Skin Reactions": ["Skin Rash", "Red Patches", "Hives", "Skin Bumps", "Burning Skin", "Peeling Skin"]
    },
    "Appetite Problems": {
      "Loss Of Appetite": ["No Hunger", "Quick Fullness", "Food Avoidance", "Eating Less", "Food Disinterest", "Skipping Meals"],
      "Increased Appetite": ["Constant Hunger", "Eating More", "Food Cravings", "Night Hunger", "Frequent Snacking", "Strong Appetite"],
      "Eating Discomfort": ["Nausea While Eating", "Food Aversion", "Stomach Fullness", "Heavy Stomach", "Bloating After Meals", "Burping"],
      "Taste Changes": ["Bad Taste", "Metallic Taste", "Reduced Taste", "Food Tastes Strange", "Bitter Mouth", "Taste Loss"]
    },
    "Sweating Problems": {
      "Heavy Sweating": ["Night Sweats", "Excess Sweating", "Sweaty Palms", "Sweaty Feet", "Dripping Sweat", "Sticky Skin"],
      "Cold Sweats": ["Sudden Sweating", "Cold Skin", "Shaky Sweats", "Pale Sweating", "Sweat Chills", "Clammy Skin"],
      "Low Sweating": ["Dry Skin", "No Sweating", "Overheating", "Hot Dry Skin", "Heat Intolerance", "Warm Face"],
      "Body Odor": ["Strong Odor", "Sharp Sweat Smell", "Musty Smell", "Sour Sweat", "Persistent Odor", "Underarm Odor"]
    },
    "Stress & Anxiety": {
      "Nervous Feeling": ["Constant Worry", "Overthinking", "Restlessness", "Feeling On Edge", "Panic Feeling", "Fear Waves"],
      "Body Reactions": ["Heart Racing", "Shaky Hands", "Sweaty Palms", "Chest Tightness", "Fast Breathing", "Dry Mouth"],
      "Mental Strain": ["Poor Focus", "Brain Fog", "Memory Trouble", "Mental Exhaustion", "Racing Thoughts", "Confused Feeling"],
      "Mood Changes": ["Irritability", "Mood Swings", "Emotional Numbness", "Low Motivation", "Hopeless Feeling", "Easily Upset"]
    },
    "General Weakness": {
      "Body Weakness": ["Low Strength", "Heavy Body", "Leg Weakness", "Arm Weakness", "Shaky Body", "Poor Endurance"],
      "Movement Difficulty": ["Slow Walking", "Hard To Stand", "Weak Grip", "Easy Exhaustion", "Poor Balance", "Body Slowness"],
      "Low Energy": ["Energy Loss", "Drained Feeling", "Morning Weakness", "Midday Crash", "Quick Fatigue", "Physical Exhaustion"],
      "Mental Weakness": ["Brain Fog", "Slow Thinking", "Hard To Focus", "Mental Fatigue", "Forgetfulness", "Dazed Feeling"]
    },
    "Body Ache": {
      "Pain": ["Body Pain", "Muscle Pain", "Joint Pain", "Deep Ache", "Sharp Pain", "Throbbing Pain"],
      "Stiffness": ["Body Stiffness", "Morning Stiffness", "Tight Muscles", "Hard Movement", "Neck Stiffness", "Back Stiffness"],
      "Sensitivity": ["Tender Body", "Touch Pain", "Skin Sensitivity", "Sore Muscles", "Pressure Pain", "Burning Ache"],
      "Movement Pain": ["Pain While Walking", "Pain While Bending", "Pain While Lifting", "Stretching Pain", "Exercise Pain", "Movement Discomfort"]
    },
    "Malaise": {
      "Unwell Feeling": ["Feeling Sick", "Low Energy", "Heavy Body", "Body Discomfort", "Drained Feeling", "Weak Feeling"],
      "Mental Fog": ["Brain Fog", "Slow Thinking", "Poor Focus", "Dazed Feeling", "Mental Fatigue", "Confused Feeling"],
      "Body Slowness": ["Slow Movement", "Low Motivation", "Hard To Start", "Physical Slowness", "Heavy Limbs", "Tired Body"],
      "General Discomfort": ["Restless Feeling", "Body Unease", "Uncomfortable Feeling", "Off Feeling", "Strange Feeling", "Not Feeling Normal"]
    }
  },
  "Fatigue & Weakness": {
    "Tiredness": ["Always Tired", "Low Energy", "Exhausted", "Daytime Sleepiness", "Heavy Eyelids", "Hard To Focus", "Worn Out", "Sleepy Feeling"],
    "Weakness": ["Body Weakness", "Leg Weakness", "Arm Weakness", "Shaky Body", "Poor Strength", "Easy Fatigue", "Weak Grip", "Sudden Weakness"],
    "Heavy Feeling": ["Heavy Arms", "Heavy Legs", "Heavy Body", "Slow Movement", "Dragging Feeling", "Physical Slowness", "Weighted Feeling", "Hard To Move"],
    "Energy Drops": ["Sudden Fatigue", "Morning Fatigue", "Afternoon Crash", "Energy Swings", "Quick Exhaustion", "Weak After Activity", "Short Energy Bursts", "Drained Quickly"],
    "Mental Fatigue": ["Brain Fog", "Slow Thinking", "Poor Focus", "Mental Exhaustion", "Forgetfulness", "Confused Feeling", "Mind Tiredness", "Hard To Concentrate"],
    "Physical Exhaustion": ["Body Drained", "No Stamina", "Muscle Tiredness", "Weak After Walking", "Exhausted After Activity", "Fast Burnout", "Activity Intolerance", "Physical Burnout"]
  },
  "Weight Changes": {
    "Weight Loss": ["Sudden Weight Loss", "Loose Clothes", "Thin Appearance", "Rapid Slimming", "Shrinking Muscles", "Face Slimming", "Bony Appearance", "Body Size Reduction"],
    "Weight Gain": ["Rapid Weight Gain", "Tight Clothes", "Body Puffiness", "Face Puffiness", "Belly Growth", "Body Swelling", "Heavy Body", "Water Retention"],
    "Appetite Changes": ["Eating Less", "Eating More", "Constant Hunger", "Loss Of Appetite", "Food Cravings", "Quick Fullness", "Night Hunger", "Frequent Snacking"],
    "Body Shape Changes": ["Belly Fat", "Muscle Loss", "Body Softness", "Waist Expansion", "Face Fullness", "Fat Build Up", "Thin Arms", "Thin Legs"],
    "Fluid Retention": ["Swollen Feet", "Swollen Hands", "Puffy Eyes", "Bloated Body", "Ankle Swelling", "Finger Swelling", "Leg Puffiness", "Tight Skin"],
    "Energy Related": ["Tired After Eating", "Low Energy", "Heavy Feeling", "Slow Movement", "Weak Feeling", "Drained Feeling", "Lazy Feeling", "Physical Slowness"]
  },
  "Sleep Problems": {
    "Trouble Sleeping": ["Cannot Sleep", "Late Sleep", "Light Sleep", "Broken Sleep", "Restless Sleep", "Frequent Waking", "Early Waking", "Hard To Fall Asleep"],
    "Sleepiness": ["Daytime Sleepiness", "Constant Yawning", "Heavy Eyelids", "Hard To Stay Awake", "Sudden Sleepiness", "Sleep Attacks", "Dozing Off", "Always Sleepy"],
    "Poor Sleep Quality": ["Unrefreshed Sleep", "Tired After Sleep", "Morning Fatigue", "Low Morning Energy", "Brain Fog", "Weak After Sleeping", "Groggy Feeling", "Mental Slowness"],
    "Restless Feeling": ["Tossing Around", "Leg Restlessness", "Body Jerks", "Sleep Movement", "Night Restlessness", "Shaky Sleep", "Cannot Relax", "Constant Turning"],
    "Night Disturbances": ["Nightmares", "Sleep Talking", "Sleep Walking", "Jerking Awake", "Sudden Waking", "Night Confusion", "Panic Waking", "Scared Awake"],
    "Breathing Problems": ["Snoring", "Stopped Breathing", "Gasping Awake", "Mouth Breathing", "Dry Mouth", "Heavy Breathing", "Choking Feeling", "Noisy Breathing"]
  },
  "Dizziness": {
    "Spinning Feeling": ["Room Spinning", "Head Spinning", "Floating Feeling", "Tilting Feeling", "Moving Surroundings", "Whirling Feeling", "Rotating Feeling", "Motion Sensation"],
    "Lightheaded Feeling": ["Faint Feeling", "Head Rush", "Near Fainting", "Weak Knees", "Empty Head Feeling", "Sudden Lightness", "Passing Out Feeling", "Blackout Feeling"],
    "Balance Problems": ["Walking Unsteady", "Poor Balance", "Stumbling", "Swaying", "Falling Feeling", "Standing Instability", "Side Pulling", "Unsteady Standing"],
    "Head Symptoms": ["Heavy Head", "Head Pressure", "Foggy Feeling", "Confused Feeling", "Slow Thinking", "Dazed Feeling", "Mental Slowness", "Disoriented Feeling"],
    "Vision Changes": ["Blurred Vision", "Dim Vision", "Tunnel Vision", "Double Vision", "Shaky Vision", "Dark Vision", "Flashing Vision", "Vision Fading"],
    "Body Reactions": ["Cold Sweat", "Shaky Body", "Fast Heartbeat", "Weak Feeling", "Nausea", "Cold Hands", "Body Draining", "Sudden Weakness"]
  },
  "Fainting": {
    "Passing Out": ["Sudden Collapse", "Blackout", "Loss Of Consciousness", "Brief Fainting", "Body Giving Out", "Dropping Suddenly", "Falling Unconscious", "Unexpected Fainting"],
    "Before Fainting": ["Blurred Vision", "Tunnel Vision", "Cold Sweat", "Weak Feeling", "Head Rush", "Shaky Feeling", "Dizziness", "Vision Fading"],
    "After Fainting": ["Confused Feeling", "Extreme Fatigue", "Body Weakness", "Slow Recovery", "Dazed Feeling", "Mental Fog", "Heavy Body", "Memory Gap"],
    "Body Reactions": ["Cold Hands", "Pale Skin", "Fast Heartbeat", "Shaky Body", "Loose Legs", "Sudden Warmth", "Body Draining", "Sweaty Skin"],
    "Head Symptoms": ["Heavy Head", "Head Pressure", "Spinning Feeling", "Mental Slowness", "Disoriented Feeling", "Foggy Feeling", "Floating Feeling", "Head Weakness"],
    "Breathing Feelings": ["Short Breathing", "Fast Breathing", "Air Hunger", "Chest Tightness", "Breathlessness", "Gasping Feeling", "Weak Breathing", "Breathing Discomfort"]
  },
  "Dehydration": {
    "Dry Feeling": ["Dry Mouth", "Dry Lips", "Dry Tongue", "Dry Skin", "Sticky Mouth", "Cracked Lips", "Dry Eyes", "Rough Skin"],
    "Thirst": ["Extreme Thirst", "Constant Thirst", "Dry Throat", "Wanting Water", "Frequent Drinking", "Unquenched Thirst", "Burning Throat", "Empty Mouth Feeling"],
    "Weakness": ["Low Energy", "Body Weakness", "Shaky Feeling", "Heavy Body", "Muscle Weakness", "Drained Feeling", "Leg Weakness", "Sudden Fatigue"],
    "Dizziness": ["Head Rush", "Lightheaded Feeling", "Near Fainting", "Spinning Feeling", "Weak Knees", "Blurred Vision", "Unsteady Feeling", "Floating Feeling"],
    "Urine Changes": ["Dark Urine", "Low Urine", "Strong Smell", "Cloudy Urine", "Burning Urine", "Deep Yellow Urine", "Dry Bladder Feeling", "Frequent Small Urine"],
    "Body Reactions": ["Fast Heartbeat", "Cold Hands", "Cold Feet", "Hot Skin", "Sweaty Feeling", "Sunken Eyes", "Body Overheating", "Tight Skin"]
  },
  "Allergy Problems": {
    "Itching": ["Itchy Skin", "Itchy Eyes", "Itchy Nose", "Itchy Throat", "Ear Itching", "Lip Itching", "Tongue Itching", "Scalp Itching"],
    "Swelling": ["Puffy Eyes", "Swollen Lips", "Face Swelling", "Tongue Swelling", "Throat Swelling", "Skin Puffiness", "Finger Swelling", "Eyelid Swelling"],
    "Breathing Problems": ["Sneezing", "Runny Nose", "Blocked Nose", "Wheezing", "Short Breathing", "Chest Tightness", "Heavy Breathing", "Dry Cough"],
    "Skin Reactions": ["Skin Rash", "Red Patches", "Hives", "Skin Bumps", "Burning Skin", "Peeling Skin", "Blotchy Skin", "Warm Skin"],
    "Eye Problems": ["Watery Eyes", "Red Eyes", "Burning Eyes", "Sticky Eyes", "Swollen Eyes", "Blurred Vision", "Eye Pressure", "Eye Irritation"],
    "Mouth & Throat": ["Dry Throat", "Scratchy Throat", "Tingling Mouth", "Burning Throat", "Hoarse Voice", "Trouble Swallowing", "Mouth Swelling", "Throat Tightness"]
  },
  "Appetite Problems": {
    "Loss Of Appetite": ["No Hunger", "Eating Less", "Food Disinterest", "Quick Fullness", "Skipping Meals", "Food Avoidance", "Reduced Eating", "Early Fullness"],
    "Increased Appetite": ["Constant Hunger", "Eating More", "Frequent Hunger", "Food Cravings", "Night Hunger", "Frequent Snacking", "Strong Appetite", "Never Feeling Full"],
    "Eating Discomfort": ["Nausea While Eating", "Heavy Stomach", "Bloating After Meals", "Burping", "Food Aversion", "Stomach Fullness", "Upset Stomach", "Eating Discomfort"],
    "Taste Changes": ["Bad Taste", "Metallic Taste", "Reduced Taste", "Taste Loss", "Bitter Mouth", "Strange Taste", "Food Tastes Different", "Sour Taste"],
    "Food Reactions": ["Nausea After Eating", "Sleepy After Eating", "Stomach Pain", "Vomiting Feeling", "Burning Stomach", "Food Intolerance", "Acid Feeling", "Heavy After Meals"],
    "Mouth Feelings": ["Dry Mouth", "Sticky Mouth", "Burning Mouth", "Bad Breath", "Mouth Irritation", "Dry Throat", "Tongue Coating", "Unpleasant Mouth Feel"]
  },
  "Sweating Problems": {
    "Heavy Sweating": ["Night Sweats", "Excess Sweating", "Sweaty Palms", "Sweaty Feet", "Dripping Sweat", "Sticky Skin", "Soaked Clothes", "Constant Sweating"],
    "Cold Sweats": ["Cold Sweat", "Clammy Skin", "Sweat Chills", "Pale Sweating", "Shaky Sweats", "Sudden Sweating", "Cold Hands", "Sweaty Weakness"],
    "Low Sweating": ["Dry Skin", "No Sweating", "Hot Dry Skin", "Overheating", "Heat Intolerance", "Warm Face", "Body Heat", "Flushed Skin"],
    "Body Odor": ["Strong Odor", "Sharp Sweat Smell", "Musty Smell", "Sour Sweat", "Persistent Odor", "Underarm Odor", "Foot Odor", "Unusual Body Smell"],
    "Skin Feelings": ["Sticky Skin", "Wet Skin", "Cold Skin", "Burning Skin", "Itchy Skin", "Skin Irritation", "Warm Skin", "Tingling Skin"],
    "Sweat Triggers": ["Sweating At Night", "Sweating After Eating", "Stress Sweating", "Heat Sweating", "Exercise Sweating", "Sudden Sweat Bursts", "Minimal Activity Sweating", "Emotion Sweating"]
  },
  "Stress & Anxiety": {
    "Nervous Feeling": ["Constant Worry", "Overthinking", "Restlessness", "Feeling On Edge", "Panic Feeling", "Fear Waves", "Uneasy Feeling", "Cannot Relax"],
    "Body Reactions": ["Heart Racing", "Shaky Hands", "Sweaty Palms", "Chest Tightness", "Fast Breathing", "Dry Mouth", "Cold Hands", "Body Trembling"],
    "Mental Strain": ["Poor Focus", "Brain Fog", "Forgetfulness", "Mental Exhaustion", "Racing Thoughts", "Confused Feeling", "Mind Overload", "Hard To Concentrate"],
    "Mood Changes": ["Irritability", "Mood Swings", "Low Motivation", "Hopeless Feeling", "Easily Upset", "Emotional Numbness", "Feeling Overwhelmed", "Frequent Crying"],
    "Sleep Problems": ["Cannot Sleep", "Broken Sleep", "Restless Sleep", "Night Waking", "Nightmares", "Early Waking", "Light Sleep", "Tired After Sleep"],
    "Physical Exhaustion": ["Low Energy", "Heavy Body", "Body Weakness", "Quick Fatigue", "Drained Feeling", "Muscle Tension", "Jaw Tightness", "Neck Tightness"]
  },
  "General Weakness": {
    "Body Weakness": ["Low Strength", "Heavy Body", "Leg Weakness", "Arm Weakness", "Shaky Body", "Poor Endurance", "Weak Grip", "Sudden Weakness"],
    "Movement Difficulty": ["Slow Walking", "Hard To Stand", "Hard To Climb", "Easy Exhaustion", "Poor Balance", "Body Slowness", "Weak While Moving", "Dragging Legs"],
    "Low Energy": ["Energy Loss", "Drained Feeling", "Morning Weakness", "Midday Crash", "Quick Fatigue", "Physical Exhaustion", "Sleepy Feeling", "Low Stamina"],
    "Mental Weakness": ["Brain Fog", "Slow Thinking", "Hard To Focus", "Mental Fatigue", "Forgetfulness", "Dazed Feeling", "Confused Feeling", "Mind Tiredness"],
    "Muscle Problems": ["Muscle Tiredness", "Heavy Muscles", "Muscle Shaking", "Weak Legs", "Weak Arms", "Muscle Burning", "Loose Muscles", "Poor Muscle Control"],
    "Physical Instability": ["Unsteady Standing", "Weak Knees", "Body Swaying", "Balance Loss", "Falling Feeling", "Standing Weakness", "Shaky Standing", "Walking Instability"]
  },
  "Malaise": {
    "Unwell Feeling": ["Feeling Sick", "Body Discomfort", "Low Energy", "Heavy Body", "Drained Feeling", "Weak Feeling", "Off Feeling", "Not Feeling Normal"],
    "Mental Fog": ["Brain Fog", "Slow Thinking", "Poor Focus", "Dazed Feeling", "Mental Fatigue", "Confused Feeling", "Mind Tiredness", "Hard To Concentrate"],
    "Body Slowness": ["Slow Movement", "Low Motivation", "Hard To Start", "Physical Slowness", "Heavy Limbs", "Tired Body", "Dragging Feeling", "Lazy Feeling"],
    "General Discomfort": ["Restless Feeling", "Body Unease", "Uncomfortable Feeling", "Strange Feeling", "Internal Discomfort", "Uneasy Body", "Physical Discomfort", "Overall Soreness"],
    "Weakness": ["Body Weakness", "Quick Fatigue", "Heavy Muscles", "Poor Strength", "Leg Weakness", "Arm Weakness", "Shaky Feeling", "Low Stamina"],
    "Energy Problems": ["Energy Loss", "Morning Fatigue", "Midday Crash", "Exhausted Feeling", "Sleepy Feeling", "Drained Quickly", "No Energy", "Weak After Activity"]
  },
  "Body Ache": {
    "Pain": ["Body Pain", "Muscle Pain", "Joint Pain", "Bone Pain", "Deep Ache", "Sharp Pain", "Throbbing Pain", "Burning Pain"],
    "Stiffness": ["Body Stiffness", "Morning Stiffness", "Tight Muscles", "Hard Movement", "Neck Stiffness", "Back Stiffness", "Rigid Feeling", "Limited Movement"],
    "Soreness": ["Sore Body", "Tender Muscles", "Bruised Feeling", "Body Tenderness", "Touch Pain", "Pressure Pain", "Painful Skin", "Sensitive Muscles"],
    "Movement Pain": ["Pain While Walking", "Pain While Bending", "Pain While Lifting", "Stretching Pain", "Exercise Pain", "Pain While Standing", "Pain While Sitting", "Movement Discomfort"],
    "Heavy Feeling": ["Heavy Limbs", "Heavy Muscles", "Weighted Feeling", "Dragging Feeling", "Heavy Legs", "Heavy Arms", "Body Slowness", "Hard To Move"],
    "Muscle Feelings": ["Muscle Tightness", "Muscle Burning", "Muscle Cramping", "Muscle Pulling", "Muscle Shaking", "Muscle Fatigue", "Weak Muscles", "Twitching Muscles"],
    "Flu Like Feeling": ["Body Chills", "Hot Body", "Cold Body", "Shaky Feeling", "Sweaty Body", "Weak Body", "Exhausted Feeling", "Heavy Body"]
  }
};
```