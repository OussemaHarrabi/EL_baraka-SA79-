import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';

/**
 * BottomNav - Fixed bottom navigation with 4 main tabs
 */
export default function BottomNav() {
  const navigate = useNavigate();
  const location = useLocation();

  const tabs = [
    { 
      id: 'home', 
      icon: '🏠', 
      label: 'البيت', 
      path: '/' 
    },
    { 
      id: 'irrigation', 
      icon: '💧', 
      label: 'الري', 
      path: '/irrigation' 
    },
    { 
      id: 'predictions', 
      icon: '📅', 
      label: 'الأسبوع', 
      path: '/predictions' 
    },
    { 
      id: 'history', 
      icon: '📊', 
      label: 'التاريخ', 
      path: '/history' 
    },
  ];

  return (
    <nav className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 shadow-lg z-50 md:max-w-[375px] md:mx-auto md:rounded-b-3xl">
      <div className="flex justify-around items-center h-16">
        {tabs.map((tab) => {
          const isActive = location.pathname === tab.path;
          
          return (
            <button
              key={tab.id}
              onClick={() => navigate(tab.path)}
              className={`
                flex flex-col items-center justify-center flex-1 h-full
                transition-all duration-200
                ${isActive 
                  ? 'text-green-600 scale-110' 
                  : 'text-gray-400 hover:text-gray-600'
                }
              `}
            >
              <span className="text-2xl mb-1">{tab.icon}</span>
              <span className="text-xs font-medium">{tab.label}</span>
            </button>
          );
        })}
      </div>
    </nav>
  );
}
