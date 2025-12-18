import { useEffect, useState } from "react";
import axios from "axios";

export default function Profile() {
  const userId = localStorage.getItem("user_id");
  const token = localStorage.getItem("token");

  const [profile, setProfile] = useState({
    skills: "",
    experience_level: "",
    preferred_location: "",
    preferred_role: ""
  });

  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState("");

  const fetchProfile = async () => {
    try {
      const res = await axios.get(
        `http://127.0.0.1:5000/api/profile/${userId}`,
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      );
      setProfile(res.data);
      setLoading(false);
    } catch (err) {
      console.log(err);
    }
  };

  const updateProfile = async () => {
    try {
      const res = await axios.put(
        `http://127.0.0.1:5000/api/profile/${userId}`,
        profile,
        {
          headers: { Authorization: `Bearer ${token}` }
        }
      );
      setMessage(res.data.message);
    } catch (err) {
      console.log(err);
    }
  };

  useEffect(() => {
    fetchProfile();
  }, []);

  if (loading) return <p>Loading profile...</p>;

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      <div className="max-w-lg mx-auto bg-white p-6 rounded-xl shadow">
        <h1 className="text-2xl font-bold mb-4 text-center">My Profile</h1>

        {message && <p className="text-green-600 mb-3">{message}</p>}

        <label className="block mb-2 font-semibold">Skills</label>
        <textarea
          className="w-full border p-2 rounded mb-4"
          value={profile.skills}
          onChange={(e) =>
            setProfile({ ...profile, skills: e.target.value })
          }
        />

        <label className="block mb-2 font-semibold">Experience Level</label>
        <select
          className="w-full border p-2 rounded mb-4"
          value={profile.experience_level}
          onChange={(e) =>
            setProfile({ ...profile, experience_level: e.target.value })
          }
        >
          <option value="fresher">Fresher</option>
          <option value="junior">0–2 years</option>
          <option value="mid">2–5 years</option>
        </select>

        <label className="block mb-2 font-semibold">Preferred Location</label>
        <input
          className="w-full border p-2 rounded mb-4"
          value={profile.preferred_location}
          onChange={(e) =>
            setProfile({ ...profile, preferred_location: e.target.value })
          }
        />

        <label className="block mb-2 font-semibold">Preferred Role</label>
        <input
          className="w-full border p-2 rounded mb-4"
          value={profile.preferred_role}
          onChange={(e) =>
            setProfile({ ...profile, preferred_role: e.target.value })
          }
        />

        <button
          onClick={updateProfile}
          className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700"
        >
          Save Changes
        </button>
      </div>
    </div>
  );
}