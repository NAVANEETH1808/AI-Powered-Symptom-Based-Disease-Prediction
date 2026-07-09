/**
 * AI Healthcare Symptom Checker
 * Step 5: Additional Health Information Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    // DOM Elements
    const form = document.getElementById('health-info-form');
    const severityGrid = document.getElementById('severity-grid');
    const frequencyGrid = document.getElementById('frequency-grid');
    const durationGrid = document.getElementById('duration-grid');
    const historyGrid = document.getElementById('history-grid');
    const notesTextarea = document.getElementById('additional-notes');
    const charCountEl = document.getElementById('char-count');
    const backBtn = document.getElementById('back-btn');
    const submitBtn = document.getElementById('submit-btn');

    // Load Patient Data
    const patientData = JSON.parse(localStorage.getItem('patientData') || '{}');

    // State Variables
    let selectedSeverity = patientData.severity || '';
    let selectedFrequency = patientData.frequency || '';
    let selectedDuration = patientData.duration || '';
    let selectedHistory = patientData.medicalHistory || [];

    // 1. Single-Select Logic: Severity
    severityGrid.querySelectorAll('.btn-option').forEach(btn => {
        btn.addEventListener('click', () => {
            severityGrid.querySelectorAll('.btn-option').forEach(b => b.classList.remove('selected'));
            btn.classList.add('selected');
            selectedSeverity = btn.getAttribute('data-value');
            validateForm();
        });
    });

    // 2. Single-Select Logic: Frequency
    frequencyGrid.querySelectorAll('.btn-option').forEach(btn => {
        btn.addEventListener('click', () => {
            frequencyGrid.querySelectorAll('.btn-option').forEach(b => b.classList.remove('selected'));
            btn.classList.add('selected');
            selectedFrequency = btn.getAttribute('data-value');
            validateForm();
        });
    });

    // 3. Single-Select Logic: Duration
    durationGrid.querySelectorAll('.btn-option').forEach(btn => {
        btn.addEventListener('click', () => {
            durationGrid.querySelectorAll('.btn-option').forEach(b => b.classList.remove('selected'));
            btn.classList.add('selected');
            selectedDuration = btn.getAttribute('data-value');
            validateForm();
        });
    });

    // 4. Multi-Select Logic: Medical History
    historyGrid.querySelectorAll('.btn-option').forEach(btn => {
        btn.addEventListener('click', () => {
            const val = btn.getAttribute('data-value');

            if (val === 'None') {
                // If "None" is selected, unselect all others and keep only "None"
                historyGrid.querySelectorAll('.btn-option').forEach(b => {
                    if (b !== btn) b.classList.remove('selected');
                });
                btn.classList.toggle('selected');
            } else {
                // If any other option is selected, remove "None" selection
                const noneBtn = historyGrid.querySelector('.none-option');
                if (noneBtn) noneBtn.classList.remove('selected');
                btn.classList.toggle('selected');
            }

            // Update array
            selectedHistory = [];
            historyGrid.querySelectorAll('.btn-option.selected').forEach(b => {
                selectedHistory.push(b.getAttribute('data-value'));
            });
        });
    });

    // 5. Textarea Auto-expand & Character Counter
    if (notesTextarea) {
        notesTextarea.addEventListener('input', () => {
            // Update character counter
            const currentLen = notesTextarea.value.length;
            if (charCountEl) {
                charCountEl.textContent = currentLen;
            }

            // Auto expand height
            notesTextarea.style.height = 'auto';
            notesTextarea.style.height = notesTextarea.scrollHeight + 'px';
        });
    }

    // 6. Form Validation
    function validateForm() {
        const isValid = selectedSeverity && selectedFrequency && selectedDuration;
        if (submitBtn) {
            submitBtn.disabled = !isValid;
        }
    }

    // 7. Back Button Action
    if (backBtn) {
        backBtn.addEventListener('click', () => {
            const mainPart = patientData.mainPart || '';
            const subPart = patientData.subPart || '';
            
            if (mainPart && subPart) {
                window.location.href = `symptoms.html?part=${encodeURIComponent(mainPart)}&sub=${encodeURIComponent(subPart)}`;
            } else {
                // Fallback to body parts page if navigation data is missing
                window.location.href = 'bodyparts.html';
            }
        });
    }

    // 8. Form Submission and API Integration
    if (form) {
        form.addEventListener('submit', async (e) => {
            e.preventDefault();

            // Double check validation
            if (!selectedSeverity || !selectedFrequency || !selectedDuration) {
                return;
            }

            // Update LocalStorage Data
            patientData.severity = selectedSeverity;
            patientData.frequency = selectedFrequency;
            patientData.duration = selectedDuration;
            patientData.medicalHistory = selectedHistory;
            patientData.additionalNotes = notesTextarea ? notesTextarea.value.trim() : '';

            localStorage.setItem('patientData', JSON.stringify(patientData));

            // Set loading state on submit button
            if (submitBtn) {
                submitBtn.innerHTML = `
                    <i class="fas fa-spinner fa-spin"></i>
                    AI Processing...
                `;
                submitBtn.disabled = true;
            }

            // Construct Final Payload
            const symptomsList = patientData.symptoms || [];
            const symptomText = symptomsList.join(", ");

            const payload = {
                symptom: symptomText,
                bodyPart: patientData.selectedBodyPart || patientData.mainPart || "",
                subBodyPart: patientData.selectedSubPart || patientData.subPart || "",
                feeling: patientData.feeling || "",
                severity: selectedSeverity,
                frequency: selectedFrequency,
                duration: selectedDuration,
                medicalHistory: selectedHistory,
                additionalNotes: patientData.additionalNotes,
                age: patientData.age || "",
                sex: patientData.sex || "",
                // Patient name — forwarded for logging only, not used in prediction
                name: patientData.name || ""
            };

            await predictDisease(payload);
        });
    }

    // 9. Prediction Server Call
    async function predictDisease(payload) {
        try {
            const response = await fetch("http://127.0.0.1:5000/predict", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify(payload)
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
            
            // Revert button state
            if (submitBtn) {
                submitBtn.innerHTML = `
                    Get Analysis <i class="fas fa-arrow-right" style="margin-left: 10px;"></i>
                `;
                submitBtn.disabled = false;
            }
        }
    }

    // Pre-populate Form state on load
    function initFormState() {
        if (selectedSeverity) {
            const btn = severityGrid.querySelector(`.btn-option[data-value="${selectedSeverity}"]`);
            if (btn) btn.classList.add('selected');
        }
        if (selectedFrequency) {
            const btn = frequencyGrid.querySelector(`.btn-option[data-value="${selectedFrequency}"]`);
            if (btn) btn.classList.add('selected');
        }
        if (selectedDuration) {
            const btn = durationGrid.querySelector(`.btn-option[data-value="${selectedDuration}"]`);
            if (btn) btn.classList.add('selected');
        }
        if (selectedHistory.length > 0) {
            selectedHistory.forEach(val => {
                const btn = historyGrid.querySelector(`.btn-option[data-value="${val}"]`);
                if (btn) btn.classList.add('selected');
            });
        }
        if (patientData.additionalNotes && notesTextarea) {
            notesTextarea.value = patientData.additionalNotes;
            if (charCountEl) {
                charCountEl.textContent = patientData.additionalNotes.length;
            }
            // Auto expand height
            notesTextarea.style.height = 'auto';
            notesTextarea.style.height = notesTextarea.scrollHeight + 'px';
        }
        validateForm();
    }

    initFormState();
});
