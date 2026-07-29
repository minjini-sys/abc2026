import { BrowserRouter, Routes, Route, Navigate } from "react-router";
import Onboarding from "./screens/Onboarding";
import Home from "./screens/Home";
import CallWarning from "./screens/CallWarning";
import Verdict from "./screens/Verdict";
import Family from "./screens/Family";
import History from "./screens/History";
import Settings from "./screens/Settings";
import Gallery from "./screens/Gallery";

function RootRedirect() {
  const onboarded = typeof window !== "undefined" && localStorage.getItem("callsafe-onboarded") === "1";
  return <Navigate to={onboarded ? "/home" : "/onboarding"} replace />;
}

export default function App() {
  // Gallery wraps each mockup in its own MemoryRouter (see Gallery.tsx), so it
  // must render outside the app's BrowserRouter — nesting Router inside Router throws.
  if (typeof window !== "undefined" && window.location.pathname === "/gallery") {
    return <Gallery />;
  }

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<RootRedirect />} />
        <Route path="/onboarding" element={<Onboarding />} />
        <Route path="/home" element={<Home />} />
        <Route path="/call-warning" element={<CallWarning />} />
        <Route path="/verdict" element={<Verdict />} />
        <Route path="/family" element={<Family />} />
        <Route path="/history" element={<History />} />
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </BrowserRouter>
  );
}
