import React, { useState, useEffect } from 'react';
import MobileContainer from '../components/layout/MobileContainer';
import Header from '../components/layout/Header';
import BottomNav from '../components/layout/BottomNav';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import irrigationService from '../services/irrigationService';

/**
 * Weekly Predictions Page - 7-day irrigation forecast
 */
export default function WeeklyPredictions() {
  const [predictions, setPredictions] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPredictions();
  }, []);

  const fetchPredictions = async () => {
    try {
      const data = await irrigationService.getPredictWeek();
      setPredictions(data);
    } catch (error) {
      console.error('Error fetching predictions:', error);
      // Use mock data on error
      const mockDays = ['السبت', 'الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة'];
      const mockPredictions = mockDays.map((day, index) => ({
        day_tn: day,
        action: index % 3 === 0 ? 'IRRIGATE' : 'WAIT',
        action_tn: index % 3 === 0 ? 'سقّي' : 'ما تسقيش',
        reason_tn: index % 3 === 0 ? 'التربة ناشفة، لازم نسقيو' : 'التربة مازالت رطبة',
        water_liters: index % 3 === 0 ? 100 + (index * 10) : 0,
        optimal_time_tn: 'الصباح الباكر',
        temperature: 25 + index,
        rain_probability: index * 5
      }));
      
      setPredictions({
        summary_tn: 'هالأسبوع لازم نسقيو 3 مرات. الجو مليح والنباتات تكبر مليح.',
        total_water_liters: 360,
        predictions: mockPredictions
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <MobileContainer>
        <Header title="توقعات الأسبوع" />
        <LoadingSpinner text="جاري تحميل التوقعات..." />
        <BottomNav />
      </MobileContainer>
    );
  }

  const getDayIcon = (action) => {
    if (action === 'IRRIGATE') return '💧';
    if (action === 'WAIT') return '⏸️';
    return '✅';
  };

  const getDayColor = (action) => {
    if (action === 'IRRIGATE') return 'from-blue-50 to-blue-100 border-blue-200';
    if (action === 'WAIT') return 'from-gray-50 to-gray-100 border-gray-200';
    return 'from-green-50 to-green-100 border-green-200';
  };

  return (
    <MobileContainer>
      <Header title="توقعات الأسبوع" />
      
      <div className="p-4 pb-24 space-y-4 overflow-y-auto" style={{ maxHeight: 'calc(100vh - 140px)' }}>
        
        {/* Summary Card */}
        {predictions?.summary_tn && (
          <div className="bg-gradient-to-r from-green-500 to-green-600 rounded-2xl p-6 text-white shadow-lg">
            <div className="flex items-start gap-4">
              <div className="text-5xl">📅</div>
              <div className="flex-1 text-right">
                <h2 className="text-xl font-bold mb-2" dir="rtl">
                  ملخص الأسبوع
                </h2>
                <p className="text-green-50 text-lg leading-relaxed" dir="rtl">
                  {predictions.summary_tn}
                </p>
              </div>
            </div>

            {/* Total Water */}
            {predictions.total_water_liters && (
              <div className="mt-4 bg-white/20 rounded-xl p-4 backdrop-blur">
                <div className="flex items-center justify-between">
                  <div className="text-right flex-1">
                    <p className="text-green-100 text-sm" dir="rtl">مجموع الماء</p>
                    <p className="text-2xl font-bold" dir="rtl">
                      {predictions.total_water_liters} لتر
                    </p>
                  </div>
                  <div className="text-4xl">💧</div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Daily Predictions */}
        {predictions?.predictions && predictions.predictions.length > 0 && (
          <div className="space-y-3">
            <h3 className="text-lg font-bold text-gray-700 text-right px-2" dir="rtl">
              التوقعات اليومية
            </h3>
            
            {predictions.predictions.map((day, index) => (
              <div
                key={index}
                className={`bg-gradient-to-br ${getDayColor(day.action)} border-2 rounded-2xl p-5 shadow-md`}
              >
                <div className="flex items-start gap-4">
                  {/* Icon */}
                  <div className="text-5xl flex-shrink-0">
                    {getDayIcon(day.action)}
                  </div>

                  {/* Content */}
                  <div className="flex-1 text-right">
                    {/* Day Name */}
                    <h4 className="text-xl font-bold text-gray-800 mb-2" dir="rtl">
                      {day.day_tn || day.day}
                    </h4>

                    {/* Action */}
                    <p className="text-lg text-gray-700 font-medium mb-2" dir="rtl">
                      {day.action_tn || (day.action === 'IRRIGATE' ? 'سقّي' : 'ما تسقيش')}
                    </p>

                    {/* Reason */}
                    {day.reason_tn && (
                      <p className="text-gray-600 mb-3" dir="rtl">
                        {day.reason_tn}
                      </p>
                    )}

                    {/* Details Grid */}
                    {day.action === 'IRRIGATE' && (
                      <div className="grid grid-cols-2 gap-2 mt-3">
                        {day.water_liters && (
                          <div className="bg-white rounded-lg p-3">
                            <p className="text-xs text-gray-600 mb-1" dir="rtl">الماء</p>
                            <p className="text-lg font-bold text-gray-800" dir="rtl">
                              {day.water_liters} لتر
                            </p>
                          </div>
                        )}
                        {day.optimal_time_tn && (
                          <div className="bg-white rounded-lg p-3">
                            <p className="text-xs text-gray-600 mb-1" dir="rtl">الوقت</p>
                            <p className="text-sm font-bold text-gray-800" dir="rtl">
                              {day.optimal_time_tn}
                            </p>
                          </div>
                        )}
                      </div>
                    )}

                    {/* Weather Info */}
                    {(day.temperature || day.rain_probability) && (
                      <div className="flex gap-3 mt-3">
                        {day.temperature && (
                          <div className="flex items-center gap-1 bg-white rounded-lg px-3 py-1">
                            <span className="text-lg">🌡️</span>
                            <span className="text-sm font-medium text-gray-700">
                              {day.temperature}°
                            </span>
                          </div>
                        )}
                        {day.rain_probability > 0 && (
                          <div className="flex items-center gap-1 bg-white rounded-lg px-3 py-1">
                            <span className="text-lg">🌧️</span>
                            <span className="text-sm font-medium text-gray-700">
                              {day.rain_probability}%
                            </span>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* Tips Section */}
        <div className="bg-yellow-50 border-2 border-yellow-200 rounded-2xl p-5">
          <div className="flex items-start gap-3">
            <div className="text-3xl">💡</div>
            <div className="flex-1 text-right">
              <h4 className="text-lg font-bold text-gray-800 mb-2" dir="rtl">
                نصائح
              </h4>
              <ul className="space-y-2 text-gray-700" dir="rtl">
                <li className="flex items-start gap-2">
                  <span className="text-green-600 mt-1">•</span>
                  <span>سقّي الصباح الباكر أو العشية باش الماء ما يتبخّرش</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-600 mt-1">•</span>
                  <span>راقب الجو، كان باش تشتي ما تسقيش</span>
                </li>
                <li className="flex items-start gap-2">
                  <span className="text-green-600 mt-1">•</span>
                  <span>التربة الرطبة أحسن من الماء الزايد</span>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      <BottomNav />
    </MobileContainer>
  );
}
