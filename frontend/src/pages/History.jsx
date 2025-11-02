import React, { useState, useEffect } from 'react';
import MobileContainer from '../components/layout/MobileContainer';
import Header from '../components/layout/Header';
import BottomNav from '../components/layout/BottomNav';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import irrigationService from '../services/irrigationService';

/**
 * History Page - Past irrigation events
 */
export default function History() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all'); // all, week, month

  useEffect(() => {
    fetchHistory();
  }, []);

  const fetchHistory = async () => {
    try {
      const data = await irrigationService.getHistory(50);
      setHistory(data.events || data || []);
    } catch (error) {
      console.error('Error fetching history:', error);
      // Use mock data on error
      const mockHistory = [];
      for (let i = 0; i < 10; i++) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        mockHistory.push({
          id: i + 1,
          started_at: date.toISOString(),
          created_at: date.toISOString(),
          water_liters: 100 + (i * 10),
          duration_minutes: 25 + (i * 2),
          status: i === 0 ? 'active' : 'completed',
          trigger_type: i % 2 === 0 ? 'manual' : 'automatic'
        });
      }
      setHistory(mockHistory);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <MobileContainer>
        <Header title="سجل الري" />
        <LoadingSpinner text="جاري تحميل السجل..." />
        <BottomNav />
      </MobileContainer>
    );
  }

  const getFilteredHistory = () => {
    if (filter === 'all') return history;
    
    const now = new Date();
    const filterDate = new Date();
    
    if (filter === 'week') {
      filterDate.setDate(now.getDate() - 7);
    } else if (filter === 'month') {
      filterDate.setMonth(now.getMonth() - 1);
    }
    
    return history.filter(event => {
      const eventDate = new Date(event.started_at || event.created_at);
      return eventDate >= filterDate;
    });
  };

  const filteredHistory = getFilteredHistory();

  // Calculate stats
  const totalWater = filteredHistory.reduce((sum, event) => sum + (event.water_liters || 0), 0);
  const totalEvents = filteredHistory.length;
  const avgWater = totalEvents > 0 ? Math.round(totalWater / totalEvents) : 0;

  const formatDate = (dateString) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffDays = Math.floor((now - date) / (1000 * 60 * 60 * 24));
    
    if (diffDays === 0) return 'اليوم';
    if (diffDays === 1) return 'البارح';
    if (diffDays === 2) return 'قبل يومين';
    if (diffDays < 7) return `قبل ${diffDays} أيام`;
    
    return date.toLocaleDateString('ar-TN', { month: 'long', day: 'numeric' });
  };

  const formatTime = (dateString) => {
    const date = new Date(dateString);
    return date.toLocaleTimeString('ar-TN', { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <MobileContainer>
      <Header title="سجل الري" />
      
      <div className="p-4 pb-24 space-y-4 overflow-y-auto" style={{ maxHeight: 'calc(100vh - 140px)' }}>
        
        {/* Stats Cards */}
        <div className="grid grid-cols-3 gap-3">
          <div className="bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl p-4 text-center">
            <div className="text-3xl mb-2">💧</div>
            <p className="text-xs text-gray-600 mb-1" dir="rtl">مجموع الماء</p>
            <p className="text-lg font-bold text-gray-800" dir="rtl">
              {totalWater} لتر
            </p>
          </div>
          <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-xl p-4 text-center">
            <div className="text-3xl mb-2">🔢</div>
            <p className="text-xs text-gray-600 mb-1" dir="rtl">عدد المرات</p>
            <p className="text-lg font-bold text-gray-800">
              {totalEvents}
            </p>
          </div>
          <div className="bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl p-4 text-center">
            <div className="text-3xl mb-2">📊</div>
            <p className="text-xs text-gray-600 mb-1" dir="rtl">المعدل</p>
            <p className="text-lg font-bold text-gray-800" dir="rtl">
              {avgWater} لتر
            </p>
          </div>
        </div>

        {/* Filter Buttons */}
        <div className="flex gap-2 bg-gray-100 p-2 rounded-xl">
          {[
            { id: 'all', label: 'الكل' },
            { id: 'week', label: 'الأسبوع' },
            { id: 'month', label: 'الشهر' }
          ].map((btn) => (
            <button
              key={btn.id}
              onClick={() => setFilter(btn.id)}
              className={`
                flex-1 py-2 rounded-lg font-medium transition-all
                ${filter === btn.id
                  ? 'bg-white text-green-600 shadow'
                  : 'text-gray-600 hover:text-gray-800'
                }
              `}
              dir="rtl"
            >
              {btn.label}
            </button>
          ))}
        </div>

        {/* History List */}
        {filteredHistory.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-6xl mb-4">📭</div>
            <p className="text-xl text-gray-600" dir="rtl">
              ما فماش سجل للري
            </p>
          </div>
        ) : (
          <div className="space-y-3">
            {filteredHistory.map((event, index) => (
              <div
                key={event.id || index}
                className="bg-white rounded-2xl p-5 shadow-md border-2 border-gray-100"
              >
                <div className="flex items-start gap-4">
                  {/* Icon */}
                  <div className="text-4xl flex-shrink-0">
                    {event.status === 'completed' ? '✅' : 
                     event.status === 'active' ? '💧' : 
                     event.status === 'cancelled' ? '❌' : '⏸️'}
                  </div>

                  {/* Content */}
                  <div className="flex-1 text-right">
                    {/* Date & Time */}
                    <div className="flex items-center justify-between mb-2">
                      <div className="text-sm text-gray-500">
                        {formatTime(event.started_at || event.created_at)}
                      </div>
                      <div className="text-lg font-bold text-gray-800" dir="rtl">
                        {formatDate(event.started_at || event.created_at)}
                      </div>
                    </div>

                    {/* Details */}
                    <div className="grid grid-cols-2 gap-2 mb-3">
                      <div className="bg-blue-50 rounded-lg p-2">
                        <p className="text-xs text-gray-600 mb-1" dir="rtl">الماء</p>
                        <p className="text-base font-bold text-gray-800" dir="rtl">
                          {event.water_liters || event.actual_water_liters || 0} لتر
                        </p>
                      </div>
                      <div className="bg-green-50 rounded-lg p-2">
                        <p className="text-xs text-gray-600 mb-1" dir="rtl">المدة</p>
                        <p className="text-base font-bold text-gray-800" dir="rtl">
                          {event.duration_minutes || 0} دقيقة
                        </p>
                      </div>
                    </div>

                    {/* Trigger Type */}
                    <div className="flex items-center gap-2">
                      <span className="text-lg">
                        {event.trigger_type === 'manual' ? '👤' : 
                         event.trigger_type === 'scheduled' ? '⏰' : '🤖'}
                      </span>
                      <span className="text-sm text-gray-600" dir="rtl">
                        {event.trigger_type === 'manual' ? 'يدوي' : 
                         event.trigger_type === 'scheduled' ? 'مجدول' : 'تلقائي'}
                      </span>
                    </div>

                    {/* Status Badge */}
                    {event.status && (
                      <div className="mt-2">
                        <span className={`
                          inline-block px-3 py-1 rounded-full text-xs font-medium
                          ${event.status === 'completed' ? 'bg-green-100 text-green-700' :
                            event.status === 'active' ? 'bg-blue-100 text-blue-700' :
                            event.status === 'cancelled' ? 'bg-red-100 text-red-700' :
                            'bg-gray-100 text-gray-700'}
                        `} dir="rtl">
                          {event.status === 'completed' ? 'مكمل' :
                           event.status === 'active' ? 'شغال' :
                           event.status === 'cancelled' ? 'ملغي' : event.status}
                        </span>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Tips */}
        <div className="bg-gradient-to-br from-yellow-50 to-yellow-100 border-2 border-yellow-200 rounded-2xl p-5">
          <div className="flex items-start gap-3">
            <div className="text-3xl">💡</div>
            <div className="flex-1 text-right">
              <h4 className="text-lg font-bold text-gray-800 mb-2" dir="rtl">
                هل تعلم؟
              </h4>
              <p className="text-gray-700" dir="rtl">
                الري المنتظم يساعد النباتات على النمو بشكل أفضل. حاول السقي في نفس الأوقات كل يوم.
              </p>
            </div>
          </div>
        </div>
      </div>

      <BottomNav />
    </MobileContainer>
  );
}
