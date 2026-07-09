/**
 * AI Healthcare Symptom Checker
 * Script for Patient Details Validation
 */

document.addEventListener('DOMContentLoaded', () => {
    const patientForm = document.getElementById('patientForm');
    const proceedBtn = document.getElementById('proceedBtn');

    patientForm.addEventListener('submit', (e) => {
        // Prevent default form submission
        e.preventDefault();

        // Get form values
        const patientName = document.getElementById('patientName').value.trim();
        const age = document.getElementById('age').value;
        const sex = document.querySelector('input[name="sex"]:checked');

        // Validation Logic
        if (!patientName) {
            showAlert('Please enter the patient name.');
            return;
        }

        if (!age || age <= 0 || age > 120) {
            showAlert('Please enter a valid age (1-120).');
            return;
        }

        if (!sex) {
            showAlert('Please select a gender.');
            return;
        }

        // If validation passes, store data (optional for future use)
        const patientData = {
            name: patientName,
            age: age,
            sex: sex.value
        };
        
        // Store in localStorage for the next page access
        localStorage.setItem('patientData', JSON.stringify(patientData));

        // Add a small loading state to the button before redirecting
        proceedBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
        proceedBtn.style.opacity = '0.8';
        proceedBtn.disabled = true;

        // Redirect to bodyparts.html after a small delay for smooth UX
        setTimeout(() => {
            window.location.href = 'bodyparts.html';
        }, 800);
    });

    /**
     * Function to show custom alert (using basic alert for now, can be styled later)
     */
    function showAlert(message) {
        // You could replace this with a modern SweetAlert or a custom modal
        alert(message);
    }
});
