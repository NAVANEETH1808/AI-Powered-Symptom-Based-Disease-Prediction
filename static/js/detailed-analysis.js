/**
 * AI Healthcare Symptom Checker
 * Step 5: Advanced Symptom Analysis Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    // UI Elements
    const summaryPath = document.getElementById('summary-path');
    const summarySymptoms = document.getElementById('summary-symptoms');
    const primaryGrid = document.getElementById('primary-symptom-grid');
    const aiSuggestionsGrid = document.getElementById('ai-suggestions-grid');
    const customChipsContainer = document.getElementById('custom-chips-container');
    const customInput = document.getElementById('custom-symptom-input');
    const addCustomBtn = document.getElementById('add-custom-btn');
    const analyzeBtn = document.getElementById('analyze-btn');

    // 1. Load data from LocalStorage
    const sessionData = JSON.parse(localStorage.getItem('patientData') || '{}');
    const initialSymptoms = sessionData.symptoms || [];
    const mainPart = sessionData.mainPart || 'General';
    const subPart = sessionData.subPart || 'Area';

    // Update Summary UI
    summaryPath.textContent = `${mainPart} > ${subPart}`;
    initialSymptoms.forEach(s => {
        const chip = document.createElement('span');
        chip.className = 'chip-mini';
        chip.textContent = s;
        summarySymptoms.appendChild(chip);
    });

    // 2. AI Assisted Symptom Mapping (Advanced Suggestions)
    // Pulling dynamically from SYMPTOM_RELATIONS in symptoms-data.js


    // 3. Render Primary Symptom selection
    initialSymptoms.forEach(s => {
        const item = document.createElement('div');
        item.className = 'selectable-item';
        item.textContent = s;
        item.addEventListener('click', () => {
            document.querySelectorAll('#primary-symptom-grid .selectable-item').forEach(el => el.classList.remove('active'));
            item.classList.add('active');
            sessionData.primarySymptom = s;
            updateAISuggestions(s);
        });
        primaryGrid.appendChild(item);
    });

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

    function getSubData() {
        if (typeof SYMPTOMS_DATA === 'undefined') return null;
        const mainKey = getCaseInsensitiveKey(SYMPTOMS_DATA, mainPart);
        if (!mainKey) return null;
        const mainData = SYMPTOMS_DATA[mainKey];
        const subKey = getCaseInsensitiveKey(mainData, subPart);
        if (!subKey) return null;
        return mainData[subKey];
    }

    // 4. AI Suggestion Logic
    function updateAISuggestions(primarySymptom) {
        aiSuggestionsGrid.innerHTML = '';
        const lowerPrimary = primarySymptom.toLowerCase();
        const gender = (sessionData.sex || 'Male').toLowerCase();
        
        // 1. Get Direct Relations
        let suggestions = [...(SYMPTOM_RELATIONS[lowerPrimary] || [])];
        
        // 2. Anatomical contextual pool (Same Sub-Region)
        if (suggestions.length < 5) {
            const subData = getSubData();
            let subPool = [];
            if (Array.isArray(subData)) {
                subPool = subData;
            } else if (subData && typeof subData === 'object') {
                // If it is a feeling-symptoms map, aggregate all symptoms under all feelings
                for (const feeling of Object.keys(subData)) {
                    const feelingData = subData[feeling];
                    if (Array.isArray(feelingData)) {
                        subPool.push(...feelingData);
                    } else if (feelingData && typeof feelingData === 'object') {
                        const common = feelingData.common || [];
                        const genderSpecific = feelingData[gender] || [];
                        subPool.push(...common, ...genderSpecific);
                    }
                }
                
                // Fallback for direct properties
                if (subData.common || subData[gender]) {
                    subPool.push(...(subData.common || []), ...(subData[gender] || []));
                }
            }
            
            // Add related symptoms from same sub-region that aren't already included
            subPool.forEach(s => {
                if (s.toLowerCase() !== lowerPrimary && !suggestions.includes(s) && suggestions.length < 10) {
                    suggestions.push(s);
                }
            });
        }

        // 3. Gender Filter (Safety Layer)
        suggestions = suggestions.filter(s => {
            const sLower = s.toLowerCase();
            if (gender === 'male' && FEMALE_ONLY_SYMPTOMS.includes(sLower)) return false;
            if (gender === 'female' && MALE_ONLY_SYMPTOMS.includes(sLower)) return false;
            return true;
        });

        // Fallback for extremely rare symptoms
        if (suggestions.length === 0) {
            suggestions = ["Mild discomfort", "Systemic weakness", "Decreased energy", "General malaise"];
        }
        
        suggestions.forEach(suggested => {
            const item = document.createElement('div');
            item.className = 'selectable-item';
            item.innerHTML = `<i class="far fa-square m-r-10"></i> ${suggested}`;
            item.addEventListener('click', () => {
                item.classList.toggle('active');
                const icon = item.querySelector('i');
                icon.classList.toggle('fa-square');
                icon.classList.toggle('fa-check-square');
            });
            aiSuggestionsGrid.appendChild(item);
        });
    }

    // 5. Custom Symptom Implementation
    addCustomBtn.addEventListener('click', () => {
        const val = customInput.value.trim();
        if (val) {
            const chip = document.createElement('div');
            chip.className = 'chip active';
            chip.innerHTML = `${val} <i class="fas fa-times ml-2" style="font-size:0.8rem;"></i>`;
            chip.addEventListener('click', () => chip.remove());
            customChipsContainer.appendChild(chip);
            customInput.value = '';
        }
    });

    // 6. Generic Multi-select Chip Logic
    document.querySelectorAll('.chip-grid .chip, .multi-chip-grid .chip').forEach(chip => {
        chip.addEventListener('click', () => {
            chip.classList.toggle('active');
        });
    });

    // 7. Severity Selection
    document.querySelectorAll('.severity-option').forEach(opt => {
        opt.addEventListener('click', () => {
            document.querySelectorAll('.severity-option').forEach(el => el.classList.remove('active'));
            opt.classList.add('active');
            sessionData.severity = opt.getAttribute('data-level');
        });
    });

    // 8. Analyze Button Click
    analyzeBtn.addEventListener('click', () => {
        // Collect all data
        const secondarySymptoms = Array.from(document.querySelectorAll('#ai-suggestions-grid .selectable-item.active')).map(el => el.textContent.trim());
        const customSymptoms = Array.from(document.querySelectorAll('#custom-chips-container .chip')).map(el => el.textContent.trim());
        const painTypes = Array.from(document.querySelectorAll('#pain-type-grid .chip.active')).map(el => el.textContent.trim());
        const lifestyle = Array.from(document.querySelectorAll('#lifestyle-grid .chip.active')).map(el => el.textContent.trim());
        const conditions = Array.from(document.querySelectorAll('#conditions-grid .chip.active')).map(el => el.textContent.trim());

        const finalAnalysis = {
            ...sessionData,
            secondarySymptoms,
            customSymptoms,
            painTypes,
            lifestyle,
            conditions,
            frequency: document.getElementById('frequency').value,
            duration: document.getElementById('duration').value,
            notes: document.getElementById('additional-notes').value
        };

        localStorage.setItem('patientData', JSON.stringify(finalAnalysis));

        // Loading state
        analyzeBtn.innerHTML = `<i class="fas fa-circle-notch fa-spin"></i> Processing Clinical Data...`;
        
        setTimeout(() => {
            window.location.href = 'prediction-result.html';
        }, 1200);
    });
});