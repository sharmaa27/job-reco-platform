import { useState } from "react";
import axios from "axios";
import { useNavigate, Link } from "react-router-dom";

export default function Register() {
  const [form, setForm] = useState({
    name: "",
    email: "",
    password: "",
    skills: "",
    experience_level: "fresher",
    preferred_location: "",
    preferred_role: "",
  });
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    try {
      const res = await axios.post(
        "http://127.0.0.1:5000/api/auth/register",
        form
      );

      // save token & user id, then go to dashboard
      localStorage.setItem("token", res.data.access_token);
      localStorage.setItem("user_id", res.data.user_id);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.error || "Registration failed");
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-100">
      <div className="bg-white p-8 rounded-xl shadow-lg w-full max-w-md">
        <h1 className="text-2xl font-bold mb-4 text-center">
          Create your account
        </h1>
        {error && <p className="text-red-500 mb-2 text-sm">{error}</p>}

        <form onSubmit={handleSubmit} className="space-y-3">
          <input
            name="name"
            placeholder="Full Name"
            className="w-full border rounded px-3 py-2"
            value={form.name}
            onChange={handleChange}
          />
          <input
            type="email"
            name="email"
            placeholder="Email"
            className="w-full border rounded px-3 py-2"
            value={form.email}
            onChange={handleChange}
          />
          <input
            type="password"
            name="password"
            placeholder="Password"
            className="w-full border rounded px-3 py-2"
            value={form.password}
            onChange={handleChange}
          />

          <textarea
            name="skills"
            placeholder="Skills (comma separated: python, react, sql)"
            className="w-full border rounded px-3 py-2"
            rows={2}
            value={form.skills}
            onChange={handleChange}
          />

          <select
            name="experience_level"
            className="w-full border rounded px-3 py-2"
            value={form.experience_level}
            onChange={handleChange}
          >
            <option value="fresher">Fresher</option>
            <option value="junior">0–2 years</option>
            <option value="mid">2–5 years</option>
          </select>

          <input
            name="preferred_location"
            placeholder="Preferred Location (e.g. Bangalore, Remote)"
            className="w-full border rounded px-3 py-2"
            value={form.preferred_location}
            onChange={handleChange}
          />

          <input
            name="preferred_role"
            placeholder="Preferred Role (e.g. Backend Developer)"
            className="w-full border rounded px-3 py-2"
            value={form.preferred_role}
            onChange={handleChange}
          />

          <button className="w-full bg-blue-600 text-white py-2 rounded hover:bg-blue-700">
            Register
          </button>
        </form>

        <p className="text-sm text-center mt-4">
          Already have an account?{" "}
          <Link to="/login" className="text-blue-600 hover:underline">
            Login
          </Link>
        </p>
      </div>
    </div>
  );
}