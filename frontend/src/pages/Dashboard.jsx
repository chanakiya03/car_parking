import { useState, useEffect } from 'react';
import { FiGrid, FiTruck, FiCheckCircle, FiActivity, FiDollarSign, FiArrowUp, FiArrowDown } from 'react-icons/fi';
import API from '../api';

function Dashboard() {
    const [stats, setStats] = useState(null);
    const [slots, setSlots] = useState([]);
    const [loading, setLoading] = useState(true);

    const fetchData = async () => {
        try {
            const [dashRes, slotsRes] = await Promise.all([
                API.get('/dashboard/'),
                API.get('/slots/'),
            ]);
            setStats(dashRes.data);
            setSlots(slotsRes.data);
        } catch (err) {
            console.error('Failed to fetch dashboard data:', err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 5000); // Auto-refresh every 5s
        return () => clearInterval(interval);
    }, []);

    if (loading) {
        return (
            <div className="page">
                <div className="loading-spinner"></div>
                <p className="loading-text">Loading dashboard...</p>
            </div>
        );
    }

    return (
        <div className="page fade-in">
            <div className="page-header">
                <h1 className="page-title">
                    Dashboard <span className="pulse-dot" style={{ marginLeft: 8 }}></span>
                </h1>
                <p className="page-subtitle">Real-time parking management overview</p>
            </div>

            {/* Stats Cards */}
            <div className="stats-grid">
                <div className="card stat-card blue">
                    <div className="stat-icon blue"><FiGrid /></div>
                    <div className="card-title">Total Slots</div>
                    <div className="card-value">{stats?.total_slots || 0}</div>
                    <div className="card-footer">System capacity</div>
                </div>

                <div className="card stat-card green">
                    <div className="stat-icon green"><FiCheckCircle /></div>
                    <div className="card-title">Available</div>
                    <div className="card-value" style={{ color: 'var(--accent-green)' }}>
                        {stats?.available_slots || 0}
                    </div>
                    <div className="occupancy-bar">
                        <div className="occupancy-fill" style={{ width: `${100 - (stats?.occupancy_rate || 0)}%` }}></div>
                    </div>
                </div>

                <div className="card stat-card red">
                    <div className="stat-icon red"><FiTruck /></div>
                    <div className="card-title">Occupied</div>
                    <div className="card-value" style={{ color: 'var(--accent-red)' }}>
                        {stats?.occupied_slots || 0}
                    </div>
                    <div className="card-footer">{stats?.occupancy_rate || 0}% occupancy</div>
                </div>

                <div className="card stat-card yellow">
                    <div className="stat-icon yellow"><FiDollarSign /></div>
                    <div className="card-title">Today Revenue</div>
                    <div className="card-value" style={{ color: 'var(--accent-yellow)' }}>
                        ₹{stats?.today_revenue || 0}
                    </div>
                    <div className="card-footer">Total: ₹{stats?.total_revenue || 0}</div>
                </div>

                <div className="card stat-card purple">
                    <div className="stat-icon purple"><FiArrowUp /></div>
                    <div className="card-title">Today Entries</div>
                    <div className="card-value">{stats?.today_entries || 0}</div>
                    <div className="card-footer">
                        <FiArrowDown style={{ verticalAlign: 'middle' }} /> Exits: {stats?.today_exits || 0}
                    </div>
                </div>
            </div>

            {/* Parking Grid */}
            <div className="section">
                <div className="section-header">
                    <h2 className="section-title">🅿️ Live Parking Grid</h2>
                    <span className="badge badge-blue">{slots.length} slots</span>
                </div>
                <div className="card">
                    <div className="parking-grid">
                        {slots.map((slot) => (
                            <div
                                key={slot.slot_number}
                                className={`parking-slot ${slot.status === 'AVAILABLE' ? 'available' : 'occupied'}`}
                                title={slot.vehicle_number ? `${slot.vehicle_number}` : 'Available'}
                            >
                                <span className="slot-label">{slot.slot_number}</span>
                                <span className="slot-status">
                                    {slot.status === 'OCCUPIED' ? '🚗' : '✓'}
                                </span>
                            </div>
                        ))}
                    </div>
                </div>
            </div>

            {/* Active Vehicles Table */}
            {stats?.active_vehicles?.length > 0 && (
                <div className="section">
                    <div className="section-header">
                        <h2 className="section-title">🚗 Active Vehicles</h2>
                        <span className="badge badge-green">{stats.active_vehicles.length} parked</span>
                    </div>
                    <div className="card">
                        <div className="table-container">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Vehicle Number</th>
                                        <th>Slot</th>
                                        <th>Entry Time</th>
                                        <th>Mode</th>
                                        <th>Status</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {stats.active_vehicles.map((v) => (
                                        <tr key={v.id}>
                                            <td><strong>{v.vehicle_number}</strong></td>
                                            <td>{v.slot_number}</td>
                                            <td>{new Date(v.entry_time).toLocaleString()}</td>
                                            <td>
                                                <span className={`badge ${v.mode === 'AUTOMATIC' ? 'badge-blue' : 'badge-yellow'}`}>
                                                    {v.mode}
                                                </span>
                                            </td>
                                            <td><span className="badge badge-green">ACTIVE</span></td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            )}
        </div>
    );
}

export default Dashboard;
