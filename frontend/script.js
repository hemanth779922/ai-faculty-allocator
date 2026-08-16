document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const numSectionsInput = document.getElementById('numSections');
    const numSubjectsInput = document.getElementById('numSubjects');
    const sectionsPerFacultyInput = document.getElementById('sectionsPerFaculty');
    const maxSubjectsInput = document.getElementById('maxSubjectsPerFaculty');

    const calcFacultyRequired = document.getElementById('calcFacultyRequired');
    const calcFormula = document.getElementById('calcFormula');
    const divisibilityBadge = document.getElementById('divisibilityBadge');

    const weightPref = document.getElementById('weightPref');
    const weightExp = document.getElementById('weightExp');
    const weightSkill = document.getElementById('weightSkill');
    const weightQual = document.getElementById('weightQual');
    const weightsTotal = document.getElementById('weightsTotal');

    const valPref = document.getElementById('valPref');
    const valExp = document.getElementById('valExp');
    const valSkill = document.getElementById('valSkill');
    const valQual = document.getElementById('valQual');

    const filePref = document.getElementById('filePref');
    const fileExp = document.getElementById('fileExp');
    const namePref = document.getElementById('namePref');
    const nameExp = document.getElementById('nameExp');
    const dropzonePref = document.getElementById('dropzonePref');
    const dropzoneExp = document.getElementById('dropzoneExp');

    const btnValidate = document.getElementById('btnValidate');
    const btnDownloadSample = document.getElementById('btnDownloadSample');
    const allocationForm = document.getElementById('allocationForm');

    const emptyState = document.getElementById('emptyState');
    const loadingState = document.getElementById('loadingState');
    const errorBox = document.getElementById('errorBox');
    const errorMessage = document.getElementById('errorMessage');
    const errorDetails = document.getElementById('errorDetails');
    const resultsContent = document.getElementById('resultsContent');

    // Metrics Display
    const resSections = document.getElementById('resSections');
    const resSubjects = document.getElementById('resSubjects');
    const resFacReq = document.getElementById('resFacReq');
    const resAvgScore = document.getElementById('resAvgScore');

    // Tab Containers
    const matrixTableContainer = document.getElementById('matrixTableContainer');
    const facultyTableContainer = document.getElementById('facultyTableContainer');
    const aiExplanationContent = document.getElementById('aiExplanationContent');
    const traceTimeline = document.getElementById('traceTimeline');

    // 1. Live Calculation of Required Faculty
    function updateCalculatedMetrics() {
        const sections = parseInt(numSectionsInput.value) || 0;
        const perFaculty = parseInt(sectionsPerFacultyInput.value) || 0;

        if (perFaculty > 0 && sections > 0) {
            const required = sections / perFaculty;
            calcFacultyRequired.textContent = `${required} faculty per subject`;
            calcFormula.textContent = `Formula: ${sections} sections / ${perFaculty} sections per faculty`;

            const remainder = sections % perFaculty;
            if (remainder === 0) {
                divisibilityBadge.className = 'divisibility-badge valid';
                divisibilityBadge.innerHTML = '<i class="fa-solid fa-check-circle"></i> Valid Division';
            } else {
                divisibilityBadge.className = 'divisibility-badge invalid';
                divisibilityBadge.innerHTML = `<i class="fa-solid fa-triangle-exclamation"></i> Remainder: ${remainder}`;
            }
        } else {
            calcFacultyRequired.textContent = 'Invalid configuration';
            calcFormula.textContent = 'Sections per faculty must be > 0';
            divisibilityBadge.className = 'divisibility-badge invalid';
            divisibilityBadge.innerHTML = '<i class="fa-solid fa-circle-xmark"></i> Invalid';
        }
    }

    numSectionsInput.addEventListener('input', updateCalculatedMetrics);
    sectionsPerFacultyInput.addEventListener('input', updateCalculatedMetrics);
    updateCalculatedMetrics();

    // 2. Weight Sliders Sync
    function updateWeightDisplays() {
        valPref.textContent = `${weightPref.value}%`;
        valExp.textContent = `${weightExp.value}%`;
        valSkill.textContent = `${weightSkill.value}%`;
        valQual.textContent = `${weightQual.value}%`;

        const total = parseInt(weightPref.value) + parseInt(weightExp.value) + parseInt(weightSkill.value) + parseInt(weightQual.value);
        weightsTotal.textContent = `Total: ${total}%`;
        weightsTotal.style.color = total === 100 ? 'var(--accent)' : 'var(--warning)';
    }

    [weightPref, weightExp, weightSkill, weightQual].forEach(slider => {
        slider.addEventListener('input', updateWeightDisplays);
    });
    updateWeightDisplays();

    // 3. Dropzone File Pickers & Drag-Drop
    function setupDropzone(dropzone, input, nameLabel, defaultText) {
        dropzone.addEventListener('click', (e) => {
            if (e.target.tagName !== 'A') {
                input.click();
            }
        });

        input.addEventListener('change', () => {
            if (input.files.length > 0) {
                nameLabel.textContent = `Selected: ${input.files[0].name}`;
                nameLabel.style.color = '#34d399';
            } else {
                nameLabel.textContent = defaultText;
                nameLabel.style.color = 'var(--accent)';
            }
        });

        ['dragenter', 'dragover'].forEach(eventName => {
            dropzone.addEventListener(eventName, (e) => {
                e.preventDefault();
                dropzone.classList.add('dragover');
            }, false);
        });

        ['dragleave', 'drop'].forEach(eventName => {
            dropzone.addEventListener(eventName, (e) => {
                e.preventDefault();
                dropzone.classList.remove('dragover');
            }, false);
        });

        dropzone.addEventListener('drop', (e) => {
            const dt = e.dataTransfer;
            const files = dt.files;
            if (files.length > 0) {
                input.files = files;
                nameLabel.textContent = `Selected: ${files[0].name}`;
                nameLabel.style.color = '#34d399';
            }
        });
    }

    setupDropzone(dropzonePref, filePref, namePref, 'Using default sample_preferences.xlsx');
    setupDropzone(dropzoneExp, fileExp, nameExp, 'Using default sample_experience.xlsx');

    // 4. Download Sample Excel
    btnDownloadSample.addEventListener('click', async () => {
        try {
            const response = await fetch('/api/sample-data', { method: 'POST' });
            if (response.ok) {
                const blob = await response.blob();
                const downloadUrl = window.URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = downloadUrl;
                a.download = 'faculty_sample_excel_files.zip';
                document.body.appendChild(a);
                a.click();
                a.remove();
            }
        } catch (err) {
            alert('Failed to download sample data package.');
        }
    });

    // Helper: Show UI States
    function showState(stateName) {
        emptyState.classList.add('hidden');
        loadingState.classList.add('hidden');
        errorBox.classList.add('hidden');
        resultsContent.classList.add('hidden');

        if (stateName === 'loading') loadingState.classList.remove('hidden');
        if (stateName === 'error') errorBox.classList.remove('hidden');
        if (stateName === 'results') resultsContent.classList.remove('hidden');
        if (stateName === 'empty') emptyState.classList.remove('hidden');
    }

    // Helper: Render Error Message
    function showError(title, message, details = []) {
        showState('error');
        document.getElementById('errorTitle').textContent = title;
        errorMessage.textContent = message;
        errorDetails.innerHTML = '';
        if (details && details.length > 0) {
            details.forEach(d => {
                const li = document.createElement('li');
                li.textContent = d;
                errorDetails.appendChild(li);
            });
        }
    }

    // 5. Data Validation Trigger
    btnValidate.addEventListener('click', async () => {
        showState('loading');
        document.getElementById('loadingTitle').textContent = 'Validating Excel Files & Constraints...';
        document.getElementById('loadingMessage').textContent = 'Checking section divisibility, column schema integrity, and faculty counts per subject.';

        const formData = new FormData();
        formData.append('num_sections', numSectionsInput.value);
        formData.append('num_subjects', numSubjectsInput.value);
        formData.append('sections_per_faculty', sectionsPerFacultyInput.value);
        formData.append('max_subjects_per_faculty', maxSubjectsInput.value);

        if (filePref.files.length > 0) formData.append('pref_file', filePref.files[0]);
        if (fileExp.files.length > 0) formData.append('exp_file', fileExp.files[0]);

        try {
            const response = await fetch('/api/validate', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            if (data.success) {
                alert(`Validation Passed!\n\nFaculty Required per Subject: ${data.summary.faculty_required_per_subject}\nTotal Available Faculty: ${data.summary.total_faculty_count}\nDivisibility Check: OK`);
                showState('empty');
            } else {
                showError(data.error_type || 'Validation Failed', data.message, data.details);
            }
        } catch (err) {
            showError('Network / System Error', err.message);
        }
    });

    // 6. Form Submission - Run Allocation Pipeline
    allocationForm.addEventListener('submit', async (e) => {
        e.preventDefault();

        showState('loading');
        document.getElementById('loadingTitle').textContent = 'Running Optimization Engine...';
        document.getElementById('loadingMessage').textContent = 'Executing Google OR-Tools integer solver to maximize compatibility score subject to all constraints.';

        const formData = new FormData();
        formData.append('num_sections', numSectionsInput.value);
        formData.append('num_subjects', numSubjectsInput.value);
        formData.append('sections_per_faculty', sectionsPerFacultyInput.value);
        formData.append('max_subjects_per_faculty', maxSubjectsInput.value);

        const totalW = parseInt(weightPref.value) + parseInt(weightExp.value) + parseInt(weightSkill.value) + parseInt(weightQual.value);
        formData.append('weight_pref', parseFloat(weightPref.value) / (totalW || 100));
        formData.append('weight_exp', parseFloat(weightExp.value) / (totalW || 100));
        formData.append('weight_skill', parseFloat(weightSkill.value) / (totalW || 100));
        formData.append('weight_qual', parseFloat(weightQual.value) / (totalW || 100));

        if (filePref.files.length > 0) formData.append('pref_file', filePref.files[0]);
        if (fileExp.files.length > 0) formData.append('exp_file', fileExp.files[0]);

        try {
            const response = await fetch('/api/allocate', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();
            if (data.success) {
                renderResults(data);
                showState('results');
            } else {
                showError(data.error_type || 'Allocation Error', data.message, data.details);
            }
        } catch (err) {
            showError('Allocation Execution Error', err.message);
        }
    });

    // Render Full Allocation Result Views
    function renderResults(data) {
        const summary = data.summary;
        const allocData = data.allocation_data;

        // Banner
        resSections.textContent = summary.num_sections;
        resSubjects.textContent = summary.num_subjects;
        resFacReq.textContent = summary.faculty_required_per_subject;
        resAvgScore.textContent = `${summary.average_score} / 100`;

        // 1. Matrix View Table
        const subjects = allocData.subjects;
        const sectionNames = allocData.section_names;
        const matrix = allocData.final_allocation_matrix;

        let matrixHtml = '<table><thead><tr><th>Section</th>';
        subjects.forEach(s => matrixHtml += `<th>${s}</th>`);
        matrixHtml += '</tr></thead><tbody>';

        sectionNames.forEach(sec => {
            matrixHtml += `<tr><td class="td-bold">${sec}</td>`;
            subjects.forEach(s => {
                const val = matrix[sec] ? matrix[sec][s] : 'N/A';
                matrixHtml += `<td class="td-highlight">${val}</td>`;
            });
            matrixHtml += '</tr>';
        });
        matrixHtml += '</tbody></table>';
        matrixTableContainer.innerHTML = matrixHtml;

        // 2. Faculty Detail View Table
        const facAllocs = allocData.faculty_allocations;
        let facHtml = `<table>
            <thead>
                <tr>
                    <th>Faculty ID</th>
                    <th>Faculty Name</th>
                    <th>Subject</th>
                    <th>Sections Assigned</th>
                    <th>Pref Rank</th>
                    <th>Experience</th>
                    <th>Skill Level</th>
                    <th>Score</th>
                </tr>
            </thead>
            <tbody>`;

        facAllocs.forEach(row => {
            facHtml += `<tr>
                <td class="td-bold">${row.Faculty_ID}</td>
                <td>${row.Faculty_Name}</td>
                <td><span class="badge badge-info">${row.Subject}</span></td>
                <td class="td-bold" style="color: #38bdf8;">${row.Sections}</td>
                <td><span class="badge-rank">Rank ${row.Preference_Rank}</span></td>
                <td>${row.Experience_Years} yrs</td>
                <td>${row.Skill_Level}</td>
                <td><span class="badge-score">${row.Score}</span></td>
            </tr>`;
        });
        facHtml += '</tbody></table>';
        facultyTableContainer.innerHTML = facHtml;

        // 3. AI Explanation
        aiExplanationContent.innerHTML = data.ai_explanation;

        // 4. Execution Trace Steps
        let traceHtml = '';
        data.agent_steps.forEach(step => {
            traceHtml += `<div class="trace-step">
                <div class="step-num"><i class="fa-solid fa-check"></i></div>
                <div class="step-info">
                    <span class="step-title">Step ${step.step}: ${step.action}</span>
                    <span class="step-desc">${step.details}</span>
                </div>
            </div>`;
        });
        traceTimeline.innerHTML = traceHtml;
    }

    // Tab Switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));

            btn.classList.add('active');
            const tabId = btn.getAttribute('data-tab');
            document.getElementById(tabId).classList.add('active');
        });
    });

});
