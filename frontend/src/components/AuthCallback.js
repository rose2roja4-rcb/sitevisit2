/**
 * AuthCallback Component - Processes Emergent OAuth session_id
 * REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
 */
import { useEffect, useRef } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import axios from 'axios';
import { useAuth } from '../context/AuthContext';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const AuthCallback = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { setAuthUser } = useAuth();
  const hasProcessed = useRef(false);

  useEffect(() => {
    // Prevent double processing in StrictMode
    if (hasProcessed.current) return;
    hasProcessed.current = true;

    const processSession = async () => {
      try {
        // Extract session_id from URL fragment
        const hash = location.hash;
        console.log('Processing OAuth callback, hash:', hash);
        
        const sessionIdMatch = hash.match(/session_id=([^&]+)/);
        
        if (!sessionIdMatch) {
          console.error('No session_id found in URL');
          navigate('/login', { replace: true });
          return;
        }

        const sessionId = sessionIdMatch[1];
        console.log('Extracted session_id:', sessionId.substring(0, 20) + '...');
        
        // Exchange session_id with backend
        console.log('Calling backend /api/auth/session...');
        const response = await axios.post(
          `${API}/auth/session`,
          { session_id: sessionId },
          { withCredentials: true }
        );

        console.log('Backend response:', response.data);

        if (response.data.success && response.data.user) {
          // Update AuthContext with user data
          setAuthUser(response.data.user);
          console.log('User authenticated:', response.data.user.email);
          
          // Navigate to dashboard
          navigate('/dashboard', { replace: true });
        } else {
          throw new Error('Invalid response from auth endpoint');
        }
      } catch (error) {
        console.error('Auth callback error:', error);
        console.error('Error details:', error.response?.data || error.message);
        
        // Show user-friendly error
        const errorMessage = error.response?.data?.detail || 'Authentication failed. Please try again.';
        alert(errorMessage);
        
        navigate('/login', { replace: true });
      }
    };

    processSession();
  }, [navigate, location.hash, setAuthUser]);

  // Minimal loading UI - process silently
  return (
    <div className="min-h-screen bg-slate-50 flex items-center justify-center">
      <div className="text-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-orange-500 mx-auto"></div>
        <p className="mt-4 text-slate-600">Signing you in...</p>
      </div>
    </div>
  );
};

export default AuthCallback;
