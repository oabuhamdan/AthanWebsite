// Prayer Item Inline Panel JavaScript
document.addEventListener('DOMContentLoaded', function () {
    // Initialize prayer item inline panels
    initializePrayerItemPanels();

    // Re-initialize when new panels are added (e.g., in formsets)
    document.addEventListener('formset:added', function (event) {
        initializePrayerItemPanels();
    });
});

function initializePrayerItemPanels() {
    const panels = document.querySelectorAll('.prayer-item-inline-panel');

    panels.forEach(function (panel) {
        if (panel.dataset.initialized) {
            return; // Already initialized
        }

        // Mark as initialized
        panel.dataset.initialized = 'true';

        // Add form validation
        setupValidation(panel);

        // Add interactive features
        setupInteractiveFeatures(panel);
    });
}

function setupValidation(panel) {
    const fieldName = panel.dataset.fieldName;

    // Validate iqama time vs iqama after fields
    const iqamaTimeField = panel.querySelector(`#id_${fieldName}_iqama_time`);
    const iqamaAfterField = panel.querySelector(`#id_${fieldName}_iqama_after`);

    if (iqamaTimeField && iqamaAfterField) {
        // Add mutual exclusivity validation
        iqamaTimeField.addEventListener('input', function () {
            if (this.value) {
                iqamaAfterField.value = '';
                iqamaAfterField.disabled = true;
                showFieldHint(iqamaAfterField, 'Disabled when Iqama Time is set');
            } else {
                iqamaAfterField.disabled = false;
                hideFieldHint(iqamaAfterField);
            }
        });

        iqamaAfterField.addEventListener('input', function () {
            if (this.value) {
                iqamaTimeField.value = '';
                iqamaTimeField.disabled = true;
                showFieldHint(iqamaTimeField, 'Disabled when Iqama After is set');
            } else {
                iqamaTimeField.disabled = false;
                hideFieldHint(iqamaTimeField);
            }
        });

        // Initialize state
        if (iqamaTimeField.value) {
            iqamaAfterField.disabled = true;
            showFieldHint(iqamaAfterField, 'Disabled when Iqama Time is set');
        } else if (iqamaAfterField.value) {
            iqamaTimeField.disabled = true;
            showFieldHint(iqamaTimeField, 'Disabled when Iqama After is set');
        }
    }

    // Validate positive numbers for iqama_after
    if (iqamaAfterField) {
        iqamaAfterField.addEventListener('input', function () {
            const value = parseInt(this.value);
            if (value < 0) {
                this.value = 0;
            }
        });
    }
}

function setupInteractiveFeatures(panel) {
    // Add visual feedback for checkbox changes

    // Add hover effects for better UX
    const fields = panel.querySelectorAll('.prayer-field');
    fields.forEach(function (field) {
        field.addEventListener('mouseenter', function () {
            this.style.backgroundColor = 'rgba(0, 0, 0, 0.02)';
        });

        field.addEventListener('mouseleave', function () {
            this.style.backgroundColor = 'transparent';
        });
    });
}

function showFieldHint(field, message) {
    // Remove existing hint
    hideFieldHint(field);

    const hint = document.createElement('div');
    hint.className = 'prayer-field-hint';
    hint.textContent = message;
    hint.style.cssText = `
        font-size: 0.75rem;
        color: #6b7280;
        margin-top: 0.25rem;
        font-style: italic;
    `;

    field.parentNode.appendChild(hint);
}

function hideFieldHint(field) {
    const existingHint = field.parentNode.querySelector('.prayer-field-hint');
    if (existingHint) {
        existingHint.remove();
    }
}

// Form submission handling
document.addEventListener('submit', function (event) {
    const form = event.target;
    const prayerPanels = form.querySelectorAll('.prayer-item-inline-panel');

    prayerPanels.forEach(function (panel) {
        // Re-enable any disabled fields before submission
        const disabledFields = panel.querySelectorAll('input:disabled');
        disabledFields.forEach(function (field) {
            field.disabled = false;
        });
    });
});