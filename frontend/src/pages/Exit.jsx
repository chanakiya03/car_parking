import { useState } from 'react';
import { FiLogOut, FiDollarSign, FiClock, FiCheck, FiAlertCircle, FiCreditCard } from 'react-icons/fi';
import API from '../api';

function Exit() {
    const [vehicleNumber, setVehicleNumber] = useState('');
    const [password, setPassword] = useState('');
    const [loading, setLoading] = useState(false);
    const [result, setResult] = useState(null);
    const [error, setError] = useState('');
    const [paymentStatus, setPaymentStatus] = useState(''); // '', 'processing', 'success', 'failed'
    const [qrData, setQrData] = useState(null); // { qr_id, image_url }
    const [verifying, setVerifying] = useState(false);

    const handleExit = async (e) => {
        e.preventDefault();
        if (!vehicleNumber.trim() || !password.trim()) return;

        setLoading(true);
        setError('');
        setResult(null);
        setPaymentStatus('');

        try {
            const res = await API.post('/exit/', {
                vehicle_number: vehicleNumber.trim(),
                password: password.trim(),
            });
            setResult(res.data);
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to process exit');
        } finally {
            setLoading(false);
        }
    };

    const handlePayment = async () => {
        if (!result) return;
        setPaymentStatus('processing');

        try {
            // Create Razorpay order
            const orderRes = await API.post('/payment/create/', {
                vehicle_id: result.vehicle_id,
                amount: result.amount,
            });

            const options = {
                key: orderRes.data.key_id,
                amount: orderRes.data.amount_paise,
                currency: orderRes.data.currency,
                name: 'Smart Parking AI',
                description: `Parking fee for ${result.vehicle_number}`,
                order_id: orderRes.data.order_id,
                handler: async function (response) {
                    try {
                        await API.post('/payment/verify/', {
                            razorpay_order_id: response.razorpay_order_id,
                            razorpay_payment_id: response.razorpay_payment_id,
                            razorpay_signature: response.razorpay_signature,
                            vehicle_id: result.vehicle_id,
                        });
                        setPaymentStatus('success');
                    } catch {
                        setPaymentStatus('failed');
                    }
                },
                prefill: {
                    name: 'Vehicle Owner',
                    email: 'parking@example.com',
                    contact: '9876543210'
                },
                theme: { color: '#00d4ff' },
                config: {
                    display: {
                        blocks: {
                            upi: {
                                name: 'Pay via UPI or QR Code',
                                instruments: [
                                    {
                                        method: 'upi',
                                        protocols: ['vpa', 'qr']
                                    }
                                ]
                            }
                        },
                        sequence: ['block.upi', 'block.other'],
                        preferences: {
                            show_default_blocks: true
                        }
                    }
                }
            };

            if (window.Razorpay) {
                const rzp = new window.Razorpay(options);
                rzp.open();
            } else {
                setError('Razorpay SDK failed to load. Please check your internet connection or try again.');
                setPaymentStatus('failed');
            }
        } catch (err) {
            setPaymentStatus('failed');
            setError(err.response?.data?.error || 'Payment failed');
        }
    };

    const handleShowQR = async () => {
        if (!result) return;
        setLoading(true);
        setError('');
        setQrData(null);

        try {
            const res = await API.post('/payment/qr/create/', {
                vehicle_id: result.vehicle_id,
                amount: result.amount,
            });
            setQrData(res.data);
            setPaymentStatus('processing');
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to generate QR code');
        } finally {
            setLoading(false);
        }
    };

    const handleVerifyQR = async () => {
        if (!qrData || !result) return;
        setVerifying(true);
        setError('');

        try {
            const res = await API.post('/payment/qr/verify/', {
                qr_id: qrData.qr_id,
                vehicle_id: result.vehicle_id,
            });

            if (res.data.status === 'COMPLETED') {
                setPaymentStatus('success');
                setQrData(null);
            } else {
                setError('Payment not detected yet. Please scan and pay first.');
            }
        } catch (err) {
            setError(err.response?.data?.error || 'Verification failed');
        } finally {
            setVerifying(false);
        }
    };

    const formatDuration = (minutes) => {
        const hrs = Math.floor(minutes / 60);
        const mins = minutes % 60;
        if (hrs > 0) return `${hrs}h ${mins}m`;
        return `${mins}m`;
    };

    return (
        <div className="page fade-in">
            <div className="page-header">
                <h1 className="page-title">Vehicle Exit</h1>
                <p className="page-subtitle">Process vehicle exit and payment</p>
            </div>

            <div className="grid-2">
                {/* Exit Form */}
                <div className="panel">
                    <div className="panel-header">
                        <div className="panel-icon" style={{ background: 'rgba(239, 68, 68, 0.12)', color: 'var(--accent-red)' }}>
                            <FiLogOut />
                        </div>
                        <div>
                            <div className="panel-title">Exit Verification</div>
                            <div className="panel-subtitle">Enter vehicle number and parking password</div>
                        </div>
                    </div>

                    <form onSubmit={handleExit}>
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
                        <div className="form-group">
                            <label className="form-label">Parking Password</label>
                            <input
                                type="text"
                                className="form-input"
                                placeholder="Enter your parking password"
                                value={password}
                                onChange={(e) => setPassword(e.target.value)}
                                required
                                style={{ fontFamily: "'Courier New', monospace", letterSpacing: 3 }}
                            />
                        </div>
                        <button type="submit" className="btn btn-danger btn-lg" disabled={loading} style={{ width: '100%' }}>
                            {loading ? 'Processing...' : <><FiLogOut /> Process Exit</>}
                        </button>
                    </form>

                    {error && (
                        <div className="alert alert-error" style={{ marginTop: 20 }}>
                            <FiAlertCircle /> {error}
                        </div>
                    )}
                </div>

                {/* Bill & Payment */}
                <div className="panel">
                    <div className="panel-header">
                        <div className="panel-icon" style={{ background: 'rgba(16, 185, 129, 0.12)', color: 'var(--accent-green)' }}>
                            <FiDollarSign />
                        </div>
                        <div>
                            <div className="panel-title">Billing & Payment</div>
                            <div className="panel-subtitle">Parking fee calculation</div>
                        </div>
                    </div>

                    {result ? (
                        <div className="fade-in">
                            <div className="result-box">
                                <div className="result-item">
                                    <span className="result-label">Vehicle Number</span>
                                    <span className="result-value highlight">{result.vehicle_number}</span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label">Slot</span>
                                    <span className="result-value">{result.slot_number}</span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label">Entry Time</span>
                                    <span className="result-value">{new Date(result.entry_time).toLocaleString()}</span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label">Exit Time</span>
                                    <span className="result-value">{new Date(result.exit_time).toLocaleString()}</span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label"><FiClock /> Duration</span>
                                    <span className="result-value highlight">{formatDuration(result.duration_minutes)}</span>
                                </div>
                                <div className="result-item" style={{ borderBottom: 'none', paddingTop: 16 }}>
                                    <span className="result-label" style={{ fontSize: 16 }}>Total Amount</span>
                                    <span className="result-value amount">₹{result.amount}</span>
                                </div>
                            </div>

                            {/* Payment Button */}
                            {paymentStatus === 'success' ? (
                                <div className="alert alert-success" style={{ marginTop: 20 }}>
                                    <FiCheck /> Payment successful! Vehicle exit completed.
                                </div>
                            ) : paymentStatus === 'failed' ? (
                                <div className="alert alert-error" style={{ marginTop: 20 }}>
                                    <FiAlertCircle /> Payment failed. Please try again.
                                </div>
                            ) : (
                                <button
                                    className="btn btn-success btn-lg"
                                    onClick={handlePayment}
                                    disabled={paymentStatus === 'processing'}
                                    style={{ width: '100%', marginTop: 20 }}
                                >
                                    {paymentStatus === 'processing' ? 'Processing Payment...' : (
                                        <><FiCreditCard /> Pay ₹{result.amount} via Razorpay</>
                                    )}
                                </button>
                            )}

                            {/* Standalone QR Display */}
                            {qrData && (
                                <div className="qr-container fade-in" style={{
                                    marginTop: 24,
                                    padding: 20,
                                    background: 'white',
                                    borderRadius: 16,
                                    textAlign: 'center',
                                    border: '1px solid #e2e8f0'
                                }}>
                                    <div style={{ color: '#1a202c', fontWeight: 600, marginBottom: 12 }}>
                                        Scan to Pay ₹{result.amount}
                                    </div>
                                    {qrData.warning && (
                                        <div style={{
                                            background: '#fffbeb',
                                            color: '#92400e',
                                            fontSize: 11,
                                            padding: '8px 12px',
                                            borderRadius: 8,
                                            marginBottom: 12,
                                            border: '1px solid #fef3c7',
                                            lineHeight: 1.4
                                        }}>
                                            ⚠️ {qrData.warning}
                                        </div>
                                    )}
                                    <img
                                        src={qrData.image_url}
                                        alt="UPI QR Code"
                                        style={{ width: 200, height: 200, marginBottom: 16 }}
                                    />
                                    <div style={{ color: '#64748b', fontSize: 13, marginBottom: 16 }}>
                                        Powered by Razorpay Standalone QR
                                    </div>
                                    <button
                                        className="btn btn-primary"
                                        onClick={handleVerifyQR}
                                        disabled={verifying}
                                        style={{ width: '100%' }}
                                    >
                                        {verifying ? 'Verifying...' : 'I Have Paid'}
                                    </button>
                                </div>
                            )}

                            {/* Show QR Button */}
                            {!qrData && paymentStatus !== 'success' && (
                                <button
                                    className="btn btn-outline"
                                    onClick={handleShowQR}
                                    disabled={loading}
                                    style={{ width: '100%', marginTop: 12, border: '1px dashed var(--accent-primary)' }}
                                >
                                    <FiCreditCard /> Alternative: Show Standalone QR
                                </button>
                            )}

                            <div style={{ textAlign: 'center', marginTop: 12, fontSize: 12, color: 'var(--text-muted)' }}>
                                Rate: ₹20/hour (minimum 1 hour)
                            </div>
                        </div>
                    ) : (
                        <div style={{ textAlign: 'center', padding: '60px 20px', color: 'var(--text-muted)' }}>
                            <FiDollarSign style={{ fontSize: 48, marginBottom: 16, opacity: 0.3 }} />
                            <p>No exit processed yet</p>
                            <p style={{ fontSize: 13, marginTop: 8 }}>Process an exit to see billing details</p>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}

export default Exit;
