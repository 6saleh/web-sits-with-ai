'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';

export default function DashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<any>(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) {
      router.push('/login');
      return;
    }

    const fetchProfile = async () => {
      try {
        const res = await fetch('http://127.0.0.1:8000/api/me/', {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        if (res.ok) {
          const data = await res.json();
          setUser(data);
        } else {
          router.push('/login');
        }
      } catch (error) {
        console.error('Error fetching profile:', error);
        router.push('/login');
      }
    };

    fetchProfile();
  }, [router]);

  if (!user) return <p>Loading...</p>;

  return (
    <div className="max-w-2xl mx-auto mt-10 p-6 border rounded-lg shadow">
      <h1 className="text-2xl font-bold mb-4">User Dashboard</h1>

      <p><strong>Username:</strong> {user.username}</p>
      <p><strong>Email:</strong> {user.email}</p>

      <div className="mt-6 space-y-2">
        <button
          className="w-full bg-blue-600 hover:bg-blue-700 text-white py-2 px-4 rounded"
          onClick={() => router.push('/profile')}
        >
          View Profile
        </button>

        <button
          className="w-full bg-yellow-500 hover:bg-yellow-600 text-white py-2 px-4 rounded"
          onClick={() => router.push('/profile/edit')}
        >
          Edit Profile
        </button>

        <button
          className="w-full bg-purple-500 hover:bg-purple-600 text-white py-2 px-4 rounded"
          onClick={() => router.push('/profile/change-password')}
        >
          Change Password
        </button>

        <button
          className="w-full bg-gray-800 hover:bg-gray-900 text-white py-2 px-4 rounded"
          onClick={() => {
            localStorage.removeItem('token');
            router.push('/login');
          }}
        >
          Logout
        </button>
      </div>
    </div>
  );
}

