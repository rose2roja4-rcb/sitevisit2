/**
 * LoginPage - Initiates Emergent Google OAuth flow
 * REMINDER: DO NOT HARDCODE THE URL, OR ADD ANY FALLBACKS OR REDIRECT URLS, THIS BREAKS THE AUTH
 */
import { useAuth } from '../context/AuthContext';
import { motion } from 'framer-motion';
import { Building2, MapPin, Users, TrendingUp } from 'lucide-react';
import { Button } from '../components/ui/button';

const LoginPage = () => {
  const { loginWithGoogle } = useAuth();

  const features = [
    { icon: Building2, title: 'Site Visit Management', desc: 'Track all site visits seamlessly' },
    { icon: MapPin, title: 'Project Tracking', desc: 'Monitor multiple project sites' },
    { icon: Users, title: 'Team Performance', desc: 'AI-powered analytics & insights' },
    { icon: TrendingUp, title: 'Expense Control', desc: 'Streamlined claim processing' },
  ];

  return (
    <div className="min-h-screen flex">
      {/* Left side - Branding */}
      <div className="hidden lg:flex lg:w-1/2 relative overflow-hidden">
        <div 
          className="absolute inset-0 bg-cover bg-center"
          style={{ 
            backgroundImage: `url('https://images.unsplash.com/photo-1686676104932-3d7b6bbaef52?crop=entropy&cs=srgb&fm=jpg&ixid=M3w3NTY2Nzh8MHwxfHNlYXJjaHwxfHxtb2Rlcm4lMjBvZmZpY2UlMjBidWlsZGluZyUyMGFyY2hpdGVjdHVyZSUyMGdsYXNzfGVufDB8fHx8MTc2NzIwMTMxMHww&ixlib=rb-4.1.0&q=85')` 
          }}
        />
        <div className="absolute inset-0 bg-gradient-to-br from-slate-900/95 via-slate-900/85 to-slate-900/75" />
        
        <div className="relative z-10 flex flex-col justify-between p-12 text-white">
          {/* Logo */}
          <div>
            <div className="flex items-center gap-4">
              <div className="w-12 h-12 bg-orange-500 rounded-xl flex items-center justify-center font-bold text-2xl font-heading">
                M
              </div>
              <div>
                <h1 className="font-heading font-bold text-3xl tracking-tight">MANIFEST</h1>
                <p className="text-sm text-orange-400 uppercase tracking-widest">Seeing is Believing</p>
              </div>
            </div>
          </div>

          {/* Features */}
          <div className="space-y-6">
            <motion.h2 
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.2 }}
              className="font-heading text-4xl font-bold leading-tight"
            >
              AI-Powered Site Visit<br />Management System
            </motion.h2>
            <motion.p 
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="text-lg text-slate-300 max-w-md"
            >
              Streamline your real estate marketing operations with intelligent expense tracking and team analytics.
            </motion.p>

            <div className="grid grid-cols-2 gap-4 mt-8">
              {features.map((feature, index) => {
                const Icon = feature.icon;
                return (
                  <motion.div
                    key={feature.title}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: 0.4 + index * 0.1 }}
                    className="p-4 rounded-xl bg-white/5 border border-white/10 backdrop-blur-sm"
                  >
                    <Icon className="w-6 h-6 text-orange-400 mb-2" />
                    <h3 className="font-medium text-sm">{feature.title}</h3>
                    <p className="text-xs text-slate-400 mt-1">{feature.desc}</p>
                  </motion.div>
                );
              })}
            </div>
          </div>

          {/* Footer */}
          <div className="text-sm text-slate-400">
            <p>© 2025 BBEST REALTY. All rights reserved.</p>
          </div>
        </div>
      </div>

      {/* Right side - Login */}
      <div className="flex-1 flex items-center justify-center p-8 bg-slate-50">
        <motion.div 
          initial={{ opacity: 0, scale: 0.95 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.4 }}
          className="w-full max-w-md"
        >
          {/* Mobile Logo */}
          <div className="lg:hidden mb-8 text-center">
            <div className="flex items-center justify-center gap-3 mb-2">
              <div className="w-10 h-10 bg-orange-500 rounded-lg flex items-center justify-center font-bold text-xl text-white font-heading">
                M
              </div>
              <div className="text-left">
                <h1 className="font-heading font-bold text-2xl text-slate-900">MANIFEST</h1>
                <p className="text-[10px] text-orange-500 uppercase tracking-widest">Seeing is Believing</p>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-2xl shadow-xl border border-slate-200 p-8">
            <div className="text-center mb-8">
              <h2 className="font-heading text-2xl font-bold text-slate-900 mb-2">Welcome Back</h2>
              <p className="text-slate-500">Sign in to access your dashboard</p>
            </div>

            <div className="flex justify-center" data-testid="google-login-container">
              <Button
                onClick={loginWithGoogle}
                variant="outline"
                size="lg"
                className="w-full flex items-center justify-center gap-3 py-6 text-base font-medium border-2 hover:bg-slate-50 transition-all"
              >
                <svg className="w-5 h-5" viewBox="0 0 24 24">
                  <path
                    fill="#4285F4"
                    d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
                  />
                  <path
                    fill="#34A853"
                    d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
                  />
                  <path
                    fill="#FBBC05"
                    d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
                  />
                  <path
                    fill="#EA4335"
                    d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
                  />
                </svg>
                Sign in with Google
              </Button>
            </div>

            <div className="mt-8 pt-6 border-t border-slate-100">
              <p className="text-center text-xs text-slate-400">
                By signing in, you agree to our Terms of Service and Privacy Policy
              </p>
            </div>
          </div>

          <p className="text-center text-sm text-slate-500 mt-6">
            Need help? Contact{' '}
            <a href="mailto:support@bbestrealty.com" className="text-orange-500 hover:underline">
              support@bbestrealty.com
            </a>
          </p>
        </motion.div>
      </div>
    </div>
  );
};

export default LoginPage;
