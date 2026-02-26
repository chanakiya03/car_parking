import { useState, useRef, useEffect } from 'react';
import { FiCamera, FiEdit3, FiUpload, FiCheck, FiAlertCircle, FiStopCircle, FiPlayCircle, FiZap } from 'react-icons/fi';
import API from '../api';

function Entry() {
    const [mode, setMode] = useState('auto'); // Default to auto as per new requirement
    const [vehicleNumber, setVehicleNumber] = useState('');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState('');
    const [imageFile, setImageFile] = useState(null);
    const [detecting, setDetecting] = useState(false);
    const [isCameraActive, setIsCameraActive] = useState(true);
    const [autoScan, setAutoScan] = useState(true);
    const fileRef = useRef(null);
    const scanIntervalRef = useRef(null);

    // Initialize/Control Camera
    useEffect(() => {
        if (mode === 'auto' && isCameraActive) {
            API.post('/ai/control/', { command: 'start' }).catch(err => console.error("Camera start failed", err));
        }
        return () => {
            if (scanIntervalRef.current) clearInterval(scanIntervalRef.current);
        };
    }, [mode, isCameraActive]);

    // Auto-scan logic
    useEffect(() => {
        if (mode === 'auto' && autoScan && isCameraActive && !result) {
            scanIntervalRef.current = setInterval(async () => {
                if (!detecting) {
                    performAutoScan();
                }
            }, 3000); // Scan every 3 seconds
        } else {
            if (scanIntervalRef.current) clearInterval(scanIntervalRef.current);
        }
        return () => clearInterval(scanIntervalRef.current);
    }, [mode, autoScan, isCameraActive, result, detecting]);

    const performAutoScan = async () => {
        setDetecting(true);
        try {
            const res = await API.post('/ai/auto-scan/');
            if (res.data.success) {
                setVehicleNumber(res.data.vehicle_number);
                // Automatically register if confidence is high
                if (res.data.confidence_score > 0.7) {
                    handleAutoRegister(res.data.vehicle_number, res.data.confidence_score);
                }
            }
        } catch (err) {
            console.error("Auto-scan failed", err);
        } finally {
            setDetecting(false);
        }
    };

    const handleAutoRegister = async (plate, confidence) => {
        setLoading(true);
        try {
            const entryRes = await API.post('/entry/auto/', {
                vehicle_number: plate,
            });
            setResult({
                ...entryRes.data,
                confidence: confidence,
            });
            setAutoScan(false); // Stop scanning once registered
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to register detected vehicle');
        } finally {
            setLoading(false);
        }
    };

    const handleManualEntry = async (e) => {
        e.preventDefault();
        if (!vehicleNumber.trim()) return;

        setLoading(true);
        setError('');
        setResult(null);

        try {
            const res = await API.post('/entry/manual/', {
                vehicle_number: vehicleNumber.trim(),
            });
            setResult(res.data);
            setVehicleNumber('');
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to process entry');
        } finally {
            setLoading(false);
        }
    };

    const toggleCamera = async () => {
        const newStatus = !isCameraActive;
        try {
            await API.post('/ai/control/', { command: newStatus ? 'start' : 'stop' });
            setIsCameraActive(newStatus);
        } catch (err) {
            setError("Failed to toggle camera");
        }
    };

    return (
        <div className="page fade-in">
            <div className="page-header">
                <h1 className="page-title">Vehicle Entry</h1>
                <p className="page-subtitle">Real-time AI Number Plate Detection & Registration</p>
            </div>

            {/* Mode Tabs */}
            <div className="mode-tabs">
                <button
                    className={`mode-tab ${mode === 'auto' ? 'active' : ''}`}
                    onClick={() => { setMode('auto'); setResult(null); setError(''); }}
                >
                    <FiCamera /> Automatic (Live)
                </button>
                <button
                    className={`mode-tab ${mode === 'manual' ? 'active' : ''}`}
                    onClick={() => { setMode('manual'); setResult(null); setError(''); }}
                >
                    <FiEdit3 /> Manual Entry
                </button>
            </div>

            <div className="grid-2">
                {/* Input Panel */}
                <div className="panel">
                    <div className="panel-header">
                        <div className="panel-icon" style={{
                            background: mode === 'manual' ? 'rgba(245, 158, 11, 0.12)' : 'rgba(0, 212, 255, 0.12)',
                            color: mode === 'manual' ? 'var(--accent-yellow)' : 'var(--accent-primary)',
                        }}>
                            {mode === 'manual' ? <FiEdit3 /> : <FiZap />}
                        </div>
                        <div>
                            <div className="panel-title">
                                {mode === 'manual' ? 'Manual Entry' : 'Live AI Detection'}
                            </div>
                            <div className="panel-subtitle">
                                {mode === 'manual'
                                    ? 'Enter the vehicle number plate manually'
                                    : 'System is scanning live camera feed for plates'}
                            </div>
                        </div>
                    </div>

                    {mode === 'manual' ? (
                        <form onSubmit={handleManualEntry}>
                            <div className="form-group">
                                <label className="form-label">Vehicle Number</label>
                                <input
                                    type="text"
                                    className="form-input"
                                    placeholder="e.g. TN 01 AB 1234"
                                    value={vehicleNumber}
                                    onChange={(e) => setVehicleNumber(e.target.value)}
                                    required
                                />
                            </div>
                            <button type="submit" className="btn btn-primary btn-lg" disabled={loading} style={{ width: '100%' }}>
                                {loading ? 'Processing...' : <><FiCheck /> Register Entry</>}
                            </button>
                        </form>
                    ) : (
                        <div className="camera-container">
                            <div className="video-wrapper">
                                {isCameraActive ? (
                                    <div style={{ position: 'relative' }}>
                                        <img
                                            src={`/api/ai/stream/?t=${Date.now()}`}
                                            alt="Live Camera"
                                            className="live-video"
                                            style={{ width: '100%', borderRadius: 'var(--radius-lg)', border: '2px solid var(--border-color)' }}
                                        />
                                        {detecting && (
                                            <div className="scanning-overlay">
                                                <div className="scan-line"></div>
                                            </div>
                                        )}
                                        <div className="camera-badge">
                                            <span className="pulse-dot"></span> LIVE
                                        </div>
                                    </div>
                                ) : (
                                    <div className="camera-placeholder">
                                        <FiCamera size={48} opacity={0.2} />
                                        <p>Camera is paused</p>
                                    </div>
                                )}
                            </div>

                            <div className="camera-controls">
                                <button className="btn btn-secondary" onClick={toggleCamera}>
                                    {isCameraActive ? <><FiStopCircle /> Pause Camera</> : <><FiPlayCircle /> Start Camera</>}
                                </button>
                                <button
                                    className={`btn ${autoScan ? 'btn-primary' : 'btn-secondary'}`}
                                    onClick={() => setAutoScan(!autoScan)}
                                >
                                    {autoScan ? 'Auto-Scanning...' : 'Start Auto-Scan'}
                                </button>
                            </div>

                            {detecting && <p className="detecting-text">Analyzing frame for plates...</p>}
                        </div>
                    )}

                    {error && (
                        <div className="alert alert-error" style={{ marginTop: 20 }}>
                            <FiAlertCircle /> {error}
                        </div>
                    )}
                </div>

                {/* Result Panel */}
                <div className="panel">
                    <div className="panel-header">
                        <div className="panel-icon" style={{ background: 'rgba(16, 185, 129, 0.12)', color: 'var(--accent-green)' }}>
                            <FiCheck />
                        </div>
                        <div>
                            <div className="panel-title">Detection History</div>
                            <div className="panel-subtitle">Latest registered vehicle</div>
                        </div>
                    </div>

                    {result ? (
                        <div className="fade-in">
                            <div className="alert alert-success">
                                <FiCheck /> Vehicle Registered Successfully!
                            </div>

                            <div className="result-box">
                                <div className="result-item">
                                    <span className="result-label">Vehicle Number</span>
                                    <span className="result-value highlight">{result.vehicle_number}</span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label">Slot Allocated</span>
                                    <span className="result-value highlight">{result.slot_number}</span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label">Entry Time</span>
                                    <span className="result-value">{new Date(result.entry_time).toLocaleString()}</span>
                                </div>
                                {result.confidence && (
                                    <div className="result-item">
                                        <span className="result-label">AI Confidence</span>
                                        <span className="result-value">{(result.confidence * 100).toFixed(1)}%</span>
                                    </div>
                                )}
                            </div>

                            <div className="password-display">
                                <div className="password-label">🔑 Parking Password</div>
                                <div className="password-value">{result.password}</div>
                                <button
                                    className="btn btn-primary btn-sm"
                                    style={{ marginTop: 15 }}
                                    onClick={() => { setResult(null); setAutoScan(true); }}
                                >
                                    Scan Next Vehicle
                                </button>
                            </div>
                        </div>
                    ) : (
                        <div style={{ textAlign: 'center', padding: '60px 20px', color: 'var(--text-muted)' }}>
                            <FiZap style={{ fontSize: 48, marginBottom: 16, opacity: 0.3 }} />
                            <p>Waiting for auto-detection...</p>
                            <p style={{ fontSize: 13, marginTop: 8 }}>Position the vehicle plate in front of the camera</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

export default Entry;

