/**
 * AI Healthcare Symptom Checker
 * Step 3: Sub-Body Part Selection Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    const subPartsContainer = document.getElementById('sub-parts-container');
    const dynamicTitle = document.getElementById('dynamic-title');

    // 1. Get selected main body part from URL or LocalStorage
    const urlParams = new URLSearchParams(window.location.search);
    const mainPart = urlParams.get('part') || 'head';

    // Update Heading
    dynamicTitle.textContent = mainPart.charAt(0).toUpperCase() + mainPart.slice(1);

    // 2. Comprehensive Sub-Body Part Data
    const subPartsData = {
        "head": [
            "All Head Symptoms", "Hair", "Scalp", "Forehead", "Temples", "Eyes", "Nose", "Ears",
            "Face", "Cheeks", "Mouth", "Lips", "Teeth", "Tongue", "Jaw", "Chin"
        ],
        "neck": [
            "All Neck Symptoms", "Throat", "Front Neck", "Side Neck", "Back Neck", "Thyroid Area",
            "Lymph Nodes"
        ],
        "chest": [
            "All Chest Symptoms", "Upper Chest", "Side Chest", "Sternum", "Rib Cage",
            "Breasts", "Nipples", "Heart Area", "Lung Area"
        ],
        "arms": [
            "All Arm Symptoms", "Shoulder", "Armpit", "Upper Arm", "Elbow", "Forearm",
            "Wrist", "Hand", "Palm", "Thumb", "Fingers"
        ],
        "abdomen": [
            "All Abdomen Symptoms", "Upper Abdomen", "Epigastric", "Middle Abdomen", "Lower Abdomen",
            "Left Abdomen", "Right Abdomen", "Side Abdomen / Flank", "Navel / Umbilicus"
        ],
        "pelvis": [
            "All Pelvic Symptoms", "Hip", "Groin", "Suprapubic", "Pubic Region",
            "Buttock-Hip Junction", "Pelvic Bone", "Genitals"
        ],
        "back": [
            "All Back Symptoms", "Upper Back", "Middle Back", "Flank", "Lower Back", "Spine",
            "Tailbone"
        ],
        "buttocks": [
            "All Buttock Symptoms", "Buttocks", "Glutes", "Rectum", "Anus", "Tailbone"
        ],
        "legs": [
            "All Leg Symptoms", "Thigh", "Hamstring", "Knee", "Popliteal", "Shin",
            "Calf", "Ankle", "Heel", "Foot", "Toes"
        ],
        "general body": [
            "All General Body Symptoms", "Skin", "Muscles", "Bones", "Joints", "Nerves",
            "Blood Vessels", "Swelling", "Body Pain"
        ],
        "general health problems": [
            "Fever & Chills", "Fatigue & Weakness", "Weight Changes", "Sleep Problems", "Dizziness",
            "Fainting", "Dehydration", "Allergy Problems", "Appetite Problems", "Sweating Problems",
            "Stress & Anxiety", "General Weakness", "Body Ache", "Malaise"
        ]
    };

    // 3. Render the List
    let items = subPartsData[mainPart.toLowerCase()] || [];

    if (items.length === 0) {
        subPartsContainer.innerHTML = `<p style="text-align:center; color: #95a5a6;">No sub-categories found.</p>`;
    } else {
        items.forEach(subPart => {
            const itemElement = document.createElement('div');
            itemElement.className = 'sub-part-item animate-fade-in';
            itemElement.innerHTML = `
                <span class="sub-part-name">${subPart}</span>
                <i class="fas fa-chevron-right item-arrow"></i>
            `;

            // Click functionality
            itemElement.addEventListener('click', () => {
                // Visual feedback
                itemElement.style.background = '#e3f2fd';
                
                // Store in LocalStorage
                const patientData = JSON.parse(localStorage.getItem('patientData') || '{}');
                patientData.selectedSubPart = subPart;
                localStorage.setItem('patientData', JSON.stringify(patientData));

                // Redirect to symptoms.html
                setTimeout(() => {
                    window.location.href = `symptoms.html?part=${encodeURIComponent(mainPart)}&sub=${encodeURIComponent(subPart)}`;
                }, 200);
            });

            subPartsContainer.appendChild(itemElement);
        });
    }
});