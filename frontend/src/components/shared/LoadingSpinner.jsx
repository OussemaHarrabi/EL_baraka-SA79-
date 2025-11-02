import React from 'react';

/**
 * LoadingSpinner - Loading indicator with Tunisian text
 */
export default function LoadingSpinner({ size = 'md', text = 'جاري التحميل...' }) {
  const sizes = {
    sm: 'w-6 h-6',
    md: 'w-12 h-12',
    lg: 'w-16 h-16',
  };

  return (
    <div className="flex flex-col items-center justify-center p-8">
      <div className={`${sizes[size]} border-4 border-green-200 border-t-green-600 rounded-full animate-spin`} />
      {text && (
        <p className="mt-4 text-gray-600 text-lg" dir="rtl">
          {text}
        </p>
      )}
    </div>
  );
}
