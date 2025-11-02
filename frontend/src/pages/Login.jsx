import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Login Page - Simple name-based login
 * User enters their name and gets access
 */
export default function Login() {
  const [name, setName] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  // Check if already logged in
  React.useEffect(() => {
    const userName = localStorage.getItem('user_name');
    if (userName) {
      navigate('/home', { replace: true });
    }
  }, [navigate]);

  const handleLogin = async (e) => {
    e.preventDefault();
    
    if (!name.trim()) {
      return;
    }

    setLoading(true);
    
    try {
      // Call backend login endpoint
      const response = await axios.post(`${API_BASE_URL}/api/auth1/login`, {
        name: name.trim()
      });
      
      // Store user info
      if (response.data) {
        localStorage.setItem('user_name', name.trim());
        if (response.data.access_token) {
          localStorage.setItem('auth_token', response.data.access_token);
        }
        
        // Navigate to home
        navigate('/home');
      }
    } catch (error) {
      console.error('Login error:', error);
      // Even if error, let them in (hackathon mode)
      localStorage.setItem('user_name', name.trim());
      navigate('/home');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-400 via-green-500 to-green-600 flex items-center justify-center p-4">
      <div className="w-full max-w-md md:w-[375px] bg-white rounded-3xl shadow-2xl p-8">
        {/* Logo/Icon */}
        <div className="text-center mb-8">
          <div className="text-7xl mb-4">🌾✨</div>
          <h1 className="text-4xl font-bold text-gray-800 mb-2" dir="rtl">
            البركة
          </h1>
          <p className="text-lg text-gray-600" dir="rtl">
            نظام الري الذكي
          </p>
        </div>

        {/* Login Form */}
        <form onSubmit={handleLogin} className="space-y-6">
          <div>
            <label className="block text-right text-lg font-medium text-gray-700 mb-2" dir="rtl">
              شنوة اسمك؟
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="مبروكة"
              className="w-full px-4 py-4 text-lg text-right border-2 border-gray-300 rounded-xl focus:border-green-500 focus:outline-none transition-colors"
              dir="rtl"
              autoFocus
            />
          </div>

          <button
            type="submit"
            disabled={!name.trim() || loading}
            className={`
              w-full py-4 rounded-xl text-xl font-bold text-white
              transition-all duration-200
              ${!name.trim() || loading
                ? 'bg-gray-300 cursor-not-allowed'
                : 'bg-gradient-to-r from-green-500 to-green-600 hover:from-green-600 hover:to-green-700 active:scale-95 shadow-lg'
              }
            `}
            dir="rtl"
          >
            {loading ? 'جاري الدخول...' : 'ادخل'}
          </button>
        </form>

        {/* Quick Access Buttons */}
        <div className="mt-6 pt-6 border-t border-gray-200">
          <p className="text-center text-sm text-gray-500 mb-3" dir="rtl">
            دخول سريع
          </p>
          <div className="grid grid-cols-2 gap-3">
            {['مبروكة', 'فاطمة', 'محمد', 'علي'].map((quickName) => (
              <button
                key={quickName}
                onClick={() => setName(quickName)}
                className="px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg text-gray-700 transition-colors"
                dir="rtl"
              >
                {quickName}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
