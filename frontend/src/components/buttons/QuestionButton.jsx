import React from 'react';

/**
 * QuestionButton - Large button with icon and Tunisian text
 * Used on home page for Mabrouka's questions
 */
export default function QuestionButton({ 
  icon, 
  textAr, 
  onClick,
  color = 'primary'
}) {
  const colorClasses = {
    primary: 'bg-gradient-to-br from-green-50 to-green-100 hover:from-green-100 hover:to-green-200 border-green-200',
    warning: 'bg-gradient-to-br from-orange-50 to-orange-100 hover:from-orange-100 hover:to-orange-200 border-orange-200',
    info: 'bg-gradient-to-br from-blue-50 to-blue-100 hover:from-blue-100 hover:to-blue-200 border-blue-200',
  };

  return (
    <button
      onClick={onClick}
      className={`
        w-full p-6 rounded-2xl border-2
        flex items-center gap-4
        transition-all duration-200
        active:scale-95
        shadow-md hover:shadow-lg
        ${colorClasses[color]}
      `}
    >
      {/* Icon */}
      <div className="text-5xl flex-shrink-0">
        {icon}
      </div>
      
      {/* Text - Arabic only */}
      <div className="flex-1 text-right">
        <p className="text-2xl font-bold text-gray-800" dir="rtl">
          {textAr}
        </p>
      </div>
    </button>
  );
}
