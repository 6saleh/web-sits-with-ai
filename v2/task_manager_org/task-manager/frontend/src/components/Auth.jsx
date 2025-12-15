import React, { useState } from 'react';
import axios from 'axios';


const Auth = ({ onLoginSuccess }) => { // إضافة onLoginSuccess
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [message, setMessage] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage('');

    const url = `http://localhost:5000/api/auth/${isLogin ? 'login' : 'register'}`;
    const body = isLogin ? { email, password } : { username, email, password };

     try {
      const response = await axios.post(url, body);
      // هنا التعديل: استدعاء الوظيفة لتمرير الرمز
      onLoginSuccess(response.data.token);
      setMessage(`Success! Logged in as ${response.data.username}`);
    } catch (error) {
      setMessage(error.response?.data?.message || 'Something went wrong');
    }
  };

  return (
    <div>
      <h2>{isLogin ? 'Login' : 'Register'}</h2>
      <form onSubmit={handleSubmit}>
        {!isLogin && (
          <div>
            <label>Username</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
        )}
        <div>
          <label>Email</label>
          <input
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </div>
        <div>
          <label>Password</label>
          <input
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </div>
        <button type="submit">{isLogin ? 'Login' : 'Register'}</button>
      </form>
      <p>
        {isLogin ? "Don't have an account?" : "Already have an account?"}
        <button onClick={() => setIsLogin(!isLogin)}>
          {isLogin ? 'Register' : 'Login'}
        </button>
      </p>
      {message && <p>{message}</p>}
    </div>
  );
};

export default Auth;
