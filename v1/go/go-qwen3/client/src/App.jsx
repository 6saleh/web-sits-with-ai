import { useState } from 'react'
import './App.css'

function App() {
  const [form, setForm] = useState({ email: '', password: '' })
  const [message, setMessage] = useState('')

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value })
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setMessage('جاري المعالجة...')

    try {
      const res = await fetch('http://localhost:8080/api/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form)
      })

      const data = await res.json()
      setMessage(data.message || data.error)
    } catch (err) {
      setMessage('خطأ في الاتصال بالسيرفر')
    }
  }

  return (
    <div className="container">
      <h1>تسجيل الدخول</h1>
      <form onSubmit={handleSubmit}>
        <input
          name="email"
          type="email"
          placeholder="البريد الإلكتروني"
          value={form.email}
          onChange={handleChange}
          required
        />
        <input
          name="password"
          type="password"
          placeholder="كلمة المرور"
          value={form.password}
          onChange={handleChange}
          required
        />
        <button type="submit">دخول</button>
      </form>
      {message && <p className="message">{message}</p>}
    </div>
  )
}

export default App
