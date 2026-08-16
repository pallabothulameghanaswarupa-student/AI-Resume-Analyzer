import { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [jobDescription, setJobDescription] = useState("");
  const [result, setResult] = useState(null);
  const [message, setMessage] = useState("");
  const [downloading, setDownloading] = useState(false);

  const handleFileChange = (event) => {
    const selectedFile = event.target.files[0];

    setFile(selectedFile);
    setResult(null);
    setMessage("");
  };

  const uploadResume = async () => {
    if (!file) {
      setMessage("Please select a PDF resume first.");
      return;
    }

    const formData = new FormData();

    formData.append("resume", file);
    formData.append("job_description", jobDescription);

    try {
      setMessage("Analyzing your resume...");

      const response = await axios.post(
        "http://127.0.0.1:5000/upload",
        formData
      );

      setResult(response.data);
      setMessage("");
    } catch (error) {
      console.error(error);

      setMessage(
        "Something went wrong while analyzing the resume."
      );
    }
  };

  const downloadReport = async () => {
    if (!result) {
      return;
    }

    try {
      setDownloading(true);

      const response = await axios.post(
        "http://127.0.0.1:5000/download-report",
        result,
        {
          responseType: "blob",
        }
      );

      const url = window.URL.createObjectURL(
        new Blob([response.data], {
          type: "application/pdf",
        })
      );

      const link = document.createElement("a");

      link.href = url;
      link.setAttribute(
        "download",
        "AI_Resume_Analysis_Report.pdf"
      );

      document.body.appendChild(link);

      link.click();

      link.remove();

      window.URL.revokeObjectURL(url);

      setDownloading(false);
    } catch (error) {
      console.error(error);

      setDownloading(false);

      setMessage(
        "Unable to download the report."
      );
    }
  };

  return (
    <div className="app">

      {/* HEADER */}

      <header className="header">

        <div className="logo">
          🤖 AI Resume Analyzer
        </div>

        <p>
          Smart resume analysis for better career opportunities
        </p>

      </header>


      <main className="container">

        {/* UPLOAD CARD */}

        <section className="upload-card">

          <h1>
            Analyze Your Resume
          </h1>

          <p>
            Upload your PDF resume and compare it
            with a job description.
          </p>


          {/* UPLOAD */}

          <label className="upload-box">

            <span className="upload-icon">
              📄
            </span>

            <span>
              {file
                ? file.name
                : "Choose your PDF resume"}
            </span>

            <input
              type="file"
              accept=".pdf"
              onChange={handleFileChange}
            />

          </label>


          {/* JOB DESCRIPTION */}

          <div className="job-box">

            <h3>
              🎯 Job Description
            </h3>

            <p>
              Paste the job description here to compare
              it with your resume.
            </p>

            <textarea
              value={jobDescription}
              onChange={(event) =>
                setJobDescription(event.target.value)
              }
              placeholder="Example: We are looking for a Python developer with SQL, React, Machine Learning and GitHub skills."
              rows="7"
            />

          </div>


          {/* ANALYZE BUTTON */}

          {file && (

            <button
              className="analyze-button"
              onClick={uploadResume}
            >
              🔍 Analyze Resume
            </button>

          )}


          {message && (

            <p className="message">
              {message}
            </p>

          )}

        </section>


        {/* RESULTS */}

        {result && (

          <section className="results">

            <h2>
              Resume Analysis
            </h2>


            {/* RESUME SCORE */}

            <div className="score-card">

              <div>

                <h3>
                  ⭐ Resume Score
                </h3>

                <p>
                  Overall resume quality
                </p>

              </div>


              <div className="score">

                {result.score}

                <span>
                  /100
                </span>

              </div>

            </div>


            {/* JOB MATCH */}

            {jobDescription.trim() && (

              <div className="card">

                <h3>
                  🎯 Job Match Analysis
                </h3>


                <div className="overall-match">

                  <div className="match-number">

                    {result.job_match_percentage}%

                  </div>


                  <div>

                    <h4>
                      Overall Job Match
                    </h4>

                    <p>
                      Based on skills, education,
                      projects and experience.
                    </p>

                  </div>

                </div>


                <div className="match-grid">

                  <div className="match-box">

                    <h4>
                      🛠️ Skills
                    </h4>

                    <strong>
                      {result.skills_match}%
                    </strong>

                  </div>


                  <div className="match-box">

                    <h4>
                      🎓 Education
                    </h4>

                    <strong>
                      {result.education_match}%
                    </strong>

                  </div>


                  <div className="match-box">

                    <h4>
                      📁 Projects
                    </h4>

                    <strong>
                      {result.project_match}%
                    </strong>

                  </div>


                  <div className="match-box">

                    <h4>
                      💼 Experience
                    </h4>

                    <strong>
                      {result.experience_match}%
                    </strong>

                  </div>

                </div>


                <h4 className="section-title">
                  ✅ Matching Skills
                </h4>


                {result.matching_skills &&
                result.matching_skills.length > 0 ? (

                  <div className="skills">

                    {result.matching_skills.map(
                      (skill) => (

                        <span key={skill}>
                          {skill}
                        </span>

                      )
                    )}

                  </div>

                ) : (

                  <p>
                    No matching skills found.
                  </p>

                )}


                <h4 className="section-title">
                  ⚠️ Missing Skills
                </h4>


                {result.missing_skills &&
                result.missing_skills.length > 0 ? (

                  <div className="skills">

                    {result.missing_skills.map(
                      (skill) => (

                        <span key={skill}>
                          {skill}
                        </span>

                      )
                    )}

                  </div>

                ) : (

                  <p>
                    No missing skills detected.
                  </p>

                )}

              </div>

            )}


            {/* CONTACT */}

            <div className="card">

              <h3>
                👤 Contact Information
              </h3>

              <p>
                <strong>
                  📧 Email:
                </strong>{" "}

                {result.email}

              </p>

              <p>
                <strong>
                  📱 Phone:
                </strong>{" "}

                {result.phone}

              </p>

            </div>


            {/* SKILLS */}

            <div className="card">

              <h3>
                🛠️ Skills Detected
              </h3>


              {result.skills &&
              result.skills.length > 0 ? (

                <div className="skills">

                  {result.skills.map(
                    (skill) => (

                      <span key={skill}>
                        {skill}
                      </span>

                    )
                  )}

                </div>

              ) : (

                <p>
                  No matching skills found.
                </p>

              )}

            </div>


            {/* STRENGTHS */}

            <div className="card">

              <h3>
                💪 Strengths
              </h3>


              {result.strengths &&
              result.strengths.length > 0 ? (

                <ul>

                  {result.strengths.map(
                    (strength) => (

                      <li key={strength}>
                        {strength}
                      </li>

                    )
                  )}

                </ul>

              ) : (

                <p>
                  No strengths detected.
                </p>

              )}

            </div>


            {/* SUGGESTIONS */}

            <div className="card">

              <h3>
                💡 Suggestions
              </h3>


              {result.suggestions &&
              result.suggestions.length > 0 ? (

                <ul>

                  {result.suggestions.map(
                    (suggestion) => (

                      <li key={suggestion}>
                        {suggestion}
                      </li>

                    )
                  )}

                </ul>

              ) : (

                <p>
                  No suggestions.
                </p>

              )}

            </div>


            {/* RESUME IMPROVEMENT */}

            <div className="card improvement-card">

              <h3>
                🚀 Resume Improvement
              </h3>

              <p className="improvement-intro">
                Here are some ways you can improve
                your resume based on the analysis.
              </p>


              {result.improvement_suggestions &&
              result.improvement_suggestions.length > 0 ? (

                <ul className="improvement-list">

                  {result.improvement_suggestions.map(
                    (suggestion, index) => (

                      <li key={index}>

                        <span>
                          💡
                        </span>

                        {suggestion}

                      </li>

                    )
                  )}

                </ul>

              ) : (

                <p>
                  Your resume looks good based
                  on the current analysis.
                </p>

              )}

            </div>


            {/* DOWNLOAD REPORT */}

            <div className="card download-card">

              <h3>
                📥 Download Your Report
              </h3>

              <p>
                Save your complete resume analysis
                as a PDF report.
              </p>

              <button
                className="download-button"
                onClick={downloadReport}
                disabled={downloading}
              >

                {downloading
                  ? "Preparing Report..."
                  : "📥 Download Analysis Report"}

              </button>

            </div>

          </section>

        )}

      </main>


      <footer>

        <p>
          AI Resume Analyzer • Built with React + Flask
        </p>

      </footer>

    </div>
  );
}

export default App;