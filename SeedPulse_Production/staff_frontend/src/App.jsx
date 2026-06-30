import { BrowserRouter as Router, Routes, Route, Link, Navigate } from 'react-router-dom';
import { Home, Users, MessageSquare, Database, Settings, LogOut, Sprout } from 'lucide-react';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import './index.css';

// Placeholder Pages
const Communications = () => <div className="p-6"><h2>Internal Communications Hub</h2></div>;
const CRM = () => <div className="p-6"><h2>Customer Portal Management</h2></div>;

const Sidebar = () => {
  const { logout } = useAuth();
  
  return (
    <div className="w-64 bg-green-800 text-white min-h-screen flex flex-col">
      <div className="p-6 text-2xl font-bold border-b border-green-700 flex items-center gap-3">
        <Sprout size={28} /> SeedPulse
      </div>
      <nav className="flex-1 p-4 space-y-2">
        <Link to="/" className="flex items-center gap-3 p-3 rounded-lg hover:bg-green-700 transition">
          <Home size={20} /> Dashboard
        </Link>
        <Link to="/comms" className="flex items-center gap-3 p-3 rounded-lg hover:bg-green-700 transition">
          <MessageSquare size={20} /> Communications
        </Link>
        <Link to="/crm" className="flex items-center gap-3 p-3 rounded-lg hover:bg-green-700 transition">
          <Users size={20} /> CRM
        </Link>
        <Link to="/data" className="flex items-center gap-3 p-3 rounded-lg hover:bg-green-700 transition">
          <Database size={20} /> Market Data
        </Link>
        <Link to="/settings" className="flex items-center gap-3 p-3 rounded-lg hover:bg-green-700 transition">
          <Settings size={20} /> Settings
        </Link>
      </nav>
      <div className="p-4 border-t border-green-700">
        <button onClick={logout} className="flex items-center gap-3 p-3 w-full rounded-lg hover:bg-red-600 transition text-red-100">
          <LogOut size={20} /> Logout
        </button>
      </div>
    </div>
  );
};

const ProtectedRoute = ({ children }) => {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" />;
  
  return (
    <div className="flex min-h-screen bg-gray-50">
      <Sidebar />
      <main className="flex-1 bg-white shadow-lg m-4 rounded-xl overflow-hidden overflow-y-auto">
        {children}
      </main>
    </div>
  );
};

function AppRoutes() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="/comms" element={<ProtectedRoute><Communications /></ProtectedRoute>} />
      <Route path="/crm" element={<ProtectedRoute><CRM /></ProtectedRoute>} />
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
}

function App() {
  return (
    <AuthProvider>
      <Router>
        <AppRoutes />
      </Router>
    </AuthProvider>
  );
}

export default App;
