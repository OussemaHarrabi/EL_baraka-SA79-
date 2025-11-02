import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight } from 'lucide-react';

/**
 * Header - Top bar with back button and title
 */
export default function Header({ title, subtitle, showBack = false, onBack }) {
  const navigate = useNavigate();
  const userName = localStorage.getItem('user_name');

  const handleBack = () => {
    if (onBack) {
      onBack();
    } else {
      navigate(-1);
    }
  };

  return (
    <header className="bg-gradient-to-r from-green-500 to-green-600 text-white px-4 py-4 shadow-lg">
      <div className="flex items-center justify-between">
        {/* Back Button (RTL - on right side) */}
        {showBack && (
          <button
            onClick={handleBack}
            className="p-2 hover:bg-white/20 rounded-full transition-colors"
            aria-label="رجوع"
          >
            <ArrowRight className="w-6 h-6" />
          </button>
        )}

        {/* Title */}
        <div className={`flex-1 ${showBack ? 'text-center' : 'text-right'}`}>
          <h1 className="text-2xl font-bold" dir="rtl">
            {title}
          </h1>
          {subtitle && (
            <p className="text-green-100 text-sm mt-1">
              {subtitle}
            </p>
          )}
          {!subtitle && userName && (
            <p className="text-green-100 text-sm mt-1" dir="rtl">
              مرحبا {userName} 👋
            </p>
          )}
        </div>

        {/* Spacer for centering when back button exists */}
        {showBack && <div className="w-10" />}
      </div>
    </header>
  );
}
