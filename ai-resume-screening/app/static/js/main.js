
// Main JavaScript file for AI Resume Screening System

class ResumeScreeningApp {
    constructor() {
        this.apiBase = '/api';
        this.currentSection = 'dashboard';
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadDashboardData();
    }

    setupEventListeners() {
        // File upload listeners
        const uploadArea = document.getElementById('uploadArea');
        const fileInput = document.getElementById('resumeFile');

        if (uploadArea && fileInput) {
            uploadArea.addEventListener('click', () => fileInput.click());
            uploadArea.addEventListener('dragover', this.handleDragOver.bind(this));
            uploadArea.addEventListener('dragleave', this.handleDragLeave.bind(this));
            uploadArea.addEventListener('drop', this.handleFileDrop.bind(this));
            fileInput.addEventListener('change', this.handleFileSelect.bind(this));
        }

        // Form listeners
        const scheduleForm = document.getElementById('scheduleInterviewForm');
        if (scheduleForm) {
            scheduleForm.addEventListener('submit', this.handleScheduleInterview.bind(this));
        }

        // Job analysis listener
        const jobSelect = document.getElementById('biasAnalysisJobId');
        if (jobSelect) {
            jobSelect.addEventListener('change', this.handleJobAnalysisChange.bind(this));
        }
    }

    // Navigation
    showSection(sectionId) {
        // Hide all sections
        document.querySelectorAll('.section').forEach(section => {
            section.style.display = 'none';
        });

        // Show selected section
        const targetSection = document.getElementById(sectionId);
        if (targetSection) {
            targetSection.style.display = 'block';
        }

        // Update navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
            link.classList.add('text-light');
        });

        const activeLink = document.querySelector(`[href="#${sectionId}"]`);
        if (activeLink) {
            activeLink.classList.add('active');
            activeLink.classList.remove('text-light');
        }

        this.currentSection = sectionId;

        // Load section data
        this.loadSectionData(sectionId);
    }

    loadSectionData(sectionId) {
        switch (sectionId) {
            case 'dashboard':
                this.loadDashboardData();
                break;
            case 'candidates':
                this.loadCandidates();
                break;
            case 'jobs':
                this.loadJobs();
                break;
            case 'interviews':
                this.loadInterviews();
                break;
            case 'bias-monitoring':
                this.loadBiasMonitoring();
                break;
            case 'analytics':
                this.loadAnalytics();
                break;
        }
    }

    // Dashboard functionality
    async loadDashboardData() {
        try {
            const response = await fetch(`${this.apiBase}/analytics/dashboard`);
            const data = await response.json();

            if (response.ok) {
                this.updateDashboardStats(data);
            } else {
                console.error('Failed to load dashboard data:', data.error);
            }
        } catch (error) {
            console.error('Error loading dashboard:', error);
            this.showError('Failed to load dashboard data');
        }
    }

    updateDashboardStats(data) {
        document.getElementById('total-candidates').textContent = data.total_candidates || 0;
        document.getElementById('active-jobs').textContent = data.active_jobs || 0;
        document.getElementById('scheduled-interviews').textContent = data.scheduled_interviews || 0;
        document.getElementById('bias-violations').textContent = data.recent_bias_violations || 0;

        // Update bias card styling
        const biasCard = document.getElementById('bias-card');
        const biasViolations = data.recent_bias_violations || 0;

        if (biasViolations === 0) {
            biasCard.className = 'card bias-ok';
        } else {
            biasCard.className = 'card bias-warning';
        }
    }

    refreshDashboard() {
        this.loadDashboardData();
        this.showSuccess('Dashboard refreshed');
    }

    // File upload functionality
    handleDragOver(e) {
        e.preventDefault();
        e.currentTarget.classList.add('dragover');
    }

    handleDragLeave(e) {
        e.preventDefault();
        e.currentTarget.classList.remove('dragover');
    }

    handleFileDrop(e) {
        e.preventDefault();
        e.currentTarget.classList.remove('dragover');

        const files = e.dataTransfer.files;
        this.processFiles(files);
    }

    handleFileSelect(e) {
        const files = e.target.files;
        this.processFiles(files);
    }

    async processFiles(files) {
        for (let file of files) {
            if (this.validateFile(file)) {
                await this.uploadResume(file);
            }
        }
    }

    validateFile(file) {
        const allowedTypes = ['application/pdf', 'application/msword', 
                             'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                             'text/plain'];

        if (!allowedTypes.includes(file.type)) {
            this.showError(`File type not supported: ${file.name}`);
            return false;
        }

        if (file.size > 16 * 1024 * 1024) { // 16MB
            this.showError(`File too large: ${file.name}`);
            return false;
        }

        return true;
    }

    async uploadResume(file) {
        // For demo purposes, create a candidate first
        const candidateData = {
            name: file.name.split('.')[0], // Use filename as temporary name
            email: `${file.name.split('.')[0]}@temp.com`
        };

        try {
            // Create candidate
            const candidateResponse = await fetch(`${this.apiBase}/candidates`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(candidateData)
            });

            const candidateResult = await candidateResponse.json();

            if (!candidateResponse.ok) {
                throw new Error(candidateResult.error);
            }

            // Upload resume
            const formData = new FormData();
            formData.append('file', file);
            formData.append('candidate_id', candidateResult.candidate_id);

            this.showUploadProgress(true);

            const uploadResponse = await fetch(`${this.apiBase}/resumes/upload`, {
                method: 'POST',
                body: formData
            });

            const uploadResult = await uploadResponse.json();

            if (uploadResponse.ok) {
                this.showSuccess(`Resume uploaded successfully: ${file.name}`);
                this.addRecentActivity(`Resume uploaded: ${file.name}`, 'success');
                this.loadDashboardData(); // Refresh stats
            } else {
                throw new Error(uploadResult.error);
            }

        } catch (error) {
            console.error('Upload error:', error);
            this.showError(`Upload failed: ${error.message}`);
        } finally {
            this.showUploadProgress(false);
        }
    }

    showUploadProgress(show) {
        const progressDiv = document.getElementById('uploadProgress');
        if (progressDiv) {
            progressDiv.style.display = show ? 'block' : 'none';
            if (show) {
                // Simulate progress
                const progressBar = progressDiv.querySelector('.progress-bar');
                let width = 0;
                const interval = setInterval(() => {
                    width += 10;
                    progressBar.style.width = width + '%';
                    if (width >= 100) {
                        clearInterval(interval);
                        setTimeout(() => {
                            progressDiv.style.display = 'none';
                            progressBar.style.width = '0%';
                        }, 1000);
                    }
                }, 200);
            }
        }
    }

    // Candidates functionality
    async loadCandidates() {
        try {
            const response = await fetch(`${this.apiBase}/candidates`);
            const data = await response.json();

            if (response.ok) {
                this.displayCandidates(data.candidates);
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Error loading candidates:', error);
            this.showError('Failed to load candidates');
        }
    }

    displayCandidates(candidates) {
        const tbody = document.getElementById('candidatesTableBody');
        if (!tbody) return;

        if (candidates.length === 0) {
            tbody.innerHTML = '<tr><td colspan="6" class="text-center text-muted">No candidates found</td></tr>';
            return;
        }

        tbody.innerHTML = candidates.map(candidate => `
            <tr>
                <td>${candidate.name || 'N/A'}</td>
                <td>${candidate.email}</td>
                <td>${candidate.total_experience || 0} years</td>
                <td>
                    <span class="badge bg-${candidate.status === 'active' ? 'success' : 'secondary'}">
                        ${candidate.status || 'unknown'}
                    </span>
                </td>
                <td>${this.formatDate(candidate.created_at)}</td>
                <td>
                    <button class="btn btn-sm btn-outline-primary" onclick="app.viewCandidate('${candidate.id}')">
                        <i class="fas fa-eye"></i>
                    </button>
                    <button class="btn btn-sm btn-outline-info" onclick="app.rankCandidate('${candidate.id}')">
                        <i class="fas fa-chart-line"></i>
                    </button>
                </td>
            </tr>
        `).join('');
    }

    // Jobs functionality
    async loadJobs() {
        try {
            const response = await fetch(`${this.apiBase}/jobs`);
            const data = await response.json();

            if (response.ok) {
                this.displayJobs(data.jobs);
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Error loading jobs:', error);
            this.showError('Failed to load jobs');
        }
    }

    displayJobs(jobs) {
        const grid = document.getElementById('jobsGrid');
        if (!grid) return;

        if (jobs.length === 0) {
            grid.innerHTML = '<div class="col-12 text-center text-muted">No jobs found</div>';
            return;
        }

        grid.innerHTML = jobs.map(job => `
            <div class="col-md-6 col-lg-4 mb-4">
                <div class="card h-100">
                    <div class="card-header">
                        <h6 class="card-title mb-0">${job.title}</h6>
                        <small class="text-muted">${job.company}</small>
                    </div>
                    <div class="card-body">
                        <p class="card-text text-muted small">${this.truncateText(job.description, 100)}</p>
                        <div class="mb-2">
                            <small class="text-muted">
                                <i class="fas fa-map-marker-alt"></i> ${job.location || 'Not specified'}
                            </small>
                        </div>
                        <div class="mb-2">
                            <small class="text-muted">
                                <i class="fas fa-clock"></i> ${job.experience_level || 'Any level'}
                            </small>
                        </div>
                    </div>
                    <div class="card-footer">
                        <div class="btn-group w-100">
                            <button class="btn btn-outline-primary btn-sm" onclick="app.viewJob('${job.id}')">
                                View
                            </button>
                            <button class="btn btn-primary btn-sm" onclick="app.rankCandidatesForJob('${job.id}')">
                                Rank Candidates
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `).join('');
    }

    async rankCandidatesForJob(jobId) {
        try {
            this.showLoading('Ranking candidates...');

            const response = await fetch(`${this.apiBase}/jobs/${jobId}/rank-candidates`, {
                method: 'POST'
            });

            const data = await response.json();

            if (response.ok) {
                this.showSuccess(`Ranked ${data.total_candidates} candidates for job`);
                this.displayRankingResults(data);
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Error ranking candidates:', error);
            this.showError('Failed to rank candidates');
        } finally {
            this.hideLoading();
        }
    }

    displayRankingResults(data) {
        // Create modal to display ranking results
        const modal = this.createModal('Candidate Rankings', this.generateRankingHTML(data.rankings));
        modal.show();
    }

    generateRankingHTML(rankings) {
        if (!rankings || rankings.length === 0) {
            return '<p class="text-muted">No rankings available</p>';
        }

        return `
            <div class="ranking-results">
                ${rankings.map((ranking, index) => `
                    <div class="ranking-item p-3 mb-3 border rounded">
                        <div class="d-flex justify-content-between align-items-center mb-2">
                            <h6 class="mb-0">Rank #${ranking.rank_position}</h6>
                            <span class="badge bg-primary">${(ranking.overall_score * 100).toFixed(1)}%</span>
                        </div>
                        <div class="mb-2">
                            <strong>Candidate ID:</strong> ${ranking.candidate_id}
                        </div>
                        <div class="row">
                            <div class="col-6">
                                <small class="text-muted">Skills Match:</small>
                                <div class="score-bar">
                                    <div class="score-fill bg-success" style="width: ${ranking.skill_match_score * 100}%"></div>
                                </div>
                            </div>
                            <div class="col-6">
                                <small class="text-muted">Experience:</small>
                                <div class="score-bar">
                                    <div class="score-fill bg-info" style="width: ${ranking.experience_score * 100}%"></div>
                                </div>
                            </div>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    }

    // Interview functionality
    async loadInterviews() {
        try {
            const response = await fetch(`${this.apiBase}/interviews`);
            const data = await response.json();

            if (response.ok) {
                this.displayInterviews(data.interviews);
                await this.populateInterviewSelects();
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Error loading interviews:', error);
            this.showError('Failed to load interviews');
        }
    }

    displayInterviews(interviews) {
        const timeline = document.getElementById('interviewTimeline');
        if (!timeline) return;

        if (interviews.length === 0) {
            timeline.innerHTML = '<p class="text-center text-muted">No interviews scheduled</p>';
            return;
        }

        timeline.innerHTML = interviews.map(interview => `
            <div class="timeline-item">
                <div class="timeline-icon bg-${this.getInterviewStatusColor(interview.status)}">
                    <i class="fas fa-${this.getInterviewStatusIcon(interview.status)} text-white"></i>
                </div>
                <div class="card">
                    <div class="card-body">
                        <h6 class="card-title">${interview.job_title}</h6>
                        <p class="card-text mb-1">
                            <strong>Candidate:</strong> ${interview.candidate_name}
                        </p>
                        <p class="card-text mb-1">
                            <strong>Type:</strong> ${interview.interview_type}
                        </p>
                        <p class="card-text mb-1">
                            <strong>Scheduled:</strong> ${this.formatDateTime(interview.scheduled_datetime)}
                        </p>
                        <p class="card-text">
                            <span class="badge bg-${this.getInterviewStatusColor(interview.status)}">
                                ${interview.status}
                            </span>
                        </p>
                    </div>
                </div>
            </div>
        `).join('');
    }

    async populateInterviewSelects() {
        try {
            // Load jobs and candidates for interview scheduling
            const [jobsResponse, candidatesResponse] = await Promise.all([
                fetch(`${this.apiBase}/jobs`),
                fetch(`${this.apiBase}/candidates`)
            ]);

            const jobsData = await jobsResponse.json();
            const candidatesData = await candidatesResponse.json();

            // Populate job select
            const jobSelect = document.getElementById('interviewJobId');
            if (jobSelect && jobsData.jobs) {
                jobSelect.innerHTML = '<option value="">Select Job</option>' +
                    jobsData.jobs.map(job => 
                        `<option value="${job.id}">${job.title} - ${job.company}</option>`
                    ).join('');
            }

            // Populate candidate select
            const candidateSelect = document.getElementById('interviewCandidateId');
            if (candidateSelect && candidatesData.candidates) {
                candidateSelect.innerHTML = '<option value="">Select Candidate</option>' +
                    candidatesData.candidates.map(candidate => 
                        `<option value="${candidate.id}">${candidate.name} (${candidate.email})</option>`
                    ).join('');
            }

        } catch (error) {
            console.error('Error populating selects:', error);
        }
    }

    async handleScheduleInterview(e) {
        e.preventDefault();

        const formData = new FormData(e.target);
        const interviewData = {
            job_id: document.getElementById('interviewJobId').value,
            candidate_id: document.getElementById('interviewCandidateId').value,
            interview_type: document.getElementById('interviewType').value,
            interviewer_ids: document.getElementById('interviewerIds').value.split(',').map(id => id.trim())
        };

        try {
            const response = await fetch(`${this.apiBase}/interviews/schedule`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(interviewData)
            });

            const result = await response.json();

            if (response.ok) {
                this.showSuccess('Interview scheduled successfully');
                e.target.reset();
                this.loadInterviews(); // Refresh interviews
            } else {
                throw new Error(result.error);
            }

        } catch (error) {
            console.error('Error scheduling interview:', error);
            this.showError('Failed to schedule interview');
        }
    }

    // Bias monitoring functionality
    async loadBiasMonitoring() {
        // Populate job select for bias analysis
        try {
            const response = await fetch(`${this.apiBase}/jobs`);
            const data = await response.json();

            if (response.ok) {
                const jobSelect = document.getElementById('biasAnalysisJobId');
                if (jobSelect) {
                    jobSelect.innerHTML = '<option value="">Choose a job...</option>' +
                        data.jobs.map(job => 
                            `<option value="${job.id}">${job.title} - ${job.company}</option>`
                        ).join('');
                }
            }
        } catch (error) {
            console.error('Error loading jobs for bias analysis:', error);
        }
    }

    handleJobAnalysisChange(e) {
        const jobId = e.target.value;
        if (jobId) {
            this.runJobBiasAnalysis(jobId);
        } else {
            document.getElementById('biasAnalysisResults').style.display = 'none';
        }
    }

    async runJobBiasAnalysis(jobId) {
        try {
            this.showLoading('Analyzing bias...');

            const response = await fetch(`${this.apiBase}/jobs/${jobId}/bias-analysis`, {
                method: 'POST'
            });

            const data = await response.json();

            if (response.ok) {
                this.displayBiasAnalysis(data);
            } else {
                throw new Error(data.error);
            }
        } catch (error) {
            console.error('Error running bias analysis:', error);
            this.showError('Failed to analyze bias');
        } finally {
            this.hideLoading();
        }
    }

    displayBiasAnalysis(analysisData) {
        const resultsDiv = document.getElementById('biasAnalysisResults');
        if (!resultsDiv) return;

        resultsDiv.style.display = 'block';
        resultsDiv.innerHTML = this.generateBiasAnalysisHTML(analysisData);
    }

    generateBiasAnalysisHTML(data) {
        if (data.status === 'insufficient_data') {
            return `
                <div class="alert alert-warning">
                    <i class="fas fa-exclamation-triangle"></i>
                    ${data.message}
                    <br><small>Sample size: ${data.sample_size}</small>
                </div>
            `;
        }

        const overallStatus = data.overall_assessment.status;
        const statusColor = overallStatus === 'fair' ? 'success' : 
                          overallStatus === 'mostly_fair' ? 'warning' : 'danger';

        return `
            <div class="alert alert-${statusColor}">
                <h6><i class="fas fa-balance-scale"></i> Overall Assessment: ${overallStatus.replace('_', ' ').toUpperCase()}</h6>
                <p>Fairness Score: ${(data.overall_assessment.fairness_score * 100).toFixed(1)}%</p>
                <p>Sample Size: ${data.sample_size} candidates</p>
            </div>

            <div class="mt-4">
                <h6>Protected Attributes Analyzed:</h6>
                <div class="row">
                    ${data.protected_attributes_analyzed.map(attr => 
                        `<div class="col-md-6 mb-3">
                            <div class="card">
                                <div class="card-body">
                                    <h6 class="card-title">${attr.replace('_', ' ').toUpperCase()}</h6>
                                    <p class="card-text">${this.getBiasStatusText(data.fairness_metrics[attr])}</p>
                                </div>
                            </div>
                        </div>`
                    ).join('')}
                </div>
            </div>

            ${data.recommendations && data.recommendations.length > 0 ? `
                <div class="mt-4">
                    <h6>Recommendations:</h6>
                    <ul class="list-group">
                        ${data.recommendations.map(rec => 
                            `<li class="list-group-item">${rec}</li>`
                        ).join('')}
                    </ul>
                </div>
            ` : ''}
        `;
    }

    getBiasStatusText(metricData) {
        if (!metricData) return 'No data available';
        return metricData.is_biased ? 
            `⚠️ Bias detected (${metricData.bias_severity} severity)` :
            '✅ No significant bias detected';
    }

    // Utility functions
    formatDate(dateString) {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleDateString();
    }

    formatDateTime(dateString) {
        if (!dateString) return 'N/A';
        return new Date(dateString).toLocaleString();
    }

    truncateText(text, maxLength) {
        if (!text) return '';
        return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
    }

    getInterviewStatusColor(status) {
        const colors = {
            'scheduled': 'primary',
            'completed': 'success',
            'cancelled': 'danger',
            'rescheduled': 'warning'
        };
        return colors[status] || 'secondary';
    }

    getInterviewStatusIcon(status) {
        const icons = {
            'scheduled': 'calendar-check',
            'completed': 'check-circle',
            'cancelled': 'times-circle',
            'rescheduled': 'clock'
        };
        return icons[status] || 'question-circle';
    }

    // Modal utilities
    createModal(title, content) {
        const modalId = 'dynamicModal';
        let existingModal = document.getElementById(modalId);

        if (existingModal) {
            existingModal.remove();
        }

        const modalHTML = `
            <div class="modal fade" id="${modalId}" tabindex="-1">
                <div class="modal-dialog modal-lg">
                    <div class="modal-content">
                        <div class="modal-header">
                            <h5 class="modal-title">${title}</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>
                        <div class="modal-body">
                            ${content}
                        </div>
                        <div class="modal-footer">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                        </div>
                    </div>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', modalHTML);
        return new bootstrap.Modal(document.getElementById(modalId));
    }

    // Notification utilities
    showSuccess(message) {
        this.showNotification(message, 'success');
    }

    showError(message) {
        this.showNotification(message, 'danger');
    }

    showNotification(message, type = 'info') {
        const alertHTML = `
            <div class="alert alert-${type} alert-dismissible fade show position-fixed" 
                 style="top: 20px; right: 20px; z-index: 9999;">
                ${message}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', alertHTML);

        // Auto remove after 5 seconds
        setTimeout(() => {
            const alert = document.querySelector('.alert:last-of-type');
            if (alert) {
                alert.remove();
            }
        }, 5000);
    }

    showLoading(message = 'Loading...') {
        const loadingHTML = `
            <div id="loadingOverlay" class="position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center" 
                 style="background: rgba(0,0,0,0.5); z-index: 9998;">
                <div class="card">
                    <div class="card-body text-center">
                        <div class="spinner-border text-primary mb-3" role="status">
                            <span class="visually-hidden">Loading...</span>
                        </div>
                        <p class="mb-0">${message}</p>
                    </div>
                </div>
            </div>
        `;

        document.body.insertAdjacentHTML('beforeend', loadingHTML);
    }

    hideLoading() {
        const overlay = document.getElementById('loadingOverlay');
        if (overlay) {
            overlay.remove();
        }
    }

    addRecentActivity(message, type = 'info') {
        const activityContainer = document.getElementById('recent-activity');
        if (!activityContainer) return;

        const iconMap = {
            'success': 'fa-check-circle text-success',
            'info': 'fa-info-circle text-info',
            'warning': 'fa-exclamation-triangle text-warning',
            'error': 'fa-times-circle text-danger'
        };

        const activityHTML = `
            <div class="d-flex align-items-center mb-2">
                <div class="rounded-circle p-2 me-3" style="background-color: rgba(0,123,255,0.1)">
                    <i class="fas ${iconMap[type] || iconMap['info']}"></i>
                </div>
                <div>
                    <small class="text-muted">${message}</small>
                    <br>
                    <small class="text-muted">${new Date().toLocaleTimeString()}</small>
                </div>
            </div>
        `;

        activityContainer.insertAdjacentHTML('afterbegin', activityHTML);

        // Keep only last 5 activities
        const activities = activityContainer.querySelectorAll('.d-flex');
        if (activities.length > 5) {
            activities[activities.length - 1].remove();
        }
    }

    // Public methods for global access
    viewCandidate(candidateId) {
        console.log('View candidate:', candidateId);
        // Implement candidate detail view
    }

    rankCandidate(candidateId) {
        console.log('Rank candidate:', candidateId);
        // Implement single candidate ranking
    }

    viewJob(jobId) {
        console.log('View job:', jobId);
        // Implement job detail view
    }

    runBiasAnalysis() {
        const jobSelect = document.getElementById('biasAnalysisJobId');
        if (jobSelect && jobSelect.value) {
            this.runJobBiasAnalysis(jobSelect.value);
        } else {
            this.showError('Please select a job to analyze');
        }
    }

    loadAnalytics() {
        // Implement analytics loading
        console.log('Loading analytics...');
    }
}

// Global functions for HTML onclick handlers
function showSection(sectionId) {
    app.showSection(sectionId);
}

function refreshDashboard() {
    app.refreshDashboard();
}

function showAddCandidateModal() {
    const modal = app.createModal('Add New Candidate', `
        <form id="addCandidateForm">
            <div class="mb-3">
                <label class="form-label">Name *</label>
                <input type="text" class="form-control" name="name" required>
            </div>
            <div class="mb-3">
                <label class="form-label">Email *</label>
                <input type="email" class="form-control" name="email" required>
            </div>
            <div class="mb-3">
                <label class="form-label">Phone</label>
                <input type="tel" class="form-control" name="phone">
            </div>
            <div class="mb-3">
                <label class="form-label">Current Company</label>
                <input type="text" class="form-control" name="current_company">
            </div>
            <div class="mb-3">
                <label class="form-label">Total Experience (years)</label>
                <input type="number" class="form-control" name="total_experience" step="0.1">
            </div>
            <button type="submit" class="btn btn-primary">Add Candidate</button>
        </form>
    `);
    modal.show();
}

function showAddJobModal() {
    const modal = app.createModal('Create New Job', `
        <form id="addJobForm">
            <div class="row">
                <div class="col-md-6">
                    <div class="mb-3">
                        <label class="form-label">Job Title *</label>
                        <input type="text" class="form-control" name="title" required>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="mb-3">
                        <label class="form-label">Company *</label>
                        <input type="text" class="form-control" name="company" required>
                    </div>
                </div>
            </div>
            <div class="row">
                <div class="col-md-6">
                    <div class="mb-3">
                        <label class="form-label">Department</label>
                        <input type="text" class="form-control" name="department">
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="mb-3">
                        <label class="form-label">Location</label>
                        <input type="text" class="form-control" name="location">
                    </div>
                </div>
            </div>
            <div class="mb-3">
                <label class="form-label">Job Description *</label>
                <textarea class="form-control" name="description" rows="4" required></textarea>
            </div>
            <div class="row">
                <div class="col-md-6">
                    <div class="mb-3">
                        <label class="form-label">Min Experience (years)</label>
                        <input type="number" class="form-control" name="min_experience" step="0.1">
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="mb-3">
                        <label class="form-label">Max Experience (years)</label>
                        <input type="number" class="form-control" name="max_experience" step="0.1">
                    </div>
                </div>
            </div>
            <button type="submit" class="btn btn-primary">Create Job</button>
        </form>
    `);
    modal.show();
}

function loadCandidates() {
    app.loadCandidates();
}

function loadJobs() {
    app.loadJobs();
}

function loadInterviews() {
    app.loadInterviews();
}

function runBiasAnalysis() {
    app.runBiasAnalysis();
}

// Initialize the application
const app = new ResumeScreeningApp();
