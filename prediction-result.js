/**
 * AI Healthcare Symptom Checker
 * Step 6: Prediction Engine Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    const predictionsContainer = document.getElementById('predictions-container');
    const emergencySection = document.getElementById('emergency-section');
    const emergencyMessage = document.getElementById('emergency-message');

    // 1. Load data from LocalStorage
    const sessionData = JSON.parse(localStorage.getItem('patientData') || '{}');
    const allSymptoms = sessionData.symptoms || [];

    // Load AI Prediction Data
    const predictionData = JSON.parse(localStorage.getItem('predictionData') || '{}');

    // Display Loading State dynamically if data missing or show the data
    if (!predictionData || Object.keys(predictionData).length === 0) {
        predictionsContainer.innerHTML = '<p style="text-align:center; color: #95a5a6;"><i class="fas fa-spinner fa-spin"></i> Loading AI Analysis...</p>';
        return;
    }

    renderResults(predictionData);

    /**
     * Render UI Cards based on AI response and matched diseases
     */
    /**
     * Helper function to escape HTML special characters safely
     */
    function escapeHtml(text) {
        if (text === null || text === undefined) return '';
        const div = document.createElement('div');
        div.textContent = String(text);
        return div.innerHTML;
    }

    /**
     * Render UI Cards based on AI response and matched diseases
     */
    function renderResults(data) {
        predictionsContainer.innerHTML = '';
        
        // 1. Render AI Analysis Card
        if (data.ai_analysis) {
            const aiCard = document.createElement('div');
            aiCard.className = 'analysis-card glass-morphism result-card animate-fade-in';
            aiCard.style.animationDelay = `0.1s`;
            
            // Highlight emergency keywords
            const aiContent = data.ai_analysis.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
            const isEmergency = aiContent.toLowerCase().includes('emergency') || aiContent.toLowerCase().includes('severe');
            
            if (isEmergency) {
                aiCard.style.borderLeft = '5px solid #f44336';
            }
 
            aiCard.innerHTML = `
                <div class="confidence-badge" style="background:#e3f2fd; color:#2e7d32;"><i class="fas fa-robot"></i> AI Analysis</div>
                <h2 style="font-size: 1.6rem; color: #1a365d; margin-bottom: 15px;">Assistant Overview</h2>
                <div style="font-size: 1rem; color: #333; line-height: 1.6; white-space: pre-wrap;">${aiContent}</div>
            `;
            
            predictionsContainer.appendChild(aiCard);
        }
 
        // 2. Render Matched Conditions Cards
        if (data.matches && data.matches.length > 0) {
            const matchesTitle = document.createElement('h3');
            matchesTitle.textContent = "Matched Medical Conditions";
            matchesTitle.style.marginTop = "30px";
            matchesTitle.style.marginBottom = "15px";
            matchesTitle.style.color = "#1a365d";
            predictionsContainer.appendChild(matchesTitle);

            data.matches.forEach((res, index) => {
                const card = document.createElement('div');
                card.className = 'analysis-card glass-morphism result-card animate-fade-in';
                card.style.animationDelay = `${(index + 2) * 0.1}s`;

                // ── Phase 3: Disease name — robust fallback chain ──
                const diseaseName =
                    res.Possible_Disease ||
                    res.Disease ||
                    res.disease ||
                    res.condition ||
                    res.diagnosis ||
                    res.label ||
                    "Unknown Condition";

                // ── Phase 4: Specialist — robust fallback chain ──
                const specialist =
                    res.Specialist ||
                    res.specialist ||
                    res.recommended_specialist ||
                    res.recommendedDoctor ||
                    res['Recommended Doctor'] ||
                    res.doctor ||
                    data.recommendedDoctor ||
                    "General Physician";

                // ── Phase 3: Confidence — strip trailing % if already present ──
                const rawConfidence = res.Confidence || res.confidence || null;
                const confidenceDisplay = rawConfidence
                    ? (String(rawConfidence).endsWith('%') ? String(rawConfidence) : rawConfidence + '%')
                    : null;
                const confidenceBand = res.Confidence_Band || null;
                const badgeText = confidenceBand
                    ? `${confidenceDisplay} — ${confidenceBand}`
                    : (confidenceDisplay ? `${confidenceDisplay} Confidence` : 'Database Match');

                // ── Phase 3: Emergency level — map to human-readable severity ──
                const emergencyLevelRaw =
                    res.Emergency_Level || res.emergency_level ||
                    res.Severity || res.severity || "low";
                const emergencyMap = {
                    "critical": "⚠️ Critical — Seek Emergency Care",
                    "high": "🔴 High Urgency — Seek Prompt Care",
                    "moderate": "🟠 Moderate — Consult Doctor Soon",
                    "low": "🟢 Low Urgency — Monitor & Follow Up"
                };
                const severityLabel = emergencyMap[emergencyLevelRaw.toLowerCase()] || "Consult Doctor";
                const isEmergency = ["critical", "high"].includes(emergencyLevelRaw.toLowerCase());
                const urgencyStyle = isEmergency
                    ? 'color:#d32f2f; font-weight:bold;'
                    : 'color:#2e7d32; font-weight:bold;';

                if (isEmergency) {
                    card.style.borderLeft = '5px solid #f44336';
                }

                // ── Phase 3: Reasons object — extract matched symptom evidence ──
                const reasonsObj = res.Reasons || res.reasons || null;
                let reasonsHtml = '';
                if (reasonsObj && typeof reasonsObj === 'object') {
                    const matchedPrimary = reasonsObj.matched_primary || [];
                    const matchedSecondary = reasonsObj.matched_secondary || [];
                    const matchedRedFlags = reasonsObj.matched_red_flags || [];
                    const clinicalContrib = reasonsObj.clinical_contribution || null;
                    const mlContrib = reasonsObj.ml_contribution || null;
                    const chronicity = reasonsObj.chronicity_alignment || null;

                    const evidenceItems = [];
                    if (matchedPrimary.length > 0)
                        evidenceItems.push(`Primary symptoms matched: <strong>${matchedPrimary.map(escapeHtml).join(', ')}</strong>`);
                    if (matchedSecondary.length > 0)
                        evidenceItems.push(`Supporting symptoms: ${matchedSecondary.map(escapeHtml).join(', ')}`);
                    if (matchedRedFlags.length > 0)
                        evidenceItems.push(`⚠️ Red flag indicators: ${matchedRedFlags.map(escapeHtml).join(', ')}`);
                    if (clinicalContrib)
                        evidenceItems.push(`Clinical engine: ${escapeHtml(clinicalContrib)}`);
                    if (chronicity)
                        evidenceItems.push(`Duration alignment: ${escapeHtml(chronicity)}`);
                    if (mlContrib)
                        evidenceItems.push(`ML pattern: ${escapeHtml(mlContrib)}`);

                    if (evidenceItems.length > 0) {
                        reasonsHtml = `
                            <div class="reasons-container" style="margin-top:15px; padding-top:12px; border-top:1.5px dashed #e0e0e0;">
                                <span style="font-size:0.82rem; font-weight:700; color:#7f8c8d; text-transform:uppercase; letter-spacing:0.5px;">Clinical Evidence:</span>
                                <ul style="margin:6px 0 0 0; padding-left:20px; font-size:0.88rem; color:#555; line-height:1.5;">
                                    ${evidenceItems.map(item => `<li style="margin-bottom:4px;">${item}</li>`).join('')}
                                </ul>
                            </div>`;
                    }
                }

                // ── Clinical Mimics (differential diagnoses) ──
                const mimics = res.Clinical_Mimics || res.clinical_mimics || [];
                let mimicsHtml = '';
                if (mimics.length > 0) {
                    mimicsHtml = `
                        <div style="margin-top:12px; padding-top:10px; border-top:1px dashed #e8eaf6;">
                            <span style="font-size:0.82rem; font-weight:700; color:#7986cb; text-transform:uppercase; letter-spacing:0.5px;">
                                <i class="fas fa-code-branch"></i> Differential Diagnoses to Rule Out:
                            </span>
                            <span style="font-size:0.88rem; color:#555; margin-left:6px;">${mimics.map(escapeHtml).join(' &bull; ')}</span>
                        </div>`;
                }

                card.innerHTML = `
                    <div class="confidence-badge">${badgeText}</div>
                    <h2 style="font-size:1.4rem; color:#1a365d; margin-bottom:10px;">${escapeHtml(diseaseName)}</h2>
                    <p style="font-size:0.95rem; margin-bottom:8px;">
                        <i class="fas fa-exclamation-triangle"></i> Urgency: <span style="${urgencyStyle}">${severityLabel}</span>
                    </p>
                    ${reasonsHtml}
                    ${mimicsHtml}
                    <div class="doctor-suggestion">
                        <i class="fas fa-user-md"></i>
                        Recommended Specialist: <strong>${escapeHtml(specialist)}</strong>
                    </div>
                `;
                predictionsContainer.appendChild(card);
            });
        }
 
        // If nothing matches and no AI analysis
        if (!data.ai_analysis && (!data.matches || data.matches.length === 0)) {
            predictionsContainer.innerHTML = '<p style="text-align:center; color: #95a5a6;">No specific matching conditions found. Symptoms may be non-specific or rare.</p>';
        }

        // 3. Render Professional Summary Report Section
        const reportContainer = document.getElementById('report-container');
        if (reportContainer) {
            reportContainer.innerHTML = '';
            
            // Format report ID and date
            const dateStr = new Date().toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'long',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
            const reportId = 'MED-' + Math.floor(100000 + Math.random() * 900000);

            // Safe fallback demographics
            const age = sessionData.age ? `${sessionData.age} years` : 'Not specified';
            const sex = sessionData.sex || sessionData.gender || 'Not specified';
            
            // Safe fallback symptom summary
            const bodyPart = sessionData.selectedBodyPart || sessionData.mainPart || 'Not specified';
            const subBodyPart = sessionData.selectedSubPart || sessionData.subPart || 'Not specified';
            const feeling = sessionData.feeling || 'Not specified';
            const severity = sessionData.severity || 'Not specified';
            const frequency = sessionData.frequency || 'Not specified';
            const duration = sessionData.duration || 'Not specified';
            
            const symptomListText = allSymptoms.length > 0 ? allSymptoms.join(', ') : 'Not specified';
            
            // Safe fallback medical history & notes
            const medicalHistory = sessionData.medicalHistory || [];
            const historyText = medicalHistory.length > 0 ? medicalHistory.join(', ') : 'None reported';
            const additionalNotes = sessionData.additionalNotes ? sessionData.additionalNotes.trim() : 'None reported';
            
            // Safe fallback doctor — prefer match-level Specialist if available
            const matchSpecialist = (data.matches && data.matches.length > 0)
                ? (data.matches[0].Specialist || data.matches[0].specialist || null)
                : null;
            const recommendedDoctor = matchSpecialist || data.recommendedDoctor || 'General Physician';
            const doctorReason = data.doctorReason || ["Evaluated based on clinical presentation and symptom localization"];

            // Format top conditions list for the report
            let conditionsHtml = '';
            if (data.matches && data.matches.length > 0) {
                conditionsHtml = data.matches.map(m => {
                    const name =
                        m.Possible_Disease ||
                        m.Disease || m.disease ||
                        m.condition || m.diagnosis || "Unknown Condition";
                    const rawPct = m.Confidence || m.confidence || 50;
                    const pctDisplay = String(rawPct).endsWith('%') ? String(rawPct) : rawPct + '%';
                    return `
                        <div class="report-condition-row">
                            <span class="report-condition-name">${escapeHtml(name)}</span>
                            <span class="report-condition-pct">${escapeHtml(pctDisplay)} Match</span>
                        </div>
                    `;
                }).join('');
            } else {
                conditionsHtml = `<p style="font-size: 0.95rem; color: #7f8c8d; font-style: italic;">No highly correlating conditions mapped.</p>`;
            }

            // Create Doctor Recommendation box
            const doctorReasonsListHtml = doctorReason.map(r => `<li>${escapeHtml(r)}</li>`).join('');

            // Safe HTML template for report card
            const reportHtml = `
                <div class="report-card animate-fade-in" style="animation-delay: 0.8s;" id="report-card-section">
                    <!-- Report Header -->
                    <div class="report-header">
                        <div class="report-title-area">
                            <h2><i class="fas fa-file-medical" style="color: var(--primary-color);"></i> Clinical Summary</h2>
                            <p>AI-assisted Preliminary Symptom Assessment</p>
                        </div>
                        <div class="report-meta">
                            <strong>Report ID:</strong> ${escapeHtml(reportId)}<br>
                            <strong>Date:</strong> ${escapeHtml(dateStr)}
                        </div>
                    </div>
                    
                    <!-- Report Grid Details -->
                    <div class="report-grid">
                        <!-- Demographics & Symptoms -->
                        <div class="report-section">
                            <h3>Patient Intake</h3>
                            <div class="report-data-item">
                                <span class="label">Age:</span>
                                <span class="value">${escapeHtml(age)}</span>
                            </div>
                            <div class="report-data-item">
                                <span class="label">Gender:</span>
                                <span class="value" style="text-transform: capitalize;">${escapeHtml(sex)}</span>
                            </div>
                            <div class="report-data-item">
                                <span class="label">Body Region:</span>
                                <span class="value" style="text-transform: capitalize;">${escapeHtml(bodyPart)} (${escapeHtml(subBodyPart)})</span>
                            </div>
                            <div class="report-data-item">
                                <span class="label">Primary Sensation:</span>
                                <span class="value" style="text-transform: capitalize;">${escapeHtml(feeling)}</span>
                            </div>
                        </div>
                        
                        <!-- Timeline & Severity -->
                        <div class="report-section">
                            <h3>Symptom Timeline</h3>
                            <div class="report-data-item">
                                <span class="label">Severity Level:</span>
                                <span class="value" style="text-transform: capitalize; font-weight: 800;">${escapeHtml(severity)}</span>
                            </div>
                            <div class="report-data-item">
                                <span class="label">Frequency:</span>
                                <span class="value" style="text-transform: capitalize;">${escapeHtml(frequency)}</span>
                            </div>
                            <div class="report-data-item">
                                <span class="label">Duration:</span>
                                <span class="value">${escapeHtml(duration)}</span>
                            </div>
                        </div>

                        <!-- Symptoms Checklist -->
                        <div class="report-section full-width">
                            <h3>Reported Symptoms</h3>
                            <p style="font-size: 0.95rem; line-height: 1.5; color: #1e293b;">
                                ${escapeHtml(symptomListText)}
                            </p>
                        </div>

                        <!-- Underlying History & Patient Notes -->
                        <div class="report-section">
                            <h3>Medical History</h3>
                            <p style="font-size: 0.95rem; line-height: 1.5; color: #1e293b;">
                                ${escapeHtml(historyText)}
                            </p>
                        </div>
                        <div class="report-section">
                            <h3>Patient Context Notes</h3>
                            <p style="font-size: 0.95rem; line-height: 1.5; color: #1e293b; white-space: pre-wrap; font-style: italic;">
                                ${escapeHtml(additionalNotes)}
                            </p>
                        </div>
                        
                        <!-- Assessment Matches -->
                        <div class="report-section full-width">
                            <h3>Likely Database Matches</h3>
                            <div style="margin-top: 10px;">
                                ${conditionsHtml}
                            </div>
                        </div>
                    </div>

                    <!-- Recommended Specialist -->
                    <div class="doctor-rec-box">
                        <div class="doctor-rec-header">
                            <i class="fas fa-user-md"></i>
                            Recommended Specialist: ${escapeHtml(recommendedDoctor)}
                            ${data.aiFallbackTriggered ? `<span style="font-size:0.72rem; background:#f3e8ff; color:#6d28d9; padding:3px 10px; border-radius:50px; font-weight:700; margin-left:10px; white-space:nowrap;"><i class="fas fa-wand-magic-sparkles"></i> AI-Enhanced</span>` : ''}
                        </div>
                        <ul style="margin: 0; padding-left: 20px; font-size: 0.95rem; line-height: 1.5;">
                            ${doctorReasonsListHtml}
                        </ul>
                    </div>

                    <!-- Medical Disclaimer -->
                    <div class="disclaimer-box" style="margin-top: 25px; padding: 15px; border: 1.5px dashed #cbd5e1; border-radius: 12px; font-size: 0.82rem; text-align: left; background: #f8fafc; line-height: 1.4;">
                        <strong>Disclaimer:</strong> This is an AI-assisted preliminary assessment and not a confirmed medical diagnosis. Please consult a licensed healthcare professional.
                    </div>
                    
                    <!-- Print Button Action -->
                    <button class="btn-print-report no-print" id="print-report-btn">
                        <i class="fas fa-print"></i> Print / Save PDF Medical Report
                    </button>
                </div>
            `;
            
            reportContainer.innerHTML = reportHtml;

            // Bind Print Button Click Action
            const printBtn = document.getElementById('print-report-btn');
            if (printBtn) {
                printBtn.addEventListener('click', () => {
                    window.print();
                });
            }
        }

        // 4. AI Fallback Card — rendered only when AI specialist fallback was used
        if (data.aiFallbackTriggered) {
            renderAiFallbackCard(data);
        }
    }

    /**
     * Render the AI-Enhanced Specialist Guidance card.
     * Called only when aiFallbackTriggered === true in the API response.
     * Uses existing project CSS classes only — no new stylesheets required.
     */
    function renderAiFallbackCard(data) {
        const container = document.getElementById('predictions-container');
        if (!container) return;

        const healthTips     = data.aiHealthTips     || [];
        const warningSigns   = data.aiWarningSigns   || [];
        const preventionTips = data.aiPreventionTips || [];
        const specialist     = data.recommendedDoctor || 'General Physician';

        const tipsHtml = healthTips.length > 0
            ? `<ul style="margin:8px 0 0 0; padding-left:20px; font-size:0.92rem; color:#1e293b; line-height:1.8;">${healthTips.map(t => `<li>${escapeHtml(t)}</li>`).join('')}</ul>`
            : '';

        const warningsHtml = warningSigns.length > 0
            ? `<ul style="margin:8px 0 0 0; padding-left:20px; font-size:0.92rem; color:#c0392b; line-height:1.8;">${warningSigns.map(w => `<li>${escapeHtml(w)}</li>`).join('')}</ul>`
            : '';

        const preventionHtml = preventionTips.length > 0
            ? `<ul style="margin:8px 0 0 0; padding-left:20px; font-size:0.92rem; color:#1e293b; line-height:1.8;">${preventionTips.map(p => `<li>${escapeHtml(p)}</li>`).join('')}</ul>`
            : '';

        const card = document.createElement('div');
        card.className = 'analysis-card glass-morphism result-card animate-fade-in';
        card.style.animationDelay = '0.4s';
        card.style.borderLeft = '6px solid #7c3aed';
        card.id = 'ai-fallback-card';

        card.innerHTML = `
            <div class="confidence-badge" style="background:#f3e8ff; color:#6d28d9; font-size:0.8rem;">
                <i class="fas fa-wand-magic-sparkles"></i>&nbsp; AI-Enhanced Recommendation
            </div>
            <h2 style="font-size:1.35rem; color:#1a365d; margin-bottom:18px; margin-top:4px;">
                <i class="fas fa-robot" style="color:#7c3aed; margin-right:8px;"></i>AI Specialist Guidance
            </h2>
            <div class="doctor-suggestion" style="border-color:#ede9fe; background:#faf5ff; border-radius:12px; padding:14px 18px; margin-bottom:20px;">
                <i class="fas fa-user-md" style="color:#7c3aed;"></i>
                Recommended Specialist: <strong style="color:#5b21b6;">${escapeHtml(specialist)}</strong>
            </div>
            ${healthTips.length > 0 ? `<div style="margin-bottom:18px;"><div style="font-size:0.8rem; font-weight:700; color:#7c3aed; text-transform:uppercase; letter-spacing:0.6px; margin-bottom:4px;"><i class="fas fa-lightbulb"></i>&nbsp; Health Tips</div>${tipsHtml}</div>` : ''}
            ${warningSigns.length > 0 ? `<div style="margin-bottom:18px; padding:14px 18px; background:#fff5f5; border-radius:12px; border:1px solid #fed7d7;"><div style="font-size:0.8rem; font-weight:700; color:#c0392b; text-transform:uppercase; letter-spacing:0.6px; margin-bottom:4px;"><i class="fas fa-triangle-exclamation"></i>&nbsp; Warning Signs — Seek Care If:</div>${warningsHtml}</div>` : ''}
            ${preventionTips.length > 0 ? `<div><div style="font-size:0.8rem; font-weight:700; color:#2e7d32; text-transform:uppercase; letter-spacing:0.6px; margin-bottom:4px;"><i class="fas fa-shield-heart"></i>&nbsp; Prevention Suggestions</div>${preventionHtml}</div>` : ''}
        `;

        container.appendChild(card);
    }
});