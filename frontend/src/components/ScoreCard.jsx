import './ScoreCard.css';

const ScoreCard = ({ title, score, color }) => {
    const getScoreRating = (score) => {
        if (score >= 80) return 'Excellent';
        if (score >= 65) return 'Good';
        if (score >= 50) return 'Average';
        if (score >= 35) return 'Below Average';
        return 'Poor';
    };

    const circumference = 2 * Math.PI * 45;
    const offset = circumference - (score / 100) * circumference;

    return (
        <div className="score-card card">
            <h4 className="score-card-title">{title}</h4>

            <div className="score-circle-container">
                <svg className="score-circle" width="120" height="120">
                    <circle
                        cx="60"
                        cy="60"
                        r="45"
                        fill="none"
                        stroke="rgba(255, 255, 255, 0.1)"
                        strokeWidth="8"
                    />
                    <circle
                        cx="60"
                        cy="60"
                        r="45"
                        fill="none"
                        stroke={color}
                        strokeWidth="8"
                        strokeDasharray={circumference}
                        strokeDashoffset={offset}
                        strokeLinecap="round"
                        transform="rotate(-90 60 60)"
                        className="score-circle-progress"
                    />
                </svg>
                <div className="score-value">
                    <span className="score-number">{Math.round(score)}</span>
                    <span className="score-max">/100</span>
                </div>
            </div>

            <div className="score-rating" style={{ color }}>
                {getScoreRating(score)}
            </div>
        </div>
    );
};

export default ScoreCard;
