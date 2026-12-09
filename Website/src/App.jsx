
import "./App.css";
import utSeal from "./assets/utampa-seal.jpeg";
import formPage1 from "./assets/form-preview/page-1.png";
import formPage2 from "./assets/form-preview/page-2.png";

function App() {
  return (
      <div className="app">

        <nav className="navbar">
          <a href="#home" className="nav-brand">
            <img
                src={utSeal}
                alt="University of Tampa Spartans logo"
                className="nav-logo"
            />
            <h2>University of Tampa</h2>
          </a>

          <div className="nav-links">
            <a href="#home">Home</a>
            <a href="#about">Information</a>
            <a href="#instructions">Instructions</a>
            <a href="#map">Map</a>
            <a href="#form">Form</a>
            <a href="#contact">Contact</a>
          </div>
        </nav>

        <section id="home" className="hero">
          <div className="hero-content">
            <p>WELCOME TO</p>

            <h1>
              University of Tampa
              <span className="hero-title-break">Credit Transfer</span>
            </h1>

            <p className="description">
              Welcome to the official UT Transfer Page.

              This is the official process for transferring credits into the
              University of Tampa.
            </p>

            <button onClick={() => (window.location.href = "#about")}>
              Get Started
            </button>
          </div>
        </section>

        <section id="about" className="about">
          <h2>Information</h2>

          <p>
            When transferring into The University of Tampa, you will need your
            transcripts, syllabi, course title, and finally the credit hours for each course.
            Typically just providing the syllabi will have most of this information you need.
            This is so you can receive credit for classes you've already taken in the past and be exempt
            from taking a class you've already completed. Below is our guide on
            how to get started with the process and make transferring into UT easier
            for you.
          </p>
        </section>

        <section id="instructions" className="instructions">
          <h2>How to Get Your Course Checked</h2>

          <p>
            Our review bot checks your transfer paperwork by email and replies
            automatically. A course has to be at least 80% similar to a UT
            course to transfer. Send everything below in one email so it can
            review your course.
          </p>

          <div className="cards">

            <div className="card">
              <h3>1. Transcript</h3>
              <p>
                A transcript from the school where you took the course.
              </p>
            </div>

            <div className="card">
              <h3>2. Course Title</h3>
              <p>
                The exact course name and code, for example MATH 201 - Calculus II.
              </p>
            </div>

            <div className="card">
              <h3>3. Syllabus</h3>
              <p>
                The syllabus from the semester you took the course. This is what
                gets compared to the UT course.
              </p>
            </div>

            <div className="card">
              <h3>4. Credit Hours</h3>
              <p>
                How many credit hours the course was worth at your school.
              </p>
            </div>

          </div>

          <p className="email-note">
            Email all four items to{" "}
            <a
                href="mailto:Utampacourseapproval@gmail.com"
                className="email-link"
            >
              <b>Utampacourseapproval@gmail.com</b>
            </a>{" "}
            and the bot will reply after checking your paperwork. If anything is
            missing it will tell you what to add.
          </p>

          <ul className="send-checklist">
            <li>Transcript</li>
            <li>Syllabus</li>
            <li>Course title</li>
            <li>Credit hours</li>
          </ul>
          <p className="checklist-note">Attach all four before you hit send.</p>
        </section>

        <section id="map" className="map-section">
          <h2>Course Transfer Map</h2>

          <div className="map-container">
            {<iframe
              src="/ut_transfer_map.html"
              title="UTampa Transfer Map"
              style={{ width: "100%", aspectRatio: "16 / 9", maxWidth: "900px", display: "block", margin: "0 auto", border: 0, borderRadius: "12px" }}
              loading="lazy"
            />}
          </div>
        </section>

        <section id="form" className="form-section">
          <h2>Transient Credit Request</h2>

          <p>
            Download the Transient Credit Request form, fill it out, then email
            it with your transcript and syllabus.
          </p>

          <div className="form-actions">
            <a
                className="action-btn"
                href="/TransientForm.pdf"
                download="TransientForm.pdf"
            >
              Download form
            </a>

            <a
                className="action-btn secondary-action"
                href="mailto:Utampacourseapproval@gmail.com?subject=Transient%20Credit%20Request&body=Please%20find%20my%20completed%20Transient%20Credit%20Request%20form%20attached%2C%20along%20with%20my%20transcript%20and%20syllabus."
            >
              Email form
            </a>
          </div>

          <div className="form-preview">
            <img
                src={formPage1}
                alt="Transient Credit Request form page 1"
            />
            <img
                src={formPage2}
                alt="Transient Credit Request form page 2"
            />
          </div>
        </section>

        <footer id="contact">
          <img
              src={utSeal}
              alt="University of Tampa Spartans logo"
              className="footer-logo"
          />
          <p>
            <a
                href="mailto:Utampacourseapproval@gmail.com"
                className="email-link"
            >
              Utampacourseapproval@gmail.com
            </a>
          </p>
          <p>©The University of Tampa</p>
        </footer>

      </div>
  );
}

export default App;
