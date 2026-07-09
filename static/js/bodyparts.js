/**
 * AI Healthcare Symptom Checker
 * Body Part Selection Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    const partCards = document.querySelectorAll('.part-card');

    partCards.forEach(card => {
        card.addEventListener('click', () => {
            const selectedPart = card.getAttribute('data-part');
            
            // Visual feedback on click
            card.style.transform = 'scale(0.96)';
            card.style.borderColor = '#007bff';

            // Store selection
            const patientData = JSON.parse(localStorage.getItem('patientData') || '{}');
            patientData.selectedBodyPart = selectedPart;
            localStorage.setItem('patientData', JSON.stringify(patientData));

            // CORRECT FLOW: Redirect to subbodyparts.html instead of symptoms.html
            setTimeout(() => {
                window.location.href = `subbodyparts.html?part=${encodeURIComponent(selectedPart)}`;
            }, 300);
        });
    });
});
