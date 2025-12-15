'use client';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from "next/link";

interface UserProfile {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
}

export default function ProfilePage() {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  const goToChangePassword = () => {
    router.push('/profile/change-password');
  };

  useEffect(() => {
    const token = localStorage.getItem('token');

    if (!token) {
      router.push('/login');
      return;
    }

    const fetchProfile = async () => {
      try {
        const res = await fetch('http://127.0.0.1:8000/api/me/', {
          method: 'GET',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`,
          },
        });

        if (!res.ok) {
          throw new Error('Unauthorized');
        }

        const data = await res.json();
        setUser(data);
        setLoading(false);
      } catch (error) {
        console.error('Error fetching profile:', error);
        localStorage.removeItem('token');
        router.push('/login');
      }
    };

    fetchProfile();
  }, [router]);

  if (loading) return <p className="p-4">Loading profile...</p>;

  return (
    <>
      <div className="p-6 max-w-md mx-auto bg-white rounded shadow">
        <h1 className="text-2xl font-bold mb-4">User Profile</h1>
        <p><strong>Username:</strong> {user?.username}</p>
        <p><strong>Email:</strong> {user?.email}</p>
        <p><strong>First Name:</strong> {user?.first_name}</p>
        <p><strong>Last Name:</strong> {user?.last_name}</p>

        <Link href="/profile/edit">
          <button className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 mt-4">
            Edit Profile
          </button>
        </Link>

        <button
          onClick={goToChangePassword}
          className="mt-6 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700"
        >
          Change Password
        </button>
      </div>
    </>
  );
}

