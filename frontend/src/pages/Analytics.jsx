import { useState, useEffect } from 'react';
import { FiTrendingUp, FiClock, FiBarChart2, FiActivity } from 'react-icons/fi';
import {
    AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid,
    Tooltip, ResponsiveContainer, LineChart, Line
} from 'recharts';
import API from '../api';

function Analytics() {
    const [predictions, setPredictions] = useState(null);
    const [peakHours, setPeakHours] = useState(null);
    const [revenue, setRevenue] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchAnalytics = async () => {
            try {
                const [predRes, peakRes, revRes] = await Promise.all([
                    API.get('/analytics/predictions/'),
                    API.get('/analytics/peak-hours/'),
                    API.get('/analytics/revenue/'),
                ]);
                setPredictions(predRes.data);
                setPeakHours(peakRes.data);
                setRevenue(revRes.data);
            } catch (err) {
                console.error('Failed to fetch analytics:', err);
            } finally {
                setLoading(false);
            }
        };
        fetchAnalytics();
    }, []);

    if (loading) {
        return (
            <div className="page">
                <div className="loading-spinner"></div>
                <p className="loading-text">Loading analytics...</p>
            </div>
        );
    }

    return (
        <div className="page fade-in">
            <div className="page-header">
                <h1 className="page-title">Analytics & Predictions</h1>
                <p className="page-subtitle">AI-powered insights and forecasting</p>
            </div>

            {/* Summary Stats */}
            <div className="stats-grid">
                <div className="card stat-card blue">
                    <div className="stat-icon blue"><FiActivity /></div>
                    <div className="card-title">Current Occupancy</div>
                    <div className="card-value">{predictions?.current_occupancy || 0}%</div>
                    <div className="card-footer">
                        {predictions?.occupied_slots || 0} / {predictions?.total_slots || 0} slots
                    </div>
                </div>

                <div className="card stat-card green">
                    <div className="stat-icon green"><FiTrendingUp /></div>
                    <div className="card-title">Today Revenue</div>
                    <div className="card-value" style={{ color: 'var(--accent-green)' }}>
                        ₹{revenue?.today_revenue || 0}
                    </div>
                    <div className="card-footer">Total: ₹{revenue?.total_revenue || 0}</div>
                </div>

                <div className="card stat-card yellow">
                    <div className="stat-icon yellow"><FiClock /></div>
                    <div className="card-title">Predicted 24h Revenue</div>
                    <div className="card-value" style={{ color: 'var(--accent-yellow)' }}>
                        ₹{revenue?.forecast?.total_24h_revenue || 0}
                    </div>
                    <div className="card-footer">
                        Avg: ₹{revenue?.forecast?.average_hourly_revenue || 0}/hr
                    </div>
                </div>

                <div className="card stat-card purple">
                    <div className="stat-icon purple"><FiBarChart2 /></div>
                    <div className="card-title">Peak Hour</div>
                    <div className="card-value">
                        {peakHours?.peak_hours?.[0]?.time_label || 'N/A'}
                    </div>
                    <div className="card-footer">
                        {peakHours?.peak_hours?.[0]?.predicted_occupancy || 0}% predicted
                    </div>
                </div>
            </div>

            {/* Charts */}
            <div className="grid-2">
                {/* 24h Occupancy Prediction */}
                <div className="chart-container">
                    <h3 className="chart-title">
                        <FiTrendingUp /> 24-Hour Occupancy Forecast
                    </h3>
                    {predictions?.predictions && (
                        <ResponsiveContainer width="100%" height={300}>
                            <AreaChart data={predictions.predictions}>
                                <defs>
                                    <linearGradient id="occupancyGrad" x1="0" y1="0" x2="0" y2="1">
                                        <stop offset="5%" stopColor="#00d4ff" stopOpacity={0.3} />
                                        <stop offset="95%" stopColor="#00d4ff" stopOpacity={0} />
                                    </linearGradient>
                                </defs>
                                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                                <XAxis dataKey="time_label" stroke="#64748b" fontSize={11} />
                                <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} />
                                <Tooltip
                                    contentStyle={{
                                        background: '#111827',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: 8,
                                        color: '#f1f5f9'
                                    }}
                                />
                                <Area
                                    type="monotone"
                                    dataKey="predicted_occupancy"
                                    stroke="#00d4ff"
                                    strokeWidth={2}
                                    fill="url(#occupancyGrad)"
                                    name="Occupancy %"
                                />
                            </AreaChart>
                        </ResponsiveContainer>
                    )}
                </div>

                {/* Peak Hours */}
                <div className="chart-container">
                    <h3 className="chart-title">
                        <FiClock /> Today's Hourly Pattern
                    </h3>
                    {peakHours?.all_hours && (
                        <ResponsiveContainer width="100%" height={300}>
                            <BarChart data={peakHours.all_hours}>
                                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                                <XAxis dataKey="time_label" stroke="#64748b" fontSize={11} />
                                <YAxis stroke="#64748b" fontSize={11} domain={[0, 100]} />
                                <Tooltip
                                    contentStyle={{
                                        background: '#111827',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: 8,
                                        color: '#f1f5f9'
                                    }}
                                />
                                <Bar
                                    dataKey="predicted_occupancy"
                                    fill="#7c3aed"
                                    radius={[4, 4, 0, 0]}
                                    name="Occupancy %"
                                />
                            </BarChart>
                        </ResponsiveContainer>
                    )}
                </div>

                {/* Revenue Forecast */}
                <div className="chart-container">
                    <h3 className="chart-title">
                        <FiTrendingUp /> Revenue Forecast (24h)
                    </h3>
                    {revenue?.forecast?.hourly_forecast && (
                        <ResponsiveContainer width="100%" height={300}>
                            <LineChart data={revenue.forecast.hourly_forecast}>
                                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                                <XAxis dataKey="time_label" stroke="#64748b" fontSize={11} />
                                <YAxis stroke="#64748b" fontSize={11} />
                                <Tooltip
                                    contentStyle={{
                                        background: '#111827',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: 8,
                                        color: '#f1f5f9'
                                    }}
                                />
                                <Line
                                    type="monotone"
                                    dataKey="predicted_revenue"
                                    stroke="#10b981"
                                    strokeWidth={2}
                                    dot={{ fill: '#10b981', r: 3 }}
                                    name="Revenue ₹"
                                />
                            </LineChart>
                        </ResponsiveContainer>
                    )}
                </div>

                {/* Weekly Revenue */}
                <div className="chart-container">
                    <h3 className="chart-title">
                        <FiBarChart2 /> Weekly Revenue
                    </h3>
                    {revenue?.daily_revenue && (
                        <ResponsiveContainer width="100%" height={300}>
                            <BarChart data={revenue.daily_revenue}>
                                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
                                <XAxis dataKey="day" stroke="#64748b" fontSize={11} />
                                <YAxis stroke="#64748b" fontSize={11} />
                                <Tooltip
                                    contentStyle={{
                                        background: '#111827',
                                        border: '1px solid rgba(255,255,255,0.1)',
                                        borderRadius: 8,
                                        color: '#f1f5f9'
                                    }}
                                />
                                <Bar
                                    dataKey="revenue"
                                    fill="#f59e0b"
                                    radius={[4, 4, 0, 0]}
                                    name="Revenue ₹"
                                />
                            </BarChart>
                        </ResponsiveContainer>
                    )}
                </div>
            </div>

            {/* Peak & Low Hours Tables */}
            <div className="grid-2" style={{ marginTop: 24 }}>
                <div className="card">
                    <h3 className="card-title" style={{ fontSize: 16, marginBottom: 16 }}>🔥 Peak Hours</h3>
                    <div className="table-container">
                        <table>
                            <thead>
                                <tr><th>Time</th><th>Predicted Occupancy</th></tr>
                            </thead>
                            <tbody>
                                {peakHours?.peak_hours?.map((h, i) => (
                                    <tr key={i}>
                                        <td><strong>{h.time_label}</strong></td>
                                        <td>
                                            <span className="badge badge-red">{h.predicted_occupancy}%</span>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>

                <div className="card">
                    <h3 className="card-title" style={{ fontSize: 16, marginBottom: 16 }}>❄️ Low Traffic Hours</h3>
                    <div className="table-container">
                        <table>
                            <thead>
                                <tr><th>Time</th><th>Predicted Occupancy</th></tr>
                            </thead>
                            <tbody>
                                {peakHours?.low_hours?.map((h, i) => (
                                    <tr key={i}>
                                        <td><strong>{h.time_label}</strong></td>
                                        <td>
                                            <span className="badge badge-green">{h.predicted_occupancy}%</span>
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
    );
}

export default Analytics;
