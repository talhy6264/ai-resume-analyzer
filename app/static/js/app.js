// State variables
let currentSelectedResumeId = null;
let currentResumes = [];
let currentJobs = [];
let lastGeneratedReport = null;

document.addEventListener('DOMContentLoaded', () => {
    initApp();
});

async function initApp() {
    setupEventListeners();
    await refreshAllData();
}

function setupEventListeners() {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('fileInput');

    if (dropzone && fileInput) {
        dropzone.addEventListener('click', () => fileInput.click());
        dropzone.addEventListener('dragover', (e) => {
            e.preventDefault();
            dropzone.classList.add('border-brand-500', 'bg-brand-500/10');
        });
        dropzone.addEventListener('dragleave', () => {
            dropzone.classList.remove('border-brand-500', 'bg-brand-500/10');
        });
        dropzone.addEventListener('drop', (e) => {
            e.preventDefault();
            dropzone.classList.remove('border-brand-500', 'bg-brand-500/10');
            if (e.dataTransfer.files.length > 0) {
                handleFileUpload(e.dataTransfer.files[0]);
            }
        });

        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFileUpload(e.target.files[0]);
            }
        });
    }

    const resumeSelect = document.getElementById('resumeSelect');
    if (resumeSelect) {
        resumeSelect.addEventListener('change', (e) => {
            const val = e.target.value;
            if (val) {
                const found = currentResumes.find(r => r.id === parseInt(val));
                if (found) selectResumeCard(found);
            } else {
                clearSelectedResume();
            }
        });
    }
}

async function refreshAllData() {
    await Promise.all([
        loadStats(),
        loadResumes(),
        loadJobs(),
        loadReports()
    ]);
}

// ------------------- Navigation / Tabs -------------------
function switchTab(tabId) {
    document.querySelectorAll('.tab-content').forEach(el => el.classList.add('hidden'));
    document.querySelectorAll('.tab-btn').forEach(el => {
        el.classList.remove('text-brand-400', 'border-b-2', 'border-brand-500', 'active');
        el.classList.add('text-slate-400');
    });

    const targetTab = document.getElementById(tabId);
    const targetBtn = document.getElementById(`tabBtn-${tabId}`);

    if (targetTab) targetTab.classList.remove('hidden');
    if (targetBtn) {
        targetBtn.classList.remove('text-slate-400');
        targetBtn.classList.add('text-brand-400', 'border-b-2', 'border-brand-500', 'active');
    }

    if (window.lucide) lucide.createIcons();
}

// ------------------- Toast Notifications -------------------
function showToast(message, type = 'info') {
    const container = document.getElementById('toastContainer');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast pointer-events-auto flex items-center space-x-2.5 px-4 py-3 rounded-2xl shadow-xl border text-xs font-semibold backdrop-blur-md transition ${
        type === 'success' ? 'bg-emerald-950/90 text-emerald-200 border-emerald-500/40' :
        type === 'error' ? 'bg-rose-950/90 text-rose-200 border-rose-500/40' :
        'bg-slate-800/95 text-slate-100 border-slate-700'
    }`;

    const icon = type === 'success' ? 'check-circle' : type === 'error' ? 'alert-circle' : 'info';
    toast.innerHTML = `<i data-lucide="${icon}" class="w-4 h-4 shrink-0"></i><span>${escapeHtml(message)}</span>`;
    container.appendChild(toast);
    if (window.lucide) lucide.createIcons();

    setTimeout(() => {
        toast.classList.add('toast-fadeout');
        setTimeout(() => toast.remove(), 300);
    }, 3200);
}

// ------------------- API: Stats -------------------
async function loadStats() {
    try {
        const res = await fetch('/api/stats/');
        if (!res.ok) return;
        const data = await res.json();
        animateValue('statTotalResumes', data.total_resumes);
        animateValue('statTotalJobs', data.total_jobs);
        animateValue('statTotalAnalyses', data.total_analyses);
        document.getElementById('statAvgScore').textContent = `${data.average_ats_score}%`;
    } catch (e) {
        console.error('Error loading stats:', e);
    }
}

function animateValue(elementId, targetValue) {
    const el = document.getElementById(elementId);
    if (!el) return;
    el.textContent = targetValue;
}

// ------------------- API: Resumes -------------------
async function loadResumes() {
    try {
        const res = await fetch('/api/resumes/');
        if (!res.ok) return;
        currentResumes = await res.json();

        document.getElementById('resumesCountBadge').textContent = currentResumes.length;

        // Populate dropdown
        const select = document.getElementById('resumeSelect');
        select.innerHTML = '<option value="">-- Select uploaded candidate --</option>';
        currentResumes.forEach(r => {
            const opt = document.createElement('option');
            opt.value = r.id;
            opt.textContent = `${r.candidate_name || 'Candidate'} (${r.filename} - ${r.skills_count} skills)`;
            select.appendChild(opt);
        });

        // Populate table
        const tbody = document.getElementById('resumesTableBody');
        tbody.innerHTML = '';
        if (currentResumes.length === 0) {
            tbody.innerHTML = `<tr><td colspan="6" class="p-6 text-center text-slate-500">No resumes uploaded yet. Upload a resume above or click 'Quick Demo'.</td></tr>`;
            return;
        }

        currentResumes.forEach(r => {
            const tr = document.createElement('tr');
            tr.className = "hover:bg-slate-800/40 transition";
            tr.innerHTML = `
                <td class="p-4 font-bold text-white flex items-center space-x-2">
                    <span class="w-2 h-2 rounded-full bg-brand-400"></span>
                    <span>${escapeHtml(r.candidate_name || 'Unknown Candidate')}</span>
                </td>
                <td class="p-4">
                    <span class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase ${getFileBadgeClass(r.file_type)}">${r.file_type}</span>
                    <span class="ml-1 text-slate-400 text-[11px]">${escapeHtml(r.filename)}</span>
                </td>
                <td class="p-4 text-slate-400 font-mono text-[11px]">${escapeHtml(r.email || 'N/A')}</td>
                <td class="p-4"><span class="px-2.5 py-0.5 rounded-full bg-brand-500/20 text-brand-300 font-bold">${r.skills_count} skills</span></td>
                <td class="p-4 text-slate-400 text-[11px]">${new Date(r.created_at).toLocaleDateString()}</td>
                <td class="p-4 text-right space-x-1.5">
                    <button onclick="previewResume(${r.id})" class="px-2.5 py-1 bg-slate-700 hover:bg-slate-600 text-slate-200 rounded-lg text-[11px] font-semibold transition">View</button>
                    <button onclick="selectAndAnalyzeResume(${r.id})" class="px-2.5 py-1 bg-brand-600 hover:bg-brand-500 text-white rounded-lg text-[11px] font-semibold transition">Match</button>
                    <button onclick="deleteResume(${r.id})" class="px-2.5 py-1 bg-rose-600/20 hover:bg-rose-600/40 text-rose-300 rounded-lg text-[11px] font-semibold transition">Delete</button>
                </td>
            `;
            tbody.appendChild(tr);
        });

        if (window.lucide) lucide.createIcons();
    } catch (e) {
        console.error('Error loading resumes:', e);
    }
}

async function handleFileUpload(file) {
    const formData = new FormData();
    formData.append('file', file);

    const dropzone = document.getElementById('dropzone');
    dropzone.innerHTML = `<div class="py-4 flex flex-col items-center"><div class="animate-spin rounded-full h-8 w-8 border-b-2 border-brand-500 mb-2"></div><p class="text-xs text-brand-300 font-medium">Extracting skills & parsing ${file.name}...</p></div>`;

    try {
        const res = await fetch('/api/resumes/upload', {
            method: 'POST',
            body: formData
        });

        if (!res.ok) {
            const err = await res.json();
            showToast(`Upload failed: ${err.detail || 'Error'}`, 'error');
            resetDropzone();
            return;
        }

        const data = await res.json();
        showToast(`Parsed ${data.candidate_name || data.filename} successfully!`, 'success');
        await refreshAllData();
        selectResumeCard(data);
        resetDropzone();
    } catch (e) {
        showToast('Upload failed: ' + e.message, 'error');
        resetDropzone();
    }
}

function resetDropzone() {
    const dropzone = document.getElementById('dropzone');
    dropzone.innerHTML = `
        <input type="file" id="fileInput" class="hidden" accept=".pdf,.docx,.txt">
        <div class="w-12 h-12 rounded-2xl bg-slate-800 group-hover:bg-brand-600/20 text-slate-400 group-hover:text-brand-400 mx-auto flex items-center justify-center transition shadow-sm">
            <i data-lucide="upload-cloud" class="w-6 h-6"></i>
        </div>
        <p class="mt-3 text-sm font-bold text-slate-200">Drop your resume here, or <span class="text-brand-400 underline">browse</span></p>
        <p class="text-xs text-slate-500 mt-1">Automatic contact, sections & skills extraction</p>
    `;
    setupEventListeners();
    if (window.lucide) lucide.createIcons();
}

function selectResumeCard(r) {
    currentSelectedResumeId = r.id;
    const card = document.getElementById('selectedResumeCard');
    document.getElementById('selectedCandidateName').textContent = r.candidate_name || r.filename;
    document.getElementById('selectedCandidateDetails').textContent = `${r.email || 'No email detected'} • ${(r.skills || []).length || r.skills_count || 0} skills detected`;
    card.classList.remove('hidden');

    const select = document.getElementById('resumeSelect');
    if (select) select.value = r.id;
}

function clearSelectedResume() {
    currentSelectedResumeId = null;
    document.getElementById('selectedResumeCard').classList.add('hidden');
    const select = document.getElementById('resumeSelect');
    if (select) select.value = "";
}

function selectAndAnalyzeResume(id) {
    const found = currentResumes.find(r => r.id === id);
    if (found) {
        selectResumeCard(found);
        switchTab('analyzerTab');
        showToast(`Selected ${found.candidate_name || 'candidate'} for matching.`, 'info');
    }
}

async function previewResume(id) {
    try {
        const res = await fetch(`/api/resumes/${id}`);
        if (!res.ok) return;
        const data = await res.json();

        document.getElementById('modalCandidateName').textContent = data.candidate_name || data.filename;
        document.getElementById('modalCandidateMeta').textContent = `${data.email || 'No email'} | ${data.phone || 'No phone'} | Format: ${data.file_type.toUpperCase()}`;

        const skillsBox = document.getElementById('modalCandidateSkills');
        skillsBox.innerHTML = '';
        (data.skills || []).forEach(s => {
            const span = document.createElement('span');
            span.className = "px-2.5 py-1 rounded-lg bg-brand-500/10 border border-brand-500/20 text-brand-300 text-[11px] font-semibold";
            span.textContent = s;
            skillsBox.appendChild(span);
        });

        document.getElementById('modalCandidateRawText').textContent = data.raw_text || 'No raw text available.';
        document.getElementById('resumePreviewModal').classList.remove('hidden');
    } catch (e) {
        showToast('Could not load resume preview.', 'error');
    }
}

function previewCurrentResume() {
    if (currentSelectedResumeId) {
        previewResume(currentSelectedResumeId);
    }
}

function closeResumePreviewModal() {
    document.getElementById('resumePreviewModal').classList.add('hidden');
}

async function deleteResume(id) {
    if (!confirm('Are you sure you want to delete this candidate profile?')) return;
    try {
        const res = await fetch(`/api/resumes/${id}`, { method: 'DELETE' });
        if (res.ok) {
            showToast('Candidate profile deleted.', 'info');
            if (currentSelectedResumeId === id) clearSelectedResume();
            await refreshAllData();
        }
    } catch (e) {
        showToast('Delete failed: ' + e.message, 'error');
    }
}

// ------------------- API: Jobs -------------------
async function loadJobs() {
    try {
        const res = await fetch('/api/jobs/');
        if (!res.ok) return;
        currentJobs = await res.json();

        document.getElementById('jobsCountBadge').textContent = currentJobs.length;

        // Populate dropdown
        const select = document.getElementById('jobSelect');
        select.innerHTML = '<option value="">-- Custom Job Description (Write below) --</option>';
        currentJobs.forEach(j => {
            const opt = document.createElement('option');
            opt.value = j.id;
            opt.textContent = `${j.title} (${j.company || 'Company'}) - ${j.experience_level || 'Mid'}`;
            select.appendChild(opt);
        });

        // Populate grid
        const grid = document.getElementById('jobsGrid');
        grid.innerHTML = '';
        if (currentJobs.length === 0) {
            grid.innerHTML = `<div class="col-span-3 p-8 text-center bg-slate-800/40 rounded-2xl text-slate-500">No job openings created yet. Click 'Add Job Opening' to create one.</div>`;
            return;
        }

        currentJobs.forEach(j => {
            const div = document.createElement('div');
            div.className = "bg-slate-800/40 border border-slate-800 rounded-2xl p-5 space-y-4 hover:border-slate-700 transition flex flex-col justify-between shadow-sm";
            const skillsHtml = (j.required_skills || []).slice(0, 5).map(s => `<span class="px-2 py-0.5 rounded text-[10px] font-semibold bg-accent-500/10 text-accent-300 border border-accent-500/20">${escapeHtml(s)}</span>`).join('');
            
            div.innerHTML = `
                <div class="space-y-2">
                    <div class="flex justify-between items-start">
                        <span class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold bg-slate-700 text-slate-300 uppercase">${escapeHtml(j.experience_level || 'Mid')}</span>
                        <button onclick="deleteJob(${j.id})" class="text-slate-500 hover:text-rose-400 text-lg leading-none p-1 transition">&times;</button>
                    </div>
                    <h3 class="font-bold text-white text-base">${escapeHtml(j.title)}</h3>
                    <p class="text-xs text-slate-400 font-medium">${escapeHtml(j.company || 'TechCorp')} &bull; ${new Date(j.created_at).toLocaleDateString()}</p>
                    <p class="text-xs text-slate-300 line-clamp-3 leading-relaxed">${escapeHtml(j.description)}</p>
                    <div class="flex flex-wrap gap-1.5 pt-2">
                        ${skillsHtml}
                        ${(j.required_skills || []).length > 5 ? `<span class="text-[10px] text-slate-500 font-semibold">+${(j.required_skills || []).length - 5} more</span>` : ''}
                    </div>
                </div>
                <div class="pt-3 border-t border-slate-800">
                    <button onclick="selectJobForMatch(${j.id})" class="w-full py-2 bg-accent-600/20 hover:bg-accent-600 text-accent-300 hover:text-white rounded-xl text-xs font-bold transition">Select for ATS Match</button>
                </div>
            `;
            grid.appendChild(div);
        });

        if (window.lucide) lucide.createIcons();
    } catch (e) {
        console.error('Error loading jobs:', e);
    }
}

function handleJobSelectChange() {
    const val = document.getElementById('jobSelect').value;
    if (val) {
        const found = currentJobs.find(j => j.id === parseInt(val));
        if (found) {
            document.getElementById('customJobTitle').value = found.title;
            document.getElementById('customJobText').value = found.description;
        }
    } else {
        document.getElementById('customJobTitle').value = '';
        document.getElementById('customJobText').value = '';
    }
}

function selectJobForMatch(id) {
    const select = document.getElementById('jobSelect');
    if (select) select.value = id;
    handleJobSelectChange();
    switchTab('analyzerTab');
    showToast('Job opening loaded into Matcher.', 'info');
}

function openCreateJobModal() {
    document.getElementById('jobModal').classList.remove('hidden');
}

function closeCreateJobModal() {
    document.getElementById('jobModal').classList.add('hidden');
}

async function submitNewJob() {
    const title = document.getElementById('modalJobTitle').value.trim();
    const company = document.getElementById('modalJobCompany').value.trim();
    const level = document.getElementById('modalJobLevel').value;
    const desc = document.getElementById('modalJobDesc').value.trim();

    if (!title || !desc) {
        showToast('Please provide at least a Job Title and Description.', 'error');
        return;
    }

    try {
        const res = await fetch('/api/jobs/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                title: title,
                company: company || 'Company',
                experience_level: level,
                description: desc
            })
        });

        if (res.ok) {
            closeCreateJobModal();
            document.getElementById('modalJobTitle').value = '';
            document.getElementById('modalJobCompany').value = '';
            document.getElementById('modalJobDesc').value = '';
            showToast('Job opening created successfully!', 'success');
            await refreshAllData();
        } else {
            const err = await res.json();
            showToast('Failed: ' + (err.detail || 'Could not create job.'), 'error');
        }
    } catch (e) {
        showToast('Error creating job: ' + e.message, 'error');
    }
}

async function deleteJob(id) {
    if (!confirm('Are you sure you want to delete this job opening?')) return;
    try {
        const res = await fetch(`/api/jobs/${id}`, { method: 'DELETE' });
        if (res.ok) {
            showToast('Job opening deleted.', 'info');
            await refreshAllData();
        }
    } catch (e) {
        showToast('Delete job failed: ' + e.message, 'error');
    }
}

function loadSampleJob() {
    document.getElementById('customJobTitle').value = 'Senior Full-Stack Python & FastAPI Engineer';
    document.getElementById('customJobText').value = `We are seeking an experienced Senior Software Engineer to build scalable backend microservices and modern web applications.
Required Technical Skills:
- 4+ years of Python engineering with FastAPI, Flask, or Django
- Strong experience designing REST APIs and GraphQL microservices
- Proficiency in PostgreSQL, Redis, and SQLAlchemy ORM
- Cloud & DevOps experience with Docker, Kubernetes, AWS or Google Cloud (GCP)
- Modern frontend experience with React, TypeScript, and Tailwind CSS
- Automated testing with Pytest, CI/CD pipelines (GitHub Actions)
- Excellent problem-solving, system design, and communication skills.`;
    showToast('Loaded sample job description.', 'info');
}

// ------------------- Quick Scenarios -------------------
function loadScenario(type) {
    if (type === 'swe') {
        const foundSwe = currentResumes.find(r => (r.candidate_name || '').toLowerCase().includes('alex') || (r.filename || '').toLowerCase().includes('software'));
        if (foundSwe) selectResumeCard(foundSwe);
        loadSampleJob();
    } else if (type === 'ds') {
        const foundDs = currentResumes.find(r => (r.candidate_name || '').toLowerCase().includes('samantha') || (r.filename || '').toLowerCase().includes('scientist'));
        if (foundDs) selectResumeCard(foundDs);
        document.getElementById('customJobTitle').value = 'Lead Machine Learning & NLP Engineer';
        document.getElementById('customJobText').value = `We are hiring a Lead Machine Learning Engineer to scale our generative AI and NLP intelligence platforms.
Requirements:
- Strong programming skills in Python, SQL, and PyTorch
- Experience building production Machine Learning, Deep Learning, and Large Language Models (LLM) pipelines
- Knowledge of Data Engineering with Pandas, NumPy, and BigQuery
- Experience deploying ML inference microservices with FastAPI and Docker on Google Cloud (GCP)
- Strong background in Natural Language Processing (NLP), Scikit-Learn, and MLOps.`;
    }
    showToast(`Scenario loaded: ${type.toUpperCase()}`, 'info');
}

function triggerQuickDemo() {
    switchTab('analyzerTab');
    loadScenario('swe');
    setTimeout(() => {
        runAnalysis();
    }, 400);
}

// ------------------- API: Reports & History -------------------
async function loadReports() {
    try {
        const res = await fetch('/api/reports/');
        if (!res.ok) return;
        const reports = await res.json();

        const tbody = document.getElementById('reportsTableBody');
        tbody.innerHTML = '';
        if (reports.length === 0) {
            tbody.innerHTML = `<tr><td colspan="7" class="p-6 text-center text-slate-500">No match reports generated yet. Run your first analysis in the AI Analyzer tab.</td></tr>`;
            return;
        }

        reports.forEach(rep => {
            const tr = document.createElement('tr');
            tr.className = "hover:bg-slate-800/40 transition";
            tr.innerHTML = `
                <td class="p-4 font-bold text-white">${escapeHtml(rep.candidate_name || 'Candidate')}</td>
                <td class="p-4 text-accent-400 font-medium">${escapeHtml(rep.job_title || 'Position')}</td>
                <td class="p-4 font-extrabold ${getScoreColor(rep.overall_score)}">${rep.overall_score}%</td>
                <td class="p-4 text-brand-300 font-semibold">${rep.skills_match_score}%</td>
                <td class="p-4"><span class="px-2.5 py-0.5 rounded-full text-[10px] font-extrabold uppercase ${rep.analysis_mode === 'gemini_ai' ? 'bg-purple-500/20 text-purple-300 border border-purple-500/30' : 'bg-slate-700 text-slate-300'}">${rep.analysis_mode}</span></td>
                <td class="p-4 text-slate-400 text-[11px]">${new Date(rep.created_at).toLocaleDateString()}</td>
                <td class="p-4 text-right space-x-1.5">
                    <button onclick="viewReportDetails(${rep.id})" class="px-2.5 py-1 bg-brand-600 hover:bg-brand-500 text-white rounded-lg text-[11px] font-semibold transition">View</button>
                    <button onclick="deleteReport(${rep.id})" class="px-2.5 py-1 bg-rose-600/20 hover:bg-rose-600/40 text-rose-300 rounded-lg text-[11px] font-semibold transition">Delete</button>
                </td>
            `;
            tbody.appendChild(tr);
        });

        if (window.lucide) lucide.createIcons();
    } catch (e) {
        console.error('Error loading reports:', e);
    }
}

async function viewReportDetails(id) {
    try {
        const res = await fetch(`/api/reports/${id}`);
        if (!res.ok) return;
        const report = await res.json();
        renderAnalysisResults(report);
        switchTab('analyzerTab');
        document.getElementById('resultsContainer').scrollIntoView({ behavior: 'smooth' });
        showToast(`Loaded report for ${report.candidate_name || 'candidate'}`, 'info');
    } catch (e) {
        showToast('Failed to view report.', 'error');
    }
}

async function deleteReport(id) {
    if (!confirm('Are you sure you want to delete this report?')) return;
    try {
        const res = await fetch(`/api/reports/${id}`, { method: 'DELETE' });
        if (res.ok) {
            showToast('Report deleted.', 'info');
            await refreshAllData();
        }
    } catch (e) {
        showToast('Delete report failed: ' + e.message, 'error');
    }
}

// ------------------- Core: Run Analysis -------------------
async function runAnalysis() {
    const jobSelect = document.getElementById('jobSelect');
    const selectedJobId = jobSelect.value ? parseInt(jobSelect.value) : null;
    const customJobTitle = document.getElementById('customJobTitle').value.trim();
    const customJobText = document.getElementById('customJobText').value.trim();

    if (!currentSelectedResumeId) {
        showToast('Please upload or select a Resume candidate first (Step 1).', 'error');
        return;
    }

    if (!selectedJobId && !customJobText) {
        showToast('Please select a Job Opening or paste a Job Description (Step 2).', 'error');
        return;
    }

    const btn = document.getElementById('btnRunAnalysis');
    const originalContent = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = `<div class="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div> Evaluating ATS Match & Scoring...`;

    try {
        const payload = {
            resume_id: currentSelectedResumeId,
            job_id: selectedJobId,
            custom_job_text: customJobText || null,
            custom_job_title: customJobTitle || null
        };

        const res = await fetch('/api/analyze/', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        if (!res.ok) {
            const err = await res.json();
            showToast('Analysis Error: ' + (err.detail || 'Could not complete analysis.'), 'error');
            return;
        }

        const report = await res.json();
        lastGeneratedReport = report;
        renderAnalysisResults(report);
        await refreshAllData();

        showToast(`Analysis complete: ${Math.round(report.overall_score)}% match!`, 'success');
        document.getElementById('resultsContainer').scrollIntoView({ behavior: 'smooth' });
    } catch (e) {
        showToast('Analysis request failed: ' + e.message, 'error');
    } finally {
        btn.disabled = false;
        btn.innerHTML = originalContent;
        if (window.lucide) lucide.createIcons();
    }
}

function renderAnalysisResults(report) {
    lastGeneratedReport = report;
    const container = document.getElementById('resultsContainer');
    container.classList.remove('hidden');

    // Candidate and Job
    document.getElementById('resultCandidateName').textContent = report.candidate_name || 'Candidate Evaluation';
    document.getElementById('resultJobTitle').textContent = report.job_title || 'Target Position';
    document.getElementById('resultAnalysisMode').textContent = report.analysis_mode === 'gemini_ai' ? '✨ Gemini AI Enhanced' : 'ATS Hybrid Engine';
    document.getElementById('resultDate').textContent = report.created_at ? new Date(report.created_at).toLocaleString() : 'Just now';

    // Score Circle Animation & Grade
    const score = Math.round(report.overall_score);
    document.getElementById('overallScoreText').textContent = `${score}%`;
    const circle = document.getElementById('scoreCircle');
    circle.setAttribute('stroke-dasharray', `${score}, 100`);

    const gradeBadge = document.getElementById('resultGradeBadge');
    if (score >= 85) {
        circle.setAttribute('class', 'text-emerald-500 transition-all duration-1000 ease-out');
        gradeBadge.textContent = '🌟 A+ Prime Candidate';
        gradeBadge.className = 'px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-500/30';
    } else if (score >= 70) {
        circle.setAttribute('class', 'text-brand-400 transition-all duration-1000 ease-out');
        gradeBadge.textContent = '👍 B Strong Potential';
        gradeBadge.className = 'px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-brand-500/20 text-brand-300 border border-brand-500/30';
    } else if (score >= 50) {
        circle.setAttribute('class', 'text-amber-500 transition-all duration-1000 ease-out');
        gradeBadge.textContent = '⚠️ C Moderate Match';
        gradeBadge.className = 'px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-amber-500/20 text-amber-300 border border-amber-500/30';
    } else {
        circle.setAttribute('class', 'text-rose-500 transition-all duration-1000 ease-out');
        gradeBadge.textContent = '❌ Needs Revision';
        gradeBadge.className = 'px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-rose-500/20 text-rose-300 border border-rose-500/30';
    }

    // Category Scores
    document.getElementById('catSkillsScore').textContent = `${report.skills_match_score}%`;
    document.getElementById('barSkills').style.width = `${report.skills_match_score}%`;

    document.getElementById('catExpScore').textContent = `${report.experience_score}%`;
    document.getElementById('barExp').style.width = `${report.experience_score}%`;

    document.getElementById('catFormatScore').textContent = `${report.formatting_score}%`;
    document.getElementById('barFormat').style.width = `${report.formatting_score}%`;

    document.getElementById('catVerbScore').textContent = `${report.action_verb_score}%`;
    document.getElementById('barVerb').style.width = `${report.action_verb_score}%`;

    // AI Summary
    document.getElementById('aiSummaryContent').innerHTML = renderMarkdown(report.ai_summary || 'Analysis complete.');

    // Skills Matrix
    const matchingList = document.getElementById('matchingSkillsList');
    matchingList.innerHTML = '';
    document.getElementById('countMatchingSkills').textContent = (report.matching_skills || []).length;
    if ((report.matching_skills || []).length === 0) {
        matchingList.innerHTML = `<span class="text-xs text-slate-500 italic">No direct required skill matches found.</span>`;
    } else {
        report.matching_skills.forEach(s => {
            const span = document.createElement('span');
            span.className = "px-3 py-1 bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 rounded-xl text-xs font-bold flex items-center space-x-1 shadow-sm";
            span.innerHTML = `<span>✓</span><span>${escapeHtml(s)}</span>`;
            matchingList.appendChild(span);
        });
    }

    const missingList = document.getElementById('missingSkillsList');
    missingList.innerHTML = '';
    document.getElementById('countMissingSkills').textContent = (report.missing_skills || []).length;
    if ((report.missing_skills || []).length === 0) {
        missingList.innerHTML = `<span class="text-xs text-emerald-400 italic font-semibold">Excellent! No missing core requirements detected.</span>`;
    } else {
        report.missing_skills.forEach(s => {
            const span = document.createElement('span');
            span.className = "px-3 py-1 bg-rose-500/10 border border-rose-500/30 text-rose-300 rounded-xl text-xs font-bold flex items-center space-x-1 shadow-sm";
            span.innerHTML = `<span>+</span><span>${escapeHtml(s)}</span>`;
            missingList.appendChild(span);
        });
    }

    // Strengths
    const strList = document.getElementById('strengthsList');
    strList.innerHTML = '';
    (report.strengths || []).forEach(st => {
        const li = document.createElement('li');
        li.className = "flex items-start space-x-2";
        li.innerHTML = `<span class="text-emerald-400 mt-0.5 font-bold">&bull;</span><span>${escapeHtml(st)}</span>`;
        strList.appendChild(li);
    });

    // Suggestions
    const sugList = document.getElementById('suggestionsList');
    sugList.innerHTML = '';
    (report.suggestions || []).forEach(sg => {
        const li = document.createElement('li');
        li.className = "flex items-start space-x-2";
        li.innerHTML = `<span class="text-amber-400 mt-0.5 font-bold">&bull;</span><span>${escapeHtml(sg)}</span>`;
        sugList.appendChild(li);
    });

    // Bullet Rewrites
    const rewritesContainer = document.getElementById('bulletImprovementsList');
    rewritesContainer.innerHTML = '';
    if ((report.bullet_improvements || []).length === 0) {
        rewritesContainer.innerHTML = `<p class="text-xs text-slate-500">No bullet point rewrites necessary.</p>`;
    } else {
        report.bullet_improvements.forEach(b => {
            const card = document.createElement('div');
            card.className = "bg-slate-900/90 border border-slate-700 rounded-2xl p-4 space-y-3 shadow-sm";
            card.innerHTML = `
                <div class="space-y-1">
                    <span class="text-[10px] font-extrabold text-rose-400 uppercase tracking-wider">Before (Passive Phrase)</span>
                    <p class="text-xs text-slate-400 line-through">${escapeHtml(b.original)}</p>
                </div>
                <div class="space-y-1">
                    <div class="flex items-center justify-between">
                        <span class="text-[10px] font-extrabold text-emerald-400 uppercase tracking-wider">After (High-Impact XYZ Formula)</span>
                        <button onclick="copyText('${escapeJsString(b.improved)}')" class="text-[11px] text-brand-400 hover:text-brand-300 font-semibold flex items-center space-x-1">
                            <i data-lucide="copy" class="w-3 h-3"></i>
                            <span>Copy Bullet</span>
                        </button>
                    </div>
                    <p class="text-xs font-semibold text-emerald-200 bg-emerald-950/20 p-2 rounded-xl border border-emerald-500/20">${escapeHtml(b.improved)}</p>
                </div>
                <div class="text-[11px] text-brand-300/90 pt-1 border-t border-slate-800">
                    <span class="font-bold">ATS Recruiter Rationale:</span> ${escapeHtml(b.impact_reason)}
                </div>
            `;
            rewritesContainer.appendChild(card);
        });
    }

    if (window.lucide) lucide.createIcons();
}

// ------------------- Export & Copy -------------------
function copyAiSummary() {
    if (!lastGeneratedReport || !lastGeneratedReport.ai_summary) {
        showToast('No feedback available to copy.', 'error');
        return;
    }
    navigator.clipboard.writeText(lastGeneratedReport.ai_summary);
    showToast('Executive AI feedback copied to clipboard!', 'success');
}

function copyText(text) {
    navigator.clipboard.writeText(text);
    showToast('Copied to clipboard!', 'success');
}

function downloadReportMarkdown() {
    if (!lastGeneratedReport) {
        showToast('Please run or select an analysis first.', 'error');
        return;
    }

    const r = lastGeneratedReport;
    const md = `# ATS Match & Candidate Evaluation Report
**Candidate:** ${r.candidate_name || 'Candidate'}
**Target Role:** ${r.job_title || 'Target Role'}
**Overall ATS Score:** ${r.overall_score}%
**Date:** ${new Date().toLocaleDateString()}

---

## 📊 Score Breakdown
- **Hard Skills Match:** ${r.skills_match_score}%
- **Experience Alignment:** ${r.experience_score}%
- **ATS Formatting & Structure:** ${r.formatting_score}%
- **Action Verbs & Impact:** ${r.action_verb_score}%

---

## 🧠 Executive AI Critique
${r.ai_summary || 'N/A'}

---

## 🎯 Verified Matching Skills (${(r.matching_skills || []).length})
${(r.matching_skills || []).map(s => `- ${s}`).join('\n') || 'None'}

## ⚠️ Missing Skills & Keyword Gaps (${(r.missing_skills || []).length})
${(r.missing_skills || []).map(s => `- ${s}`).join('\n') || 'None'}

---

## 🚀 Key Recommendations
${(r.suggestions || []).map(s => `- ${s}`).join('\n') || 'None'}
`;

    const blob = new Blob([md], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ATS_Report_${(r.candidate_name || 'Candidate').replace(/\s+/g, '_')}.md`;
    a.click();
    URL.revokeObjectURL(url);
    showToast('Report downloaded as Markdown.', 'success');
}

// ------------------- Utility Helpers -------------------
function escapeHtml(str) {
    if (!str) return '';
    return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function escapeJsString(str) {
    if (!str) return '';
    return String(str).replace(/\\/g, '\\\\').replace(/'/g, "\\'").replace(/"/g, '\\"').replace(/\n/g, '\\n');
}

function renderMarkdown(md) {
    if (!md) return '';
    let html = escapeHtml(md);
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong class="font-bold text-white">$1</strong>');
    return html;
}

function getFileBadgeClass(ext) {
    switch (ext) {
        case 'pdf': return 'bg-rose-500/20 text-rose-300 border border-rose-500/30';
        case 'docx': return 'bg-blue-500/20 text-blue-300 border border-blue-500/30';
        default: return 'bg-slate-700 text-slate-300 border border-slate-600';
    }
}

function getScoreColor(score) {
    if (score >= 80) return 'text-emerald-400';
    if (score >= 60) return 'text-brand-300';
    return 'text-rose-400';
}
