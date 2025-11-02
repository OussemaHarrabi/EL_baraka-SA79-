import React from 'react';

/**
 * MobileContainer - Wraps app in fixed mobile dimensions
 * Always 375px wide (iPhone SE), centered on desktop
 */
export default function MobileContainer({ children, className = '' }) {
  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-100 to-gray-200 flex items-center justify-center p-0 md:p-4">
      <div className={`
        mobile-container
        w-full md:w-[375px]
        min-h-screen md:min-h-[667px] md:max-h-[90vh]
        bg-white
        md:rounded-3xl
        md:shadow-2xl
        overflow-hidden
        relative
        ${className}
      `}>
        {children}
      </div>
    </div>
  );
}
