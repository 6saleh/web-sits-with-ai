import React, { useState, useEffect } from 'react';
import axios from 'axios'; // تأكد من استيراد axios هنا

const ProjectDashboard = ({ token }) => {
  const [teams, setTeams] = useState([]);
  const [newTeamName, setNewTeamName] = useState('');
  const [newProjectName, setNewProjectName] = useState('');
  const [newProjectDescription, setNewProjectDescription] = useState('');
  const [selectedTeamId, setSelectedTeamId] = useState('');
  const [message, setMessage] = useState('');

  // لم نعد بحاجة إلى إنشاء مثيل axios خاص هنا، يمكننا استخدام axios العام
  // لأن App.jsx سيهيئ رأس Authorization تلقائياً.

  // جلب الفرق من الواجهة الخلفية
  const fetchTeams = async () => {
    setMessage(''); // Clear previous messages
    try {
      // لم نعد بحاجة لتمرير headers يدوياً
      const response = await axios.get('http://localhost:5000/api/teams');
      setTeams(response.data);
    } catch (error) {
      console.error('Error fetching teams:', error);
      setMessage('Failed to load teams. Please ensure you are logged in.');
    }
  };

  // جلب المشاريع لكل فريق
  const fetchProjectsForTeam = async (teamId) => {
    try {
      // لم نعد بحاجة لتمرير headers يدوياً
      const response = await axios.get(`http://localhost:5000/api/projects/${teamId}`);
      setTeams(prevTeams =>
        prevTeams.map(team =>
          team._id === teamId ? { ...team, projects: response.data } : team
        )
      );
    } catch (error) {
      console.error(`Error fetching projects for team ${teamId}:`, error);
    }
  };

  // جلب الفرق والمشاريع عند تحميل المكون أو تغيير الرمز
  useEffect(() => {
    // يمكننا إزالة شرط if (token) هنا لأن Interceptor سيتعامل مع الرمز
    fetchTeams();
  }, [token]); // هذا الـ useEffect سيعمل كلما تغيرت قيمة الـ token

  // جلب المشاريع لكل فريق بعد جلب الفرق
  useEffect(() => {
    teams.forEach(team => {
      fetchProjectsForTeam(team._id);
    });
  }, [teams]);

  // التعامل مع إنشاء فريق جديد
  const handleCreateTeam = async (e) => {
    e.preventDefault();
    setMessage('');
    try {
      // لم نعد بحاجة لتمرير headers يدوياً
      await axios.post('http://localhost:5000/api/teams', { name: newTeamName });
      setNewTeamName('');
      fetchTeams(); // تحديث قائمة الفرق
      setMessage('Team created successfully!');
    } catch (error) {
      setMessage(error.response?.data?.message || 'Error creating team.');
    }
  };

  // التعامل مع إنشاء مشروع جديد
  const handleCreateProject = async (e) => {
    e.preventDefault();
    setMessage('');
    if (!selectedTeamId) {
      setMessage('Please select a team for the project.');
      return;
    }
    try {
      // لم نعد بحاجة لتمرير headers يدوياً
      await axios.post('http://localhost:5000/api/projects', {
        name: newProjectName,
        description: newProjectDescription,
        teamId: selectedTeamId,
      });
      setNewProjectName('');
      setNewProjectDescription('');
      setSelectedTeamId('');
      fetchTeams(); // تحديث الفرق والمشاريع
      setMessage('Project created successfully!');
    } catch (error) {
      setMessage(error.response?.data?.message || 'Error creating project.');
    }
  };

  return (
    <div className="p-8 bg-gray-100 min-h-screen font-sans">
      <h1 className="text-4xl font-extrabold mb-10 text-gray-800 text-center">Project Dashboard</h1>

      {message && (
        <div className="bg-blue-100 border border-blue-400 text-blue-700 px-4 py-3 rounded-lg relative mb-6" role="alert">
          <span className="block sm:inline">{message}</span>
        </div>
      )}

      {/* Form to create a new team */}
      <div className="bg-white p-8 rounded-xl shadow-lg mb-10 border border-gray-200">
        <h2 className="text-2xl font-bold mb-6 text-gray-800">Create New Team</h2>
        <form onSubmit={handleCreateTeam} className="flex flex-col md:flex-row gap-4">
          <input
            type="text"
            value={newTeamName}
            onChange={(e) => setNewTeamName(e.target.value)}
            placeholder="Team Name"
            className="flex-grow p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all duration-200"
            required
          />
          <button type="submit" className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all duration-300 ease-in-out transform hover:scale-105 shadow-md">
            Create Team
          </button>
        </form>
      </div>

      {/* Form to create a new project */}
      <div className="bg-white p-8 rounded-xl shadow-lg mb-10 border border-gray-200">
        <h2 className="text-2xl font-bold mb-6 text-gray-800">Create New Project</h2>
        <form onSubmit={handleCreateProject} className="space-y-4">
          <select
            value={selectedTeamId}
            onChange={(e) => setSelectedTeamId(e.target.value)}
            className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all duration-200"
            required
          >
            <option value="">Select a team</option>
            {teams.map((team) => (
              <option key={team._id} value={team._id}>
                {team.name}
              </option>
            ))}
          </select>
          <input
            type="text"
            value={newProjectName}
            onChange={(e) => setNewProjectName(e.target.value)}
            placeholder="Project Name"
            className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all duration-200"
            required
          />
          <textarea
            value={newProjectDescription}
            onChange={(e) => setNewProjectDescription(e.target.value)}
            placeholder="Project Description (Optional)"
            rows="3"
            className="w-full p-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all duration-200 resize-y"
          ></textarea>
          <button type="submit" className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all duration-300 ease-in-out transform hover:scale-105 shadow-md w-full">
            Create Project
          </button>
        </form>
      </div>

      {/* Display teams and their projects */}
      <div className="space-y-10">
        {teams.length > 0 ? (
          teams.map((team) => (
            <div key={team._id} className="bg-white p-8 rounded-xl shadow-lg border border-gray-200">
              <h3 className="text-3xl font-extrabold mb-4 text-gray-800">Team: {team.name}</h3>
              <p className="text-sm text-gray-500 mb-6">Team ID: {team._id}</p>

              <h4 className="text-xl font-bold mb-4 text-gray-700">Projects:</h4>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                {team.projects && team.projects.length > 0 ? (
                  team.projects.map(project => (
                    <div key={project._id} className="bg-blue-50 p-6 rounded-lg border border-blue-200 shadow-md transform transition-all duration-300 hover:scale-105 hover:shadow-lg">
                      <h5 className="text-xl font-bold text-blue-800 mb-2">{project.name}</h5>
                      <p className="text-gray-700 text-sm mb-3">{project.description || 'No description provided.'}</p>
                      <p className="text-xs text-gray-500">Project ID: {project._id}</p>
                      {/* Here you can add a button to view tasks for the project */}
                    </div>
                  ))
                ) : (
                  <div className="bg-gray-50 p-6 rounded-lg border border-gray-200 shadow-sm">
                    <p className="font-semibold text-lg text-gray-700">No projects found for this team yet.</p>
                  </div>
                )}
              </div>
            </div>
          ))
        ) : (
          <p className="text-xl text-gray-600 text-center p-8 bg-white rounded-xl shadow-lg">
            No teams found. Start by creating a new team!
          </p>
        )}
      </div>
    </div>
  );
};

export default ProjectDashboard;
