import Dashboard from "../dashboard/dashboard";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Run_Detail from "./components/Run_Detail";
import TestSuites from "./components/Test_Suites";
import SuiteDetails from "./components/Suite_Details";
import FlakyTest from "./components/FlakyTest";
import History from "./components/History";
import Navbar from "./components/Navbar";
import JUnitUpload from "./components/Junit_upload";

function App() {
  return (
    <>
      <BrowserRouter>
        <Navbar />
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/runs/:id" element={<Run_Detail />} />
          <Route path="/suites" element={<TestSuites />} />
          <Route path="/suites/:id" element={<SuiteDetails />} />
          <Route path="/flaky-tests" element={<FlakyTest />} />
          <Route path="test-cases/:name" element={<History />} />
          <Route path="/junit-upload" element={<JUnitUpload />} />
        </Routes>
      </BrowserRouter>
    </>
  );
}

export default App;
