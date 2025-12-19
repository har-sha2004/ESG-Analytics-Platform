import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { companyService } from '../services/companyService';
import { analyticsService } from '../services/analyticsService';
import { dataService } from '../services/dataService';
import { useAuth } from '../context/AuthContext';
import ScoreCard from '../components/ScoreCard';
import './Dashboard.css';

const Dashboard = () => {
    const { companyId } = useParams();
    const navigate = useNavigate();
    const { user, logout } = useAuth();
    const [company, setCompany] = useState(null);
    const [scores, setScores] = useState(null);
    const [insights, setInsights] = useState(null);
    const [documents, setDocuments] = useState([]);
    const [loading, setLoading] = useState(true);
    const [analyzing, setAnalyzing] = useState(false);
    const [showUploadModal, setShowUploadModal] = useState(false);
    const [uploadFile, setUploadFile] = useState(null);
    const [uploadTitle, setUploadTitle] = useState('');

    useEffect(() => {
        loadData();
    }, [companyId]);

    const loadData = async () => {
        try {
            const [companyData, docsData] = await Promise.all([
                companyService.getCompany(companyId),
                dataService.getDocuments(companyId),
            ]);

            setCompany(companyData);
            setDocuments(docsData);

            // Try to load scores
            try {
                const scoresData = await analyticsService.getScores(companyId);
                setScores(scoresData);

                const insightsData = await analyticsService.getInsights(companyId);
                setInsights(insightsData);
            } catch (err) {
                // No scores yet
                console.log('No scores available yet');
            }
        } catch (err) {
            console.error('Error loading data:', err);
        } finally {
            setLoading(false);
        }
    };

    const handleAnalyze = async () => {
        setAnalyzing(true);
        try {
            await analyticsService.analyzeCompany(companyId);
            // Wait a bit for processing
            setTimeout(async () => {
                await loadData();
                setAnalyzing(false);
            }, 3000);
        } catch (err) {
            alert(err.response?.data?.detail || 'Analysis failed');
            setAnalyzing(false);
        }
    };

    const handleUpload = async (e) => {
        e.preventDefault();
        if (!uploadFile) return;

        try {
            await dataService.uploadPDF(companyId, uploadTitle, uploadFile);
            setShowUploadModal(false);
            setUploadFile(null);
            setUploadTitle('');
            loadData();
        } catch (err) {
            alert(err.response?.data?.detail || 'Upload failed');
        }
    };

    if (loading) {
        return (
            <div className="flex items-center justify-center" style={{ minHeight: '100vh' }}>
                <div className="spinner"></div>
            </div>
        );
    }

    return (
        <div className="dashboard-page">
            <nav className="navbar">
                <div className="container flex items-center justify-between">
                    <div className="flex items-center gap-md">
                        <button onClick={() => navigate('/companies')} className="btn btn-secondary">
                            ← Back
                        </button>
                        <h2>{company?.name}</h2>
                    </div>
                    <div className="flex items-center gap-md">
                        <span className="text-muted">{user?.full_name}</span>
                        <button onClick={logout} className="btn btn-secondary">
                            Logout
                        </button>
                    </div>
                </div>
            </nav>

            <div className="container" style={{ paddingTop: 'var(--spacing-2xl)', paddingBottom: 'var(--spacing-2xl)' }}>
                {/* Header Actions */}
                <div className="flex items-center justify-between mb-xl">
                    <div>
                        <h1>ESG Analytics Dashboard</h1>
                        <p className="text-muted">
                            {company?.industry && `${company.industry} • `}
                            {documents.length} documents uploaded
                        </p>
                    </div>
                    <div className="flex gap-md">
                        <button onClick={() => setShowUploadModal(true)} className="btn btn-success">
                            📄 Upload Report
                        </button>
                        <button
                            onClick={handleAnalyze}
                            className="btn btn-primary"
                            disabled={analyzing || documents.length === 0}
                        >
                            {analyzing ? '⏳ Analyzing...' : '🔍 Analyze ESG'}
                        </button>
                    </div>
                </div>

                {/* ESG Scores */}
                {scores ? (
                    <>
                        <div className="grid grid-4 mb-xl">
                            <ScoreCard
                                title="Environmental"
                                score={scores.scores.environmental}
                                color="var(--environmental)"
                            />
                            <ScoreCard
                                title="Social"
                                score={scores.scores.social}
                                color="var(--social)"
                            />
                            <ScoreCard
                                title="Governance"
                                score={scores.scores.governance}
                                color="var(--governance)"
                            />
                            <ScoreCard
                                title="Overall ESG"
                                score={scores.scores.overall}
                                color="var(--primary)"
                            />
                        </div>

                        {/* Insights */}
                        {insights && (
                            <div className="grid grid-2 mb-xl">
                                <div className="card">
                                    <h3>✅ Strengths</h3>
                                    <ul className="insights-list">
                                        {insights.strengths?.map((strength, idx) => (
                                            <li key={idx} className="text-success">{strength}</li>
                                        ))}
                                        {insights.strengths?.length === 0 && (
                                            <li className="text-muted">No strengths identified yet</li>
                                        )}
                                    </ul>
                                </div>

                                <div className="card">
                                    <h3>⚠️ Concerns</h3>
                                    <ul className="insights-list">
                                        {insights.concerns?.map((concern, idx) => (
                                            <li key={idx} className="text-warning">{concern}</li>
                                        ))}
                                        {insights.concerns?.length === 0 && (
                                            <li className="text-muted">No concerns identified</li>
                                        )}
                                    </ul>
                                </div>
                            </div>
                        )}

                        {/* Risk Alerts */}
                        {insights?.risks && insights.risks.length > 0 && (
                            <div className="card mb-xl">
                                <h3>🚨 Risk Alerts</h3>
                                <div className="risk-alerts">
                                    {insights.risks.map((risk, idx) => (
                                        <div key={idx} className="alert alert-error">
                                            {risk}
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Key Insights */}
                        {insights?.key_insights && insights.key_insights.length > 0 && (
                            <div className="card mb-xl">
                                <h3>💡 Key Insights</h3>
                                <ul className="insights-list">
                                    {insights.key_insights.map((insight, idx) => (
                                        <li key={idx}>{insight}</li>
                                    ))}
                                </ul>
                            </div>
                        )}
                    </>
                ) : (
                    <div className="card text-center p-xl mb-xl">
                        <h3>No ESG Analysis Yet</h3>
                        <p className="text-muted mb-md">
                            Upload sustainability reports and run analysis to see ESG scores
                        </p>
                        {documents.length > 0 ? (
                            <button onClick={handleAnalyze} className="btn btn-primary">
                                Run Analysis Now
                            </button>
                        ) : (
                            <button onClick={() => setShowUploadModal(true)} className="btn btn-success">
                                Upload First Report
                            </button>
                        )}
                    </div>
                )}

                {/* Documents */}
                <div className="card">
                    <h3>📚 Uploaded Documents</h3>
                    {documents.length > 0 ? (
                        <div className="documents-list">
                            {documents.map((doc) => (
                                <div key={doc.id} className="document-item">
                                    <div>
                                        <h4>{doc.title}</h4>
                                        <p className="text-muted text-sm">
                                            {new Date(doc.created_at).toLocaleDateString()} •{' '}
                                            {(doc.file_size / 1024 / 1024).toFixed(2)} MB
                                        </p>
                                    </div>
                                    <span
                                        className={`badge ${doc.processing_status === 'completed'
                                                ? 'badge-success'
                                                : doc.processing_status === 'failed'
                                                    ? 'badge-error'
                                                    : 'badge-warning'
                                            }`}
                                    >
                                        {doc.processing_status}
                                    </span>
                                </div>
                            ))}
                        </div>
                    ) : (
                        <p className="text-muted">No documents uploaded yet</p>
                    )}
                </div>
            </div>

            {/* Upload Modal */}
            {showUploadModal && (
                <div className="modal-overlay" onClick={() => setShowUploadModal(false)}>
                    <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                        <h2>Upload ESG Report</h2>
                        <form onSubmit={handleUpload}>
                            <div className="form-group">
                                <label className="form-label">Report Title *</label>
                                <input
                                    type="text"
                                    className="form-input"
                                    value={uploadTitle}
                                    onChange={(e) => setUploadTitle(e.target.value)}
                                    required
                                    placeholder="e.g., 2023 Sustainability Report"
                                />
                            </div>
                            <div className="form-group">
                                <label className="form-label">PDF File *</label>
                                <input
                                    type="file"
                                    className="form-input"
                                    accept=".pdf"
                                    onChange={(e) => setUploadFile(e.target.files[0])}
                                    required
                                />
                            </div>
                            <div className="flex gap-md">
                                <button type="submit" className="btn btn-primary" style={{ flex: 1 }}>
                                    Upload
                                </button>
                                <button
                                    type="button"
                                    onClick={() => setShowUploadModal(false)}
                                    className="btn btn-secondary"
                                    style={{ flex: 1 }}
                                >
                                    Cancel
                                </button>
                            </div>
                        </form>
                    </div>
                </div>
            )}
        </div>
    );
};

export default Dashboard;
