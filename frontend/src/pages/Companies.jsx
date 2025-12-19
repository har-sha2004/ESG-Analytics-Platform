import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { companyService } from '../services/companyService';
import { useAuth } from '../context/AuthContext';
import './Companies.css';

const Companies = () => {
    const [companies, setCompanies] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState('');
    const [showAddModal, setShowAddModal] = useState(false);
    const [newCompany, setNewCompany] = useState({
        name: '',
        ticker: '',
        industry: '',
        sector: '',
    });
    const navigate = useNavigate();
    const { user, logout } = useAuth();

    useEffect(() => {
        loadCompanies();
    }, []);

    const loadCompanies = async () => {
        try {
            const data = await companyService.getCompanies();
            setCompanies(data);
        } catch (err) {
            setError('Failed to load companies');
        } finally {
            setLoading(false);
        }
    };

    const handleAddCompany = async (e) => {
        e.preventDefault();
        try {
            await companyService.createCompany(newCompany);
            setShowAddModal(false);
            setNewCompany({ name: '', ticker: '', industry: '', sector: '' });
            loadCompanies();
        } catch (err) {
            alert(err.response?.data?.detail || 'Failed to create company');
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
        <div className="companies-page">
            <nav className="navbar">
                <div className="container flex items-center justify-between">
                    <h2>ESG Analytics Platform</h2>
                    <div className="flex items-center gap-md">
                        <span className="text-muted">Welcome, {user?.full_name}</span>
                        <button onClick={logout} className="btn btn-secondary">
                            Logout
                        </button>
                    </div>
                </div>
            </nav>

            <div className="container" style={{ paddingTop: 'var(--spacing-2xl)' }}>
                <div className="flex items-center justify-between mb-xl">
                    <div>
                        <h1>Companies</h1>
                        <p className="text-muted">Select a company to view ESG analytics</p>
                    </div>
                    {user?.role === 'admin' && (
                        <button
                            onClick={() => setShowAddModal(true)}
                            className="btn btn-primary"
                        >
                            + Add Company
                        </button>
                    )}
                </div>

                {error && <div className="alert alert-error">{error}</div>}

                <div className="grid grid-3">
                    {companies.map((company) => (
                        <div
                            key={company.id}
                            className="card company-card"
                            onClick={() => navigate(`/dashboard/${company.id}`)}
                        >
                            <h3>{company.name}</h3>
                            {company.ticker && (
                                <span className="badge badge-info">{company.ticker}</span>
                            )}
                            {company.industry && (
                                <p className="text-muted mt-sm">{company.industry}</p>
                            )}
                            <div className="mt-md">
                                <button className="btn btn-secondary" style={{ width: '100%' }}>
                                    View Dashboard →
                                </button>
                            </div>
                        </div>
                    ))}
                </div>

                {companies.length === 0 && (
                    <div className="card text-center p-xl">
                        <h3>No companies yet</h3>
                        <p className="text-muted">Add your first company to get started</p>
                    </div>
                )}
            </div>

            {showAddModal && (
                <div className="modal-overlay" onClick={() => setShowAddModal(false)}>
                    <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                        <h2>Add New Company</h2>
                        <form onSubmit={handleAddCompany}>
                            <div className="form-group">
                                <label className="form-label">Company Name *</label>
                                <input
                                    type="text"
                                    className="form-input"
                                    value={newCompany.name}
                                    onChange={(e) =>
                                        setNewCompany({ ...newCompany, name: e.target.value })
                                    }
                                    required
                                />
                            </div>
                            <div className="form-group">
                                <label className="form-label">Ticker Symbol</label>
                                <input
                                    type="text"
                                    className="form-input"
                                    value={newCompany.ticker}
                                    onChange={(e) =>
                                        setNewCompany({ ...newCompany, ticker: e.target.value })
                                    }
                                />
                            </div>
                            <div className="form-group">
                                <label className="form-label">Industry</label>
                                <input
                                    type="text"
                                    className="form-input"
                                    value={newCompany.industry}
                                    onChange={(e) =>
                                        setNewCompany({ ...newCompany, industry: e.target.value })
                                    }
                                />
                            </div>
                            <div className="form-group">
                                <label className="form-label">Sector</label>
                                <input
                                    type="text"
                                    className="form-input"
                                    value={newCompany.sector}
                                    onChange={(e) =>
                                        setNewCompany({ ...newCompany, sector: e.target.value })
                                    }
                                />
                            </div>
                            <div className="flex gap-md">
                                <button type="submit" className="btn btn-primary" style={{ flex: 1 }}>
                                    Add Company
                                </button>
                                <button
                                    type="button"
                                    onClick={() => setShowAddModal(false)}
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

export default Companies;
