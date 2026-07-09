/**
 * AI Healthcare Symptom Checker
 * Step 4: Dynamic Symptom Selection Logic
 * CLEAN VERSION
 * USES ONLY symptoms-data.js
 */

document.addEventListener('DOMContentLoaded', () => {

    const symptomsContainer = document.getElementById('symptoms-container');
    const symptomCountEl = document.getElementById('symptom-count');
    const continueBtn = document.getElementById('continue-btn');
    const mainPartLabel = document.getElementById('main-part-label');
    const subPartLabel = document.getElementById('sub-part-label');
    const mainHeading = document.querySelector('.main-heading');
    const subtitle = document.querySelector('.subtitle');

    // Check if required elements exist
    if (!symptomsContainer || !symptomCountEl || !continueBtn || 
        !mainPartLabel || !subPartLabel || !mainHeading || !subtitle) {
        console.error('Required DOM elements not found');
        return;
    }

    const urlParams = new URLSearchParams(window.location.search);

    const mainPart = (urlParams.get('part') || '').toLowerCase();
    const subPart = (urlParams.get('sub') || '').toLowerCase();

    const sessionData = JSON.parse(localStorage.getItem('patientData') || '{}');

    const gender = (sessionData.sex || 'male').toLowerCase();

    mainPartLabel.textContent = mainPart || 'Not specified';
    subPartLabel.textContent = subPart || 'Not specified';

    let selectedSymptoms = sessionData.symptoms || [];

    function normalizeText(value) {
        return String(value || '').trim().toLowerCase();
    }

    function getCaseInsensitiveKey(obj, searchKey) {
        if (!obj || typeof obj !== 'object') return null;
        const normalizedSearch = searchKey.trim().toLowerCase();
        for (const key of Object.keys(obj)) {
            if (key.trim().toLowerCase() === normalizedSearch) {
                return key;
            }
        }
        return null;
    }

    function getSubPartData() {
        // Check if SYMPTOMS_DATA is defined
        if (typeof window.SYMPTOMS_DATA === 'undefined') {
            console.error('SYMPTOMS_DATA is not defined. Make sure symptoms-data.js is loaded.');
            return null;
        }

        const mainKey = getCaseInsensitiveKey(window.SYMPTOMS_DATA, mainPart);
        if (!mainKey) {
            console.warn(`No data found for part: ${mainPart}`);
            return null;
        }

        const mainData = window.SYMPTOMS_DATA[mainKey];
        const subKey = getCaseInsensitiveKey(mainData, subPart);
        if (!subKey) {
            console.warn(`No data found for part: ${mainPart}, sub: ${subPart}`);
            return null;
        }

        return mainData[subKey];
    }

    function getFeelings() {
        const data = getSubPartData();

        if (!data || typeof data !== 'object') {
            return [];
        }

        return Object.keys(data);
    }

    function getSymptomsForFeeling(feeling) {
        const data = getSubPartData();

        if (!data || !data[feeling]) {
            return [];
        }

        const symptomData = data[feeling];

        if (Array.isArray(symptomData)) {
            return symptomData;
        }

        if (typeof symptomData === 'object') {
            const common = symptomData.common || [];
            const genderSpecific = symptomData[gender] || [];
            return [...common, ...genderSpecific];
        }

        return [];
    }

    function init() {
        const feelings = getFeelings();

        if (feelings.length > 0) {
            renderFeelings(feelings);
        } else {
            renderEmpty();
        }
        updateActionButton();
    }

    function renderEmpty() {
        if (!symptomsContainer) return;
        
        symptomsContainer.innerHTML = `
            <div class="symptom-card">
                <span class="symptom-name">
                    No symptoms found
                </span>
            </div>
        `;
    }

    function renderFeelings(feelings) {
        if (!mainHeading || !subtitle || !symptomsContainer) return;
        
        mainHeading.textContent = "What are you feeling?";
        subtitle.textContent = "Tell us the type of sensation to help narrow down the cause";

        symptomsContainer.innerHTML = '';

        feelings.forEach((feeling, index) => {
            const card = document.createElement('div');
            card.className = 'symptom-card animate-fade-in';
            card.style.animationDelay = `${index * 0.05}s`;

            card.innerHTML = `
                <div class="checkbox-custom">
                    <i class="fas fa-chevron-right"></i>
                </div>
                <span class="symptom-name">
                    ${escapeHtml(feeling)}
                </span>
            `;

            card.addEventListener('click', () => {
                renderFilteredSymptoms(feeling);
            });

            symptomsContainer.appendChild(card);
        });

        updateActionButton();
    }

    function renderFilteredSymptoms(feeling) {
        if (!mainHeading || !subtitle || !symptomsContainer) return;
        
        mainHeading.textContent = `${feeling} Symptoms`;
        subtitle.textContent = `Select all symptoms you are experiencing`;

        symptomsContainer.innerHTML = '';

        const backCard = document.createElement('div');
        backCard.className = 'symptom-card animate-fade-in';
        backCard.style.border = '1px dashed var(--primary-accent)';
        backCard.innerHTML = `
            <div class="checkbox-custom">
                <i class="fas fa-arrow-left"></i>
            </div>
            <span class="symptom-name">
                Back to sensations
            </span>
        `;
        backCard.onclick = () => {
            renderFeelings(getFeelings());
        };
        symptomsContainer.appendChild(backCard);

        const symptomsList = getSymptomsForFeeling(feeling);
        const VISIBLE_LIMIT = 8;
        const needsCollapse = symptomsList.length > VISIBLE_LIMIT;
        const visibleList = needsCollapse ? symptomsList.slice(0, VISIBLE_LIMIT) : symptomsList;
        const hiddenList = needsCollapse ? symptomsList.slice(VISIBLE_LIMIT) : [];

        visibleList.forEach((symptom, index) => {
            const card = document.createElement('div');
            card.className = 'symptom-card animate-fade-in';
            if (selectedSymptoms.includes(symptom)) {
                card.classList.add('selected');
            }
            card.style.animationDelay = `${index * 0.05}s`;
            card.innerHTML = `
                <div class="checkbox-custom">
                    <i class="fas fa-check"></i>
                </div>
                <span class="symptom-name">
                    ${escapeHtml(symptom)}
                </span>
            `;
            card.addEventListener('click', () => {
                toggleSymptom(card, symptom);
            });
            symptomsContainer.appendChild(card);
        });

        if (needsCollapse) {
            const toggleBtn = document.createElement('div');
            toggleBtn.className = 'symptom-card animate-fade-in toggle-btn';
            toggleBtn.style.border = '1px dashed var(--primary-color)';
            toggleBtn.style.justifyContent = 'center';
            toggleBtn.innerHTML = `
                <span style="color:var(--primary-color); font-weight:600;">
                    <i class="fas fa-chevron-down"></i>
                    Show More Symptoms (${hiddenList.length})
                </span>
            `;

            const hiddenContainer = document.createElement('div');
            hiddenContainer.style.display = 'none';
            hiddenContainer.style.gridColumn = '1 / -1';
            hiddenContainer.style.display = 'none'; // Keep hidden initially
            hiddenContainer.style.gridTemplateColumns = 'repeat(auto-fill, minmax(250px, 1fr))';
            hiddenContainer.style.gap = '15px';
            hiddenContainer.style.marginTop = '10px';
            hiddenContainer.className = 'hidden-symptoms-grid';

            hiddenList.forEach((symptom) => {
                const card = document.createElement('div');
                card.className = 'symptom-card animate-fade-in';
                if (selectedSymptoms.includes(symptom)) {
                    card.classList.add('selected');
                }
                card.innerHTML = `
                    <div class="checkbox-custom">
                        <i class="fas fa-check"></i>
                    </div>
                    <span class="symptom-name">
                        ${escapeHtml(symptom)}
                    </span>
                `;
                card.addEventListener('click', () => {
                    toggleSymptom(card, symptom);
                });
                hiddenContainer.appendChild(card);
            });

            toggleBtn.addEventListener('click', () => {
                if (hiddenContainer.style.display === 'none') {
                    hiddenContainer.style.display = 'grid';
                    toggleBtn.innerHTML = `
                        <span style="color:var(--primary-color); font-weight:600;">
                            <i class="fas fa-chevron-up"></i>
                            Show Less Symptoms
                        </span>
                    `;
                } else {
                    hiddenContainer.style.display = 'none';
                    toggleBtn.innerHTML = `
                        <span style="color:var(--primary-color); font-weight:600;">
                            <i class="fas fa-chevron-down"></i>
                            Show More Symptoms (${hiddenList.length})
                        </span>
                    `;
                }
            });

            symptomsContainer.appendChild(toggleBtn);
            symptomsContainer.appendChild(hiddenContainer);
        }
    }

    function toggleSymptom(card, symptom) {
        if (selectedSymptoms.includes(symptom)) {
            selectedSymptoms = selectedSymptoms.filter(s => s !== symptom);
            card.classList.remove('selected');
        } else {
            selectedSymptoms.push(symptom);
            card.classList.add('selected');
        }
        updateActionButton();
    }

    function updateActionButton() {
        if (symptomCountEl && continueBtn) {
            symptomCountEl.textContent = selectedSymptoms.length;
            continueBtn.disabled = selectedSymptoms.length === 0;
        }
    }

    // Helper function to prevent XSS attacks
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    if (continueBtn) {
        continueBtn.addEventListener('click', () => {
            const sessionData = JSON.parse(localStorage.getItem('patientData') || '{}');

            sessionData.symptoms = selectedSymptoms;
            sessionData.mainPart = mainPart;
            sessionData.subPart = subPart;

            localStorage.setItem('patientData', JSON.stringify(sessionData));

            if (continueBtn) {
                continueBtn.innerHTML = `
                    <i class="fas fa-spinner fa-spin"></i>
                    Proceeding...
                `;
                continueBtn.disabled = true;
            }

            setTimeout(() => {
                window.location.href = "additional-info.html";
            }, 300);
        });
    }

    async function predictDisease(symptomText) {
        try {
            const response = await fetch("http://127.0.0.1:5000/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    symptom: symptomText
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            localStorage.setItem("predictionData", JSON.stringify(data));
            window.location.href = "prediction-result.html";

        } catch (error) {
            console.error("API Error:", error);
            alert("Failed to connect to the prediction server. Please make sure the server is running at http://127.0.0.1:5000");
            
            if (continueBtn) {
                continueBtn.innerHTML = `
                    Continue
                    <i class="fas fa-arrow-right" style="margin-left: 10px;"></i>
                `;
                continueBtn.disabled = false;
            }
        }
    }

    init();
});