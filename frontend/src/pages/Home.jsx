import React from 'react';
import { useNavigate } from 'react-router-dom';
import MobileContainer from '../components/layout/MobileContainer';
import Header from '../components/layout/Header';
import BottomNav from '../components/layout/BottomNav';
import QuestionButton from '../components/buttons/QuestionButton';
import WeatherWidget from '../components/weather/WeatherWidget';

/**
 * Home Page - Main dashboard with 8 question buttons
 * Mabrouka's entry point to the app
 */
export default function Home() {
  const navigate = useNavigate();

  const questions = [
    {
      id: 'soil-status',
      icon: '🌱',
      textAr: 'شنوة حال التربة؟',
      endpoint: '/api/story/soil-status',
      color: 'primary'
    },
    {
      id: 'irrigation-needed',
      icon: '💧',
      textAr: 'لازم نسقي دلوقتي؟',
      endpoint: '/api/story/irrigation-needed',
      color: 'warning'
    },
    {
      id: 'weather',
      icon: '☀️',
      textAr: 'شنوة حال الجو؟',
      endpoint: '/api/story/weather',
      color: 'info'
    },
    {
      id: 'pump-status',
      icon: '🚿',
      textAr: 'الموتور يخدم؟',
      endpoint: '/api/story/pump-status',
      color: 'primary'
    },
    {
      id: 'savings',
      icon: '💰',
      textAr: 'قداش وفّرنا؟',
      endpoint: '/api/story/savings',
      color: 'primary'
    },
    {
      id: 'last-week',
      icon: '📊',
      textAr: 'شنوة صار الجمعة؟',
      endpoint: '/api/story/last-week',
      color: 'info'
    },
    {
      id: 'crop-progress',
      icon: '🌾',
      textAr: 'الطماطم تكبر مليح؟',
      endpoint: '/api/story/crop-progress',
      color: 'primary'
    },
    {
      id: 'alerts',
      icon: '⚠️',
      textAr: 'في مشكلة؟',
      endpoint: '/api/story/alerts',
      color: 'warning'
    },
  ];

  const handleQuestionClick = (question) => {
    navigate(`/story/${question.id}`, {
      state: { 
        endpoint: question.endpoint,
        title: question.textAr 
      }
    });
  };

  const userName = localStorage.getItem('user_name') || 'مبروكة';

  return (
    <MobileContainer>
      <Header title="البركة" subtitle={`مرحبا ${userName}`} />
      
      <div className="p-4 pb-24 space-y-4 overflow-y-auto" style={{ maxHeight: 'calc(100vh - 140px)' }}>
        {/* Welcome Message */}
        <div className="bg-gradient-to-r from-green-500 to-green-600 rounded-2xl p-6 text-white mb-6 shadow-lg">
          <h1 className="text-2xl font-bold mb-2 text-right" dir="rtl">
            أهلا يا {userName}! 👋
          </h1>
          <p className="text-green-50 text-right" dir="rtl">
            شنوة تحب تعرف اليوم؟
          </p>
        </div>

        {/* Weather Widget */}
        <WeatherWidget />

        {/* Question Buttons */}
        {questions.map((question) => (
          <QuestionButton
            key={question.id}
            icon={question.icon}
            textAr={question.textAr}
            color={question.color}
            onClick={() => handleQuestionClick(question)}
          />
        ))}
      </div>

      <BottomNav />
    </MobileContainer>
  );
}
