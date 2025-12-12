
import axios from "axios";

const api = axios.create({
  baseURL: "http://localhost:5000",
});

export const getClassStats = () =>
  api.get("/api/classes/stats");

export default api;
