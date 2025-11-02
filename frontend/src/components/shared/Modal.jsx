import React, { useEffect } from 'react';
import { X } from 'lucide-react';

/**
 * Modal - Clean popup overlay
 */
export default function Modal({ isOpen, onClose, title, children, showClose = true, autoCloseDelay = null }) {
  useEffect(() => {
    if (isOpen && autoCloseDelay) {
      const timer = setTimeout(() => {
        onClose();
      }, autoCloseDelay);
      
      return () => clearTimeout(timer);
    }
  }, [isOpen, autoCloseDelay, onClose]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 animate-fade-in">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-black/50 backdrop-blur-sm"
        onClick={onClose}
      />
      
      {/* Modal Content */}
      <div className="relative bg-white rounded-3xl shadow-2xl max-w-md w-full max-h-[80vh] overflow-y-auto animate-scale-in">
        {/* Header */}
        {(title || showClose) && (
          <div className="flex items-center justify-between p-6 border-b border-gray-200">
            {showClose && (
              <button
                onClick={onClose}
                className="p-2 hover:bg-gray-100 rounded-full transition-colors"
              >
                <X className="w-5 h-5 text-gray-600" />
              </button>
            )}
            
            {title && (
              <h2 className="text-2xl font-bold text-gray-800 flex-1 text-right" dir="rtl">
                {title}
              </h2>
            )}
            
            {showClose && <div className="w-9" />}
          </div>
        )}
        
        {/* Body */}
        <div className="p-6">
          {children}
        </div>
      </div>
    </div>
  );
}
