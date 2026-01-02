/**
 * App.js - Main application with Emergent OAuth routing
 * REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
 */
import { BrowserRouter, Routes, Route, Navigate, useLocation } from "react-router-dom";
import { Toaster } from "./components/ui/sonner";
import { AuthProvider, useAuth } from "./context/AuthContext";
import AuthCallback from "./components/AuthCallback";
import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import AdvanceRequestsPage from "./pages/AdvanceRequestsPage";
import FinalClaimsPage from "./pages/FinalClaimsPage";
import UsersPage from "./pages/UsersPage";
import FederationsPage from "./pages/FederationsPage";
import ProjectSitesPage from "./pages/ProjectSitesPage";
import AIAnalysisPage from "./pages/AIAnalysisPage";
import Layout from "./components/Layout";
import "./App.css";

// Protected route wrapper
const ProtectedRoute = ({ children }) => {
  const { user, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-500"></div>
      </div>
    );
  }
  
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  
  return <Layout>{children}</Layout>;
};

// Public route wrapper - redirects to dashboard if authenticated
const PublicRoute = ({ children }) => {
  const { user, loading } = useAuth();
  
  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-500"></div>
      </div>
    );
  }
  
  if (user) {
    return <Navigate to="/dashboard" replace />;
  }
  
  return children;
};

// Router component that handles session_id detection
function AppRouter() {
  const location = useLocation();
  
  // Check URL fragment for session_id SYNCHRONOUSLY during render
  // This prevents race conditions - process new session_id FIRST before checking existing session
  if (location.hash?.includes('session_id=')) {
    return <AuthCallback />;
  }
  
  return (
    <Routes>
      <Route path="/login" element={<PublicRoute><LoginPage /></PublicRoute>} />
      <Route path="/dashboard" element={<ProtectedRoute><DashboardPage /></ProtectedRoute>} />
      <Route path="/advance-requests" element={<ProtectedRoute><AdvanceRequestsPage /></ProtectedRoute>} />
      <Route path="/final-claims" element={<ProtectedRoute><FinalClaimsPage /></ProtectedRoute>} />
      <Route path="/users" element={<ProtectedRoute><UsersPage /></ProtectedRoute>} />
      <Route path="/federations" element={<ProtectedRoute><FederationsPage /></ProtectedRoute>} />
      <Route path="/project-sites" element={<ProtectedRoute><ProjectSitesPage /></ProtectedRoute>} />
      <Route path="/ai-analysis" element={<ProtectedRoute><AIAnalysisPage /></ProtectedRoute>} />
      <Route path="/" element={<Navigate to="/dashboard" replace />} />
      {/* Catch-all route for any path with session_id in hash */}
      <Route path="*" element={<AuthCallbackOrRedirect />} />
    </Routes>
  );
}

// Component to handle any route that might have session_id in hash
function AuthCallbackOrRedirect() {
  const location = useLocation();
  
  if (location.hash?.includes('session_id=')) {
    return <AuthCallback />;
  }
  
  return <Navigate to="/dashboard" replace />;
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <AppRouter />
      </BrowserRouter>
      <Toaster position="top-right" richColors />
    </AuthProvider>
  );
}

export default App;
