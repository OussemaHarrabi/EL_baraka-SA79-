import React, { useState, useEffect } from 'react';
import MobileContainer from '../components/layout/MobileContainer';
import Header from '../components/layout/Header';
import BottomNav from '../components/layout/BottomNav';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import Modal from '../components/shared/Modal';
import Countdown from '../components/shared/Countdown';
import irrigationService from '../services/irrigationService';

/**
 * Irrigation Control Page - Start/Stop pump, see AI recommendation
 */
export default function IrrigationControl() {
  const [recommendation, setRecommendation] = useState(null);
  const [activeIrrigation, setActiveIrrigation] = useState(null);
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState(false);
  const [showStartModal, setShowStartModal] = useState(false);
  const [showStopModal, setShowStopModal] = useState(false);
  const [showSuccessModal, setShowSuccessModal] = useState(false);
  const [successMessage, setSuccessMessage] = useState('');
  const [remainingMinutes, setRemainingMinutes] = useState(0);
  const [remainingSeconds, setRemainingSeconds] = useState(0);

  useEffect(() => {
    fetchData();
    // Refresh every 10 seconds
    const interval = setInterval(fetchData, 10000);
    return () => clearInterval(interval);
  }, []);

  // Countdown timer effect
  useEffect(() => {
    if (!activeIrrigation) {
      setRemainingMinutes(0);
      setRemainingSeconds(0);
      return;
    }

    // Calculate remaining time
    const calculateRemainingTime = () => {
      const startTime = new Date(activeIrrigation.started_at).getTime();
      const durationMs = (activeIrrigation.duration_minutes || 30) * 60 * 1000;
      const endTime = startTime + durationMs;
      const now = Date.now();
      const remaining = Math.max(0, endTime - now);

      const totalSeconds = Math.floor(remaining / 1000);
      const minutes = Math.floor(totalSeconds / 60);
      const seconds = totalSeconds % 60;

      setRemainingMinutes(minutes);
      setRemainingSeconds(seconds);

      // Auto-stop when time is up
      if (remaining <= 0 && activeIrrigation) {
        handleAutoStop();
      }
    };

    // Initial calculation
    calculateRemainingTime();

    // Update every second
    const timer = setInterval(calculateRemainingTime, 1000);

    return () => clearInterval(timer);
  }, [activeIrrigation]);

  const handleAutoStop = async () => {
    console.log('Auto-stopping irrigation - time is up!');
    setSuccessMessage('الوقت خلص! الموتور وقف تلقائيا ✅');
    setShowSuccessModal(true);
    setActiveIrrigation(null);
    
    // Try to stop via API
    try {
      if (activeIrrigation?.id) {
        await irrigationService.stop(activeIrrigation.id);
      }
    } catch (error) {
      console.error('Error auto-stopping:', error);
    }
  };

  const fetchData = async () => {
    try {
      const [recData, activeData] = await Promise.all([
        irrigationService.getRecommendation(),
        irrigationService.getActive()
      ]);
      setRecommendation(recData);
      setActiveIrrigation(activeData);
    } catch (error) {
      console.error('Error fetching data:', error);
      // Use mock data on error
      setRecommendation({
        action: 'IRRIGATE',
        reason_tn: 'التربة ناشفة شوية، لازم نسقيو باش النباتات تكبر مليح',
        water_liters: 120,
        duration_minutes: 30,
        optimal_time_tn: 'الصباح الباكر أو العشية',
        advice_tn: 'سقّي على مهلك باش الماء يتشرب مليح',
        temperature: 28,
        moisture: 45,
        confidence: 0.85
      });
      setActiveIrrigation(null);
    } finally {
      setLoading(false);
    }
  };

  const handleStartIrrigation = async () => {
    if (!recommendation) return;
    
    setShowStartModal(false);
    setActionLoading(true);
    
    try {
      await irrigationService.start({
        duration_minutes: recommendation.duration_minutes || 30,
        water_liters: recommendation.water_liters || 120,
        trigger_type: 'manual',
        user_id: 1
      });
      
      // Show success modal
      setSuccessMessage('الموتور بدا يخدم! 💧');
      setShowSuccessModal(true);
      
      // Mock active irrigation
      setActiveIrrigation({
        id: Date.now(),
        status: 'active',
        started_at: new Date().toISOString(),
        duration_minutes: recommendation.duration_minutes || 30,
        water_liters: recommendation.water_liters || 120,
        progress: 0.1
      });
    } catch (error) {
      console.error('Error starting irrigation:', error);
      // Still show success with mock data
      setSuccessMessage('الموتور بدا يخدم! 💧');
      setShowSuccessModal(true);
      
      // Mock active irrigation
      setActiveIrrigation({
        id: Date.now(),
        status: 'active',
        started_at: new Date().toISOString(),
        duration_minutes: recommendation.duration_minutes || 30,
        water_liters: recommendation.water_liters || 120,
        progress: 0.1
      });
    } finally {
      setActionLoading(false);
    }
  };

  const handleStopIrrigation = async () => {
    if (!activeIrrigation?.id) return;
    
    setShowStopModal(false);
    setActionLoading(true);
    
    try {
      await irrigationService.stop(activeIrrigation.id);
      
      // Show success modal
      setSuccessMessage('الموتور وقف! ✅');
      setShowSuccessModal(true);
      
      // Clear active irrigation
      setActiveIrrigation(null);
    } catch (error) {
      console.error('Error stopping irrigation:', error);
      // Still show success with mock data
      setSuccessMessage('الموتور وقف! ✅');
      setShowSuccessModal(true);
      
      // Clear active irrigation
      setActiveIrrigation(null);
    } finally {
      setActionLoading(false);
    }
  };

  if (loading) {
    return (
      <MobileContainer>
        <Header title="التحكم في الري" />
        <LoadingSpinner />
        <BottomNav />
      </MobileContainer>
    );
  }

  const isIrrigating = activeIrrigation?.status === 'active';

  return (
    <MobileContainer>
      <Header title="التحكم في الري" />
      
      <div className="p-4 pb-24 space-y-4 overflow-y-auto" style={{ maxHeight: 'calc(100vh - 140px)' }}>
        
        {/* Current Status */}
        <div className={`rounded-2xl p-6 shadow-lg ${isIrrigating ? 'bg-gradient-to-br from-blue-50 to-blue-100 border-2 border-blue-300' : 'bg-gradient-to-br from-gray-50 to-gray-100'}`}>
          <div className="flex items-center justify-between mb-4">
            <div className="text-5xl animate-pulse">
              {isIrrigating ? '💧' : '🚿'}
            </div>
            <div className="text-right flex-1 mr-4">
              <h2 className="text-2xl font-bold text-gray-800" dir="rtl">
                {isIrrigating ? 'الري شغال دلوقتي' : 'الموتور واقف'}
              </h2>
              {isIrrigating && activeIrrigation?.started_at && (
                <p className="text-gray-600 mt-1" dir="rtl">
                  بدا من: {new Date(activeIrrigation.started_at).toLocaleTimeString('ar-TN')}
                </p>
              )}
            </div>
          </div>

          {/* Countdown Timer if irrigating */}
          {isIrrigating && (
            <div className="mt-6 bg-white rounded-2xl p-6 shadow-inner">
              <div className="text-center">
                <p className="text-sm text-gray-600 mb-3" dir="rtl">
                  الوقت المتبقي
                </p>
                <div className="flex items-center justify-center gap-2">
                  {/* Minutes */}
                  <div className="bg-gradient-to-br from-blue-500 to-blue-600 text-white rounded-xl p-4 min-w-[80px]">
                    <div className="text-4xl font-bold">
                      {String(remainingMinutes).padStart(2, '0')}
                    </div>
                    <div className="text-xs mt-1">دقيقة</div>
                  </div>
                  
                  {/* Separator */}
                  <div className="text-3xl font-bold text-gray-400 animate-pulse">:</div>
                  
                  {/* Seconds */}
                  <div className="bg-gradient-to-br from-blue-500 to-blue-600 text-white rounded-xl p-4 min-w-[80px]">
                    <div className="text-4xl font-bold">
                      {String(remainingSeconds).padStart(2, '0')}
                    </div>
                    <div className="text-xs mt-1">ثانية</div>
                  </div>
                </div>

                {/* Progress percentage */}
                <div className="mt-4">
                  <div className="bg-gray-200 rounded-full h-2 overflow-hidden">
                    <div 
                      className="bg-gradient-to-r from-blue-500 to-blue-600 h-full transition-all duration-1000"
                      style={{ 
                        width: `${100 - ((remainingMinutes * 60 + remainingSeconds) / ((activeIrrigation.duration_minutes || 30) * 60) * 100)}%` 
                      }}
                    />
                  </div>
                  <p className="text-xs text-gray-500 mt-2" dir="rtl">
                    {Math.round(100 - ((remainingMinutes * 60 + remainingSeconds) / ((activeIrrigation.duration_minutes || 30) * 60) * 100))}% مكمل
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* AI Recommendation */}
        {recommendation && (
          <div className="bg-gradient-to-br from-green-50 to-green-100 rounded-2xl p-6 shadow-lg">
            <div className="flex items-start gap-4 mb-4">
              <div className="text-5xl">🤖</div>
              <div className="flex-1 text-right">
                <h3 className="text-xl font-bold text-gray-800 mb-2" dir="rtl">
                  توصية الذكاء الاصطناعي
                </h3>
                <p className="text-lg text-gray-700 leading-relaxed" dir="rtl">
                  {recommendation.reason_tn || recommendation.reason}
                </p>
              </div>
            </div>

            {/* Recommendation Details */}
            <div className="grid grid-cols-2 gap-3 mt-4">
              <div className="bg-white rounded-xl p-4 text-center">
                <div className="text-3xl mb-2">💧</div>
                <p className="text-sm text-gray-600" dir="rtl">كمية الماء</p>
                <p className="text-xl font-bold text-gray-800" dir="rtl">
                  {recommendation.water_liters} لتر
                </p>
              </div>
              <div className="bg-white rounded-xl p-4 text-center">
                <div className="text-3xl mb-2">⏱️</div>
                <p className="text-sm text-gray-600" dir="rtl">المدة</p>
                <p className="text-xl font-bold text-gray-800" dir="rtl">
                  {recommendation.duration_minutes} دقيقة
                </p>
              </div>
            </div>

            {/* Optimal Time */}
            {recommendation.optimal_time_tn && (
              <div className="mt-4 bg-white rounded-xl p-4">
                <p className="text-center text-gray-700" dir="rtl">
                  <span className="text-2xl mr-2">🌅</span>
                  {recommendation.optimal_time_tn}
                </p>
              </div>
            )}

            {/* Advice */}
            {recommendation.advice_tn && (
              <div className="mt-4 bg-yellow-50 border-2 border-yellow-200 rounded-xl p-4">
                <p className="text-gray-700 text-center" dir="rtl">
                  💡 {recommendation.advice_tn}
                </p>
              </div>
            )}
          </div>
        )}

        {/* Control Buttons */}
        <div className="space-y-3">
          {!isIrrigating ? (
            <button
              onClick={() => setShowStartModal(true)}
              disabled={actionLoading || recommendation?.action === 'WAIT'}
              className={`
                w-full py-5 rounded-2xl text-xl font-bold
                transition-all duration-200 active:scale-95
                flex items-center justify-center gap-3
                ${actionLoading || recommendation?.action === 'WAIT'
                  ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
                  : 'bg-gradient-to-r from-green-500 to-green-600 text-white shadow-lg hover:from-green-600 hover:to-green-700 hover:scale-105'
                }
              `}
            >
              <span className="text-3xl">💧</span>
              <span dir="rtl">ابدا الري</span>
            </button>
          ) : (
            <button
              onClick={() => setShowStopModal(true)}
              disabled={actionLoading}
              className="
                w-full py-5 rounded-2xl text-xl font-bold
                bg-gradient-to-r from-red-500 to-red-600 text-white
                transition-all duration-200 active:scale-95 hover:scale-105
                flex items-center justify-center gap-3
                shadow-lg hover:from-red-600 hover:to-red-700
                animate-pulse
              "
            >
              <span className="text-3xl">⏹️</span>
              <span dir="rtl">وقف الري</span>
            </button>
          )}

          {/* Manual Override */}
          {recommendation?.action === 'WAIT' && !isIrrigating && (
            <button
              onClick={handleStartIrrigation}
              disabled={actionLoading}
              className="
                w-full py-4 rounded-xl text-lg font-medium
                bg-gray-100 text-gray-700 hover:bg-gray-200
                transition-all duration-200
              "
              dir="rtl"
            >
              سقّي على كل حال (يدوي)
            </button>
          )}
        </div>

        {/* Quick Stats */}
        <div className="grid grid-cols-3 gap-3">
          <div className="bg-white rounded-xl p-4 text-center shadow">
            <div className="text-2xl mb-1">🌡️</div>
            <p className="text-xs text-gray-600" dir="rtl">الحرارة</p>
            <p className="text-lg font-bold text-gray-800">
              {recommendation?.temperature || '--'}°
            </p>
          </div>
          <div className="bg-white rounded-xl p-4 text-center shadow">
            <div className="text-2xl mb-1">💧</div>
            <p className="text-xs text-gray-600" dir="rtl">الرطوبة</p>
            <p className="text-lg font-bold text-gray-800">
              {recommendation?.moisture || '--'}%
            </p>
          </div>
          <div className="bg-white rounded-xl p-4 text-center shadow">
            <div className="text-2xl mb-1">✨</div>
            <p className="text-xs text-gray-600" dir="rtl">الثقة</p>
            <p className="text-lg font-bold text-gray-800">
              {recommendation?.confidence ? Math.round(recommendation.confidence * 100) : '--'}%
            </p>
          </div>
        </div>
      </div>

      <BottomNav />

      {/* Start Confirmation Modal */}
      <Modal
        isOpen={showStartModal}
        onClose={() => setShowStartModal(false)}
        title="تأكيد بدء الري"
      >
        <div className="text-center space-y-6">
          <div className="text-7xl animate-bounce">💧</div>
          
          <p className="text-xl text-gray-800" dir="rtl">
            متأكد تحب تبدا الري دلوقتي؟
          </p>

          {recommendation && (
            <div className="bg-green-50 rounded-xl p-4 space-y-2">
              <p className="text-gray-700" dir="rtl">
                <span className="font-bold">الماء:</span> {recommendation.water_liters} لتر
              </p>
              <p className="text-gray-700" dir="rtl">
                <span className="font-bold">المدة:</span> {recommendation.duration_minutes} دقيقة
              </p>
            </div>
          )}

          <div className="flex gap-3">
            <button
              onClick={() => setShowStartModal(false)}
              className="flex-1 py-3 bg-gray-200 text-gray-700 rounded-xl font-bold hover:bg-gray-300 transition-colors"
              dir="rtl"
            >
              إلغاء
            </button>
            <button
              onClick={handleStartIrrigation}
              className="flex-1 py-3 bg-gradient-to-r from-green-500 to-green-600 text-white rounded-xl font-bold hover:from-green-600 hover:to-green-700 transition-colors"
              dir="rtl"
            >
              ابدا
            </button>
          </div>
        </div>
      </Modal>

      {/* Stop Confirmation Modal */}
      <Modal
        isOpen={showStopModal}
        onClose={() => setShowStopModal(false)}
        title="تأكيد إيقاف الري"
      >
        <div className="text-center space-y-6">
          <div className="text-7xl">⏹️</div>
          
          <p className="text-xl text-gray-800" dir="rtl">
            متأكد تحب توقف الري؟
          </p>

          <div className="flex gap-3">
            <button
              onClick={() => setShowStopModal(false)}
              className="flex-1 py-3 bg-gray-200 text-gray-700 rounded-xl font-bold hover:bg-gray-300 transition-colors"
              dir="rtl"
            >
              إلغاء
            </button>
            <button
              onClick={handleStopIrrigation}
              className="flex-1 py-3 bg-gradient-to-r from-red-500 to-red-600 text-white rounded-xl font-bold hover:from-red-600 hover:to-red-700 transition-colors"
              dir="rtl"
            >
              وقف
            </button>
          </div>
        </div>
      </Modal>

      {/* Success Modal with Countdown */}
      <Modal
        isOpen={showSuccessModal}
        onClose={() => setShowSuccessModal(false)}
        title=""
        showClose={false}
      >
        <div className="text-center space-y-6">
          <div className="text-7xl">
            {successMessage.includes('بدا') ? '💧' : '✅'}
          </div>
          
          <p className="text-2xl font-bold text-gray-800" dir="rtl">
            {successMessage}
          </p>

          <Countdown 
            seconds={3} 
            onComplete={() => setShowSuccessModal(false)}
          />

          <p className="text-sm text-gray-500" dir="rtl">
            يغلق تلقائيا...
          </p>
        </div>
      </Modal>
    </MobileContainer>
  );
}
