import React, { useState, useEffect } from 'react';
import { useParams, useLocation, useNavigate } from 'react-router-dom';
import MobileContainer from '../components/layout/MobileContainer';
import Header from '../components/layout/Header';
import LoadingSpinner from '../components/shared/LoadingSpinner';
import Modal from '../components/shared/Modal';
import Countdown from '../components/shared/Countdown';
import storyService from '../services/storyService';

/**
 * StoryView - Displays Tunisian stories from backend
 * Shows story text, icons, and action buttons
 */
export default function StoryView() {
  const { id } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  
  const [story, setStory] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [showActionModal, setShowActionModal] = useState(false);
  const [showSuccessModal, setShowSuccessModal] = useState(false);
  const [selectedAction, setSelectedAction] = useState(null);
  const [countdown, setCountdown] = useState(null);

  const { endpoint, title } = location.state || {};

  useEffect(() => {
    fetchStory();
  }, [id]);

  const fetchStory = async () => {
    try {
      setLoading(true);
      setError(null);
      
      // Map story ID to service method
      let data;
      switch(id) {
        case 'soil-status':
          data = await storyService.getSoilStatus();
          break;
        case 'irrigation-needed':
          data = await storyService.getIrrigationNeeded();
          break;
        case 'weather':
          data = await storyService.getWeather();
          break;
        case 'pump-status':
          data = await storyService.getPumpStatus();
          break;
        case 'savings':
          data = await storyService.getSavings();
          break;
        case 'last-week':
          data = await storyService.getLastWeek();
          break;
        case 'crop-progress':
          data = await storyService.getCropProgress();
          break;
        case 'alerts':
          data = await storyService.getAlerts();
          break;
        default:
          data = await storyService.getSoilStatus();
      }
      
      setStory(data);
    } catch (err) {
      console.error('Error fetching story:', err);
      // Use mock data on error
      const mockStories = {
        'soil-status': {
          story: {
            title: 'حالة التربة',
            main_text: 'التربة ناشفة شوية، لازم نسقيو باش النباتات تكبر مليح',
            subtitle: 'آخر مرة سقّينا: قبل يومين'
          },
          metrics: { moisture: 45, temperature: 28 },
          icons: { primary: { emoji: '🌱' } },
          actions: [{ label: 'سقّي دلوقتي', icon: '💧', style: 'primary' }]
        },
        'irrigation-needed': {
          story: {
            title: 'لازم نسقي؟',
            main_text: 'إيه، لازم نسقيو دلوقتي. التربة ناشفة والنباتات عطشانة',
            subtitle: 'الوقت المناسب: الصباح الباكر'
          },
          metrics: { moisture: 40, temperature: 30 },
          icons: { primary: { emoji: '💧' } },
          actions: [{ label: 'ابدا الري', icon: '💧', style: 'primary' }]
        },
        'weather': {
          story: {
            title: 'حالة الجو',
            main_text: 'الجو مليح اليوم، حرارة معتدلة وما فماش شتي',
            subtitle: 'الحرارة: 28 درجة'
          },
          metrics: { temperature: 28, humidity: 65 },
          icons: { primary: { emoji: '☀️' } }
        },
        'pump-status': {
          story: {
            title: 'حالة الموتور',
            main_text: 'الموتور يخدم مليح، كل شي تمام',
            subtitle: 'آخر مرة خدم: اليوم الصباح'
          },
          icons: { primary: { emoji: '🚿' } }
        },
        'savings': {
          story: {
            title: 'التوفير',
            main_text: 'وفّرنا 150 لتر ماء هالأسبوع! مليح برشا',
            subtitle: 'مقارنة بالأسبوع الماضي'
          },
          metrics: { savings: 150 },
          icons: { primary: { emoji: '💰' } }
        },
        'last-week': {
          story: {
            title: 'الأسبوع الماضي',
            main_text: 'سقّينا 4 مرات، استعملنا 480 لتر ماء',
            subtitle: 'النباتات كبرت مليح'
          },
          icons: { primary: { emoji: '📊' } }
        },
        'crop-progress': {
          story: {
            title: 'نمو المحصول',
            main_text: 'الطماطم تكبر مليح! بعد أسبوعين نبداو نحصدو',
            subtitle: 'النمو: 85%'
          },
          icons: { primary: { emoji: '🌾' } }
        },
        'alerts': {
          story: {
            title: 'التنبيهات',
            main_text: 'ما فماش مشاكل، كل شي تمام',
            subtitle: 'النظام يخدم مليح'
          },
          icons: { primary: { emoji: '✅' } }
        }
      };
      
      const mockStory = mockStories[id] || mockStories['soil-status'];
      setStory(mockStory);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <MobileContainer>
        <Header title={title || 'جاري التحميل...'} showBack onBack={() => navigate('/')} />
        <LoadingSpinner />
      </MobileContainer>
    );
  }

  const handleActionClick = (action) => {
    setSelectedAction(action);
    setShowActionModal(true);
  };

  const handleConfirmAction = () => {
    setShowActionModal(false);
    
    // Simulate action execution
    setTimeout(() => {
      setShowSuccessModal(true);
      setCountdown(5); // 5 second countdown
    }, 500);
  };

  if (error) {
    return (
      <MobileContainer>
        <Header title="خطأ" showBack onBack={() => navigate('/home')} />
        <div className="p-6 text-center">
          <div className="text-6xl mb-4 animate-bounce">😕</div>
          <p className="text-xl text-gray-700 mb-4" dir="rtl">
            {error}
          </p>
          <button
            onClick={fetchStory}
            className="bg-green-500 text-white px-6 py-3 rounded-xl font-bold text-lg hover:bg-green-600 transition-all active:scale-95"
            dir="rtl"
          >
            حاول مرة أخرى
          </button>
        </div>
      </MobileContainer>
    );
  }

  return (
    <MobileContainer>
      <Header title={title || story?.story?.title} showBack onBack={() => navigate('/')} />
      
      <div className="p-4 pb-8 overflow-y-auto" style={{ maxHeight: 'calc(100vh - 80px)' }}>
        {/* Story Content */}
        {story?.story && (
          <div className="bg-gradient-to-br from-white to-gray-50 rounded-3xl p-6 shadow-lg">
            {/* Main Icon (if available) */}
            {story.icons?.primary && (
              <div className="flex justify-center mb-6">
                <div className="text-8xl animate-bounce" style={{ animationDuration: '2s' }}>
                  {story.icons.primary.emoji || '🌱'}
                </div>
              </div>
            )}

            {/* Main Text */}
            <div className="mb-6">
              <p className="text-2xl leading-relaxed text-gray-800 font-bold" dir="rtl">
                {story.story.main_text}
              </p>
            </div>

            {/* Subtitle */}
            {story.story.subtitle && (
              <div className="mb-6 pb-6 border-b border-gray-200">
                <p className="text-lg text-gray-600" dir="rtl">
                  {story.story.subtitle}
                </p>
              </div>
            )}

            {/* Metrics (if available) */}
            {story.metrics && (
              <div className="grid grid-cols-2 gap-3 mb-6">
                {story.metrics.moisture && (
                  <div className="bg-blue-50 rounded-xl p-4 text-center">
                    <div className="text-3xl mb-2">💧</div>
                    <p className="text-sm text-gray-600 mb-1" dir="rtl">الرطوبة</p>
                    <p className="text-xl font-bold text-gray-800">{story.metrics.moisture}%</p>
                  </div>
                )}
                {story.metrics.temperature && (
                  <div className="bg-orange-50 rounded-xl p-4 text-center">
                    <div className="text-3xl mb-2">🌡️</div>
                    <p className="text-sm text-gray-600 mb-1" dir="rtl">الحرارة</p>
                    <p className="text-xl font-bold text-gray-800">{story.metrics.temperature}°</p>
                  </div>
                )}
              </div>
            )}

            {/* Comparisons (if available) */}
            {story.comparisons && story.comparisons.length > 0 && (
              <div className="mb-6 space-y-3">
                {story.comparisons.map((comp, index) => (
                  <div key={index} className="flex items-center gap-3 bg-green-50 p-4 rounded-xl">
                    <span className="text-3xl">{comp.icon}</span>
                    <span className="text-lg text-gray-700" dir="rtl">{comp.label}</span>
                  </div>
                ))}
              </div>
            )}

            {/* Actions */}
            {story.actions && story.actions.length > 0 && (
              <div className="space-y-3">
                {story.actions.map((action, index) => {
                  const getButtonStyle = () => {
                    if (action.style === 'primary' || action.color === 'orange' || action.color === 'red') {
                      return 'bg-gradient-to-r from-green-500 to-green-600 text-white shadow-lg hover:from-green-600 hover:to-green-700';
                    } else if (action.style === 'secondary' || action.color === 'blue') {
                      return 'bg-gradient-to-r from-blue-500 to-blue-600 text-white shadow-md hover:from-blue-600 hover:to-blue-700';
                    } else {
                      return 'bg-gray-100 text-gray-700 hover:bg-gray-200';
                    }
                  };

                  return (
                    <button
                      key={index}
                      onClick={() => handleActionClick(action)}
                      className={`
                        w-full p-5 rounded-2xl font-bold text-xl
                        transition-all duration-200 active:scale-95 hover:scale-105
                        flex items-center justify-center gap-3
                        shadow-lg
                        ${getButtonStyle()}
                      `}
                    >
                      <span className="text-3xl animate-pulse">{action.icon}</span>
                      <span dir="rtl">{action.label}</span>
                    </button>
                  );
                })}
              </div>
            )}
          </div>
        )}

      </div>

      {/* Action Confirmation Modal */}
      <Modal
        isOpen={showActionModal}
        onClose={() => setShowActionModal(false)}
        title="تأكيد الإجراء"
      >
        <div className="text-center space-y-6">
          <div className="text-7xl animate-bounce" style={{ animationDuration: '1s' }}>
            {selectedAction?.icon || '⏰'}
          </div>
          
          <p className="text-xl text-gray-800 font-bold" dir="rtl">
            متأكد تحب تعمل هذا؟
          </p>

          <p className="text-lg text-gray-600" dir="rtl">
            {selectedAction?.label}
          </p>

          <div className="flex gap-3">
            <button
              onClick={() => setShowActionModal(false)}
              className="flex-1 py-3 bg-gray-200 text-gray-700 rounded-xl font-bold hover:bg-gray-300 transition-all active:scale-95"
              dir="rtl"
            >
              إلغاء
            </button>
            <button
              onClick={handleConfirmAction}
              className="flex-1 py-3 bg-gradient-to-r from-green-500 to-green-600 text-white rounded-xl font-bold hover:from-green-600 hover:to-green-700 transition-all active:scale-95 shadow-lg"
              dir="rtl"
            >
              تأكيد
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
          <div className="text-8xl animate-bounce" style={{ animationDuration: '0.8s' }}>
            ✅
          </div>
          
          <p className="text-2xl font-bold text-gray-800" dir="rtl">
            تم بنجاح!
          </p>

          <p className="text-lg text-gray-600" dir="rtl">
            {selectedAction?.label} تم تنفيذه
          </p>

          {countdown !== null && (
            <>
              <Countdown 
                seconds={countdown} 
                onComplete={() => {
                  setShowSuccessModal(false);
                  setCountdown(null);
                }}
              />

              <p className="text-sm text-gray-500" dir="rtl">
                يغلق تلقائيا بعد {countdown} ثواني...
              </p>
            </>
          )}
        </div>
      </Modal>
    </MobileContainer>
  );
}
