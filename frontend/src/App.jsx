import { BrowserRouter as Router, Routes, Route, NavLink, useNavigate } from 'react-router-dom';
import { FiGrid, FiLogIn, FiLogOut, FiBarChart2, FiUserPlus } from 'react-icons/fi';
import { AuthProvider, useAuth } from './context/AuthContext';
import ProtectedRoute from './components/ProtectedRoute';
import Dashboard from './pages/Dashboard';
import Entry from './pages/Entry';
import Exit from './pages/Exit';
import Analytics from './pages/Analytics';
import Login from './pages/Login';
import Signup from './pages/Signup';

function Navbar() {
    const { user, logout } = useAuth();
    const navigate = useNavigate();

    const handleLogout = () => {
        logout();
        navigate('/login');
    };

    return (
        <nav className="navbar">
            <NavLink to="/" className="navbar-brand">
                <div className="navbar-logo">P</div>
                <span className="navbar-title">Smart Parking AI</span>
            </NavLink>
            <div className="navbar-links">
                {user && (
                    <NavLink to="/" end className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                        <FiGrid /> Dashboard
                    </NavLink>
                )}
                <NavLink to="/entry" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                    <FiLogIn /> Entry
                </NavLink>
                <NavLink to="/exit" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                    <FiLogOut /> Exit
                </NavLink>
                {user && (
                    <>
                        <NavLink to="/analytics" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                            <FiBarChart2 /> Analytics
                        </NavLink>
                        <NavLink to="/signup" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                            <FiUserPlus /> Add User
                        </NavLink>
                    </>
                )}

                <div className="navbar-divider"></div>

                {user ? (
                    <button onClick={handleLogout} className="nav-link logout-btn">
                        <FiLogOut /> Logout
                    </button>
                ) : (
                    <NavLink to="/login" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
                        <FiLogIn /> Login
                    </NavLink>
                )}
            </div>
        </nav>
    );
}

function App() {
    return (
        <AuthProvider>
            <Router>
                <div className="app">
                    <Navbar />
                    <Routes>
                        {/* Public Routes */}
                        <Route path="/entry" element={<Entry />} />
                        <Route path="/exit" element={<Exit />} />
                        <Route path="/login" element={<Login />} />
                        <Route path="/signup" element={<Signup />} />

                        {/* Protected Routes */}
                        <Route path="/" element={
                            <ProtectedRoute>
                                <Dashboard />
                            </ProtectedRoute>
                        } />
                        <Route path="/analytics" element={
                            <ProtectedRoute>
                                <Analytics />
                            </ProtectedRoute>
                        } />
                    </Routes>
                </div>
            </Router>
        </AuthProvider>
    );
}

export default App;
