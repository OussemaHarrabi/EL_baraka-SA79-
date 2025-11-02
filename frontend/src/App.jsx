import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import Login from './pages/Login'
import Home from './pages/Home'
import StoryView from './pages/StoryView'
import IrrigationControl from './pages/IrrigationControl'
import WeeklyPredictions from './pages/WeeklyPredictions'
import History from './pages/History'

// Simple auth check
const ProtectedRoute = ({ children }) => {
  const userName = localStorage.getItem('user_name');
  return userName ? children : <Navigate to="/" replace />;
};

function App() {
  return (
    <BrowserRouter>
      <Routes>
        {/* Login */}
        <Route path="/" element={<Login />} />
        
        {/* Protected Routes */}
        <Route path="/home" element={<ProtectedRoute><Home /></ProtectedRoute>} />
        <Route path="/story/:id" element={<ProtectedRoute><StoryView /></ProtectedRoute>} />
        <Route path="/irrigation" element={<ProtectedRoute><IrrigationControl /></ProtectedRoute>} />
        <Route path="/predictions" element={<ProtectedRoute><WeeklyPredictions /></ProtectedRoute>} />
        <Route path="/history" element={<ProtectedRoute><History /></ProtectedRoute>} />
      </Routes>
    </BrowserRouter>
  )
}

export default App
