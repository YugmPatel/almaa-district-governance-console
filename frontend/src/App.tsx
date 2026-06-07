import { BrowserRouter, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { AuthProvider } from "./context/AuthContext";
import { AccessVerificationPage } from "./pages/AccessVerificationPage";
import { AuditLogPage } from "./pages/AuditLogPage";
import { ClassesPage } from "./pages/ClassesPage";
import { DashboardPage } from "./pages/DashboardPage";
import { LoginPage } from "./pages/LoginPage";
import { SchoolsPage } from "./pages/SchoolsPage";
import { StaffRolesPage } from "./pages/StaffRolesPage";
import { TermsPage } from "./pages/TermsPage";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<LoginPage />} />
          <Route element={<Layout />}>
            <Route index element={<DashboardPage />} />
            <Route path="/schools" element={<SchoolsPage />} />
            <Route path="/terms" element={<TermsPage />} />
            <Route path="/roles" element={<StaffRolesPage />} />
            <Route path="/classes" element={<ClassesPage />} />
            <Route path="/audit" element={<AuditLogPage />} />
            <Route path="/verification" element={<AccessVerificationPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

