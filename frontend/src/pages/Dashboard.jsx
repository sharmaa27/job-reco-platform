import { useEffect, useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

export default function Dashboard() {
  const [jobs, setJobs] = useState([]);
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();
  const userId = localStorage.getItem("user_id");
  const token = localStorage.getItem("token");

  const fetchRecommendations = async () => {
    setLoading(true);
    try {
      const res = await axios.get(
        `http://127.0.0.1:5000/api/recommendations/${userId}`,
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );
      setJobs(res.data);
    } catch (err) {
      console.error(err);
    }
    setLoading(false);
  };

  const applyJob = async (jobId) => {
    try {
      const res = await axios.post(
        "http://127.0.0.1:5000/api/apply",
        { job_id: jobId },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      alert(res.data.message);
    } catch (err) {
      console.error(err);
      alert("Error applying for job");
    }
  };

  const logout = () => {
    localStorage.clear();
    navigate("/login");
  };

  useEffect(() => {
    fetchRecommendations();
  }, []);

  return (
    <div className="min-h-screen bg-gray-100 p-8">
      {/* Header */}
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold">Recommended Jobs</h1>

        <button
          onClick={logout}
          className="bg-gray-200 px-4 py-2 rounded-lg hover:bg-gray-300 transition"
        >
          Logout
        </button>
      </div>

      {loading && <p className="text-lg">Loading...</p>}

      {/* Jobs List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {jobs.map((job) => (
          <div
            key={job.id}
            className="bg-white p-6 rounded-xl shadow hover:shadow-lg transition border"
          >
            <h2 className="text-xl font-semibold mb-1">{job.title}</h2>
            <p className="text-gray-600 mb-2">
              {job.company} — {job.location}
            </p>

            <p className="text-sm font-medium mb-4">
              Match Score:{" "}
              <span className="text-blue-600 font-bold">
                {job.match_score.toFixed(2)}%
              </span>
            </p>

            <button
              onClick={() => applyJob(job.id)}
              className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 transition"
            >
              Apply
            </button>
            <button
              onClick={() => navigate("/profile")}
              className="bg-gray-200 px-4 py-2 rounded hover:bg-gray-300"
            >
              My Profile
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}