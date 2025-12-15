import React, { useState, useEffect } from 'react';
import axios from 'axios'; // تأكد من استيراد axios هنا
import Login from './components/Login';
import Register from './components/Register';
import ProjectDashboard from './components/ProjectDashboard';
import './App.css';

function App() {
  const [token, setToken] = useState(localStorage.getItem('token') || null);
  const [isLogin, setIsLogin] = useState(true);

  // useEffect لتهيئة Axios Interceptor
  useEffect(() => {
    if (token) {
      // إذا كان هناك رمز، أضفه إلى رأس Authorization الافتراضي لـ Axios
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      console.log('Axios Authorization header set with token:', token); // للمساعدة في التصحيح
    } else {
      // إذا لم يكن هناك رمز (مثل عند تسجيل الخروج)، قم بإزالته
      delete axios.defaults.headers.common['Authorization'];
      console.log('Axios Authorization header removed.'); // للمساعدة في التصحيح
    }
  }, [token]); // هذا الـ useEffect سيعمل كلما تغيرت قيمة الـ token

  const handleLogin = (newToken) => {
    setToken(newToken);
    localStorage.setItem('token', newToken);
  };

  const handleLogout = () => {
    setToken(null);
    localStorage.removeItem('token');
  };

  const renderContent = () => {
    if (token) {
      return (
        <div className="min-h-screen bg-gray-100 font-sans">
          <nav className="flex justify-between items-center p-6 bg-white shadow-lg rounded-b-xl">
            <h1 className="text-3xl font-extrabold text-blue-700">Project Management</h1>
            <button
              onClick={handleLogout}
              className="bg-red-600 hover:bg-red-700 text-white font-bold py-2 px-5 rounded-full shadow-md transition-all duration-300 ease-in-out transform hover:scale-105 focus:outline-none focus:ring-2 focus:ring-red-500 focus:ring-opacity-50"
            >
              Logout
            </button>
          </nav>
          <div className="p-8">
            <ProjectDashboard token={token} />
          </div>
        </div>
      );
    } else if (isLogin) {
      return <Login onLogin={handleLogin} onSwitchToRegister={() => setIsLogin(false)} />;
    } else {
      return <Register onSwitchToLogin={() => setIsLogin(true)} />;
    }
  };

  return (
    <div className="bg-gray-100 min-h-screen">
      {renderContent()}
    </div>
  );
}

export default App;
