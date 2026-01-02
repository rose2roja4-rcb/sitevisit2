/**
 * AuthContext - Manages authentication state with Emergent OAuth
 * REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
 */
import { createContext, useContext, useState, useEffect } from 'react';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const AuthContext = createContext(null);

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  // Check existing session on mount
  useEffect(() => {
    const checkAuth = async () => {
      // Skip initial auth check if there's a session_id in the URL
      // The AuthCallback component will handle processing it
      if (window.location.hash?.includes('session_id=')) {
        setLoading(false);
        return;
      }
      
      try {
        const response = await axios.get(`${API}/auth/me`, {
          withCredentials: true
        });
        setUser(response.data);
      } catch (error) {
        // Not authenticated - that's okay
        console.log('Not authenticated');
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    checkAuth();
  }, []);

  // Initiate Google login via Emergent OAuth
  const loginWithGoogle = () => {
    // REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
    const redirectUrl = window.location.origin + '/dashboard';
    window.location.href = `https://auth.emergentagent.com/?redirect=${encodeURIComponent(redirectUrl)}`;
  };

  // Set user after successful OAuth callback
  const setAuthUser = (userData) => {
    setUser(userData);
  };

  // Logout
  const logout = async () => {
    try {
      await axios.post(`${API}/auth/logout`, {}, {
        withCredentials: true
      });
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      setUser(null);
    }
  };

  // Role checks
  const value = {
    user,
    loading,
    loginWithGoogle,
    setAuthUser,
    logout,
    isAuthenticated: !!user,
    isAdmin: user?.role === 'System Admin',
    isLeadership: ['CEO', 'Marketing Head', 'Federation President'].includes(user?.role),
    isFinance: ['Finance & Accounts Head', 'Finance & Accounts Executive'].includes(user?.role),
    isRBOHead: user?.role === 'RBO Head',
    isSiteMgmtHead: user?.role === 'Site Management Dept Head',
    isProjectSiteManager: user?.role === 'Project Site Manager',
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};
