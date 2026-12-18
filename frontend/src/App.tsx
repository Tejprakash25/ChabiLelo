import { Route, Routes } from "react-router-dom";
import { LandingPage } from "./pages/LandingPage";
import { LoginPage } from "./pages/LoginPage";
import { AdminDashboard } from "./pages/admin/AdminDashboard";
import { HotelDashboard } from "./pages/hotel/HotelDashboard";
import { MemberStatusPage } from "./pages/member/MemberStatusPage";
import { MemberDiscoverPage } from "./pages/member/MemberDiscoverPage";

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/admin/*" element={<AdminDashboard />} />
      <Route path="/hotel/*" element={<HotelDashboard />} />
      <Route path="/member" element={<MemberStatusPage />} />
      <Route path="/member/discover" element={<MemberDiscoverPage />} />
    </Routes>
  );
}
