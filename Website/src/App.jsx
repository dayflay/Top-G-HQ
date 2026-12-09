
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
            <a href="#help">Help</a>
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
          <div className="about-content">
            <span className="about-label">TRANSFER CREDIT GUIDE</span>

            <h2>Information</h2>

            <div className="about-divider"></div>

            <p>
              When transferring to The University of Tampa, you will need to provide
              your transcripts, course syllabi, course titles, and credit hours for
              each class. Most of this information can typically be found within your
              course syllabi.

              <br /><br />

              Providing these materials allows the university to evaluate your
              previously completed coursework and determine whether you can receive
              transfer credit and avoid repeating courses you have already taken.
              Below is a step-by-step guide to help you navigate the process and make
              transferring credits to UT easier.
            </p>
          </div>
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
              <h3><span className="step-num">1.</span> Transcript</h3>
              <p>
                A transcript from the school where you took the course.
              </p>
            </div>

            <div className="card">
              <h3><span className="step-num">2.</span> Course Title</h3>
              <p>
                The exact course name and code, for example MATH 201 - Calculus II.
              </p>
            </div>

            <div className="card">
              <h3><span className="step-num">3.</span> Syllabus</h3>
              <p>
                The syllabus from the semester you took the course. This is what
                gets compared to the UT course.
              </p>
            </div>

            <div className="card">
              <h3><span className="step-num">4.</span> Credit Hours</h3>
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
            <iframe
                src="/ut_transfer_map.html"
                title="UTampa Transfer Map"
                style={{
                  width: "100%",
                  aspectRatio: "16 / 9",
                  maxWidth: "900px",
                  display: "block",
                  margin: "0 auto",
                  border: 0,
                  borderRadius: "12px"
                }}
                loading="lazy"
            />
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

        <section id="contact" className="contact-section">
          <h2>Contact Information</h2>

          <p>
            If you have any questions about the credit transfer process,
            please contact the Chair of Mathematics at the University of Tampa.
          </p>

          <div className="contact-card">
            <h3>Leslie Jones</h3>

            <p>Chair, Mathematics; Professor, Mathematics</p>

            <p>
              <strong>Phone:</strong>{" "}
              <a href="tel:8132573578">(813) 257-3578</a>
            </p>

            <p>
              <strong>Email:</strong>{" "}
              <a href="mailto:lbjones@ut.edu">lbjones@ut.edu</a>
            </p>

            <p>
              <strong>Address:</strong> 401 W Kennedy Blvd, Tampa, FL 33606
            </p>

            <p>
              <strong>Mailbox:</strong> Box 140F
            </p>

            <p>
              <strong>Building:</strong>{" "}
              <a
                  href="https://www.ut.edu/campus-buildings"
                  target="_blank"
                  rel="noreferrer"
              >
                Jenkins Technology Building
              </a>
            </p>

            <p>
              <strong>Room:</strong> TECH 673D
            </p>

            <a
                href="https://www.ut.edu/directory/jones-leslie-b"
                target="_blank"
                rel="noreferrer"
                className="contact-button"
            >
              View Faculty Directory
            </a>
          </div>
        </section>


        <section id="help" className="help-section">
          <h2>Helpful Resources</h2>

          <p>
            Need additional information? Use the resources below to learn more
            about the University of Tampa and its campus.
          </p>

          <div className="help-container">

            <div className="help-card">
              <h3>UT Official Admissions Page</h3>
              <p>
                Visit the official University of Tampa admissions website
                for information about admissions and enrollment.
              </p>
              <a
                  href="https://www.ut.edu/admissions/first-year-admissions"
                  target="_blank"
                  rel="noreferrer"
                  className="help-button"
              >
                Visit Admissions Page
              </a>
            </div>

            <div className="help-card">
              <h3>Campus Map</h3>
              <p>
                View the University of Tampa campus map to find buildings
                and locations around campus.
              </p>
              <a
                  href="https://www.ut.edu/about-utampa/campus-map"
                  target="_blank"
                  rel="noreferrer"
                  className="help-button"
              >
                View Campus Map
              </a>
            </div>

            <div className="help-card">
              <h3>Academic Calendar</h3>
              <p>
                View important academic dates, semester schedules,
                registration deadlines, and university holidays.
              </p>
              <a
                  href="https://www.ut.edu/about-utampa/university-services/office-of-the-registrar/academic-calendar"
                  target="_blank"
                  rel="noreferrer"
                  className="help-button"
              >
                View Academic Calendar
              </a>
            </div>

            <div className="help-card">
              <h3>Program Finder</h3>
              <p>
                Explore the different degree programs and academic
                opportunities offered at the University of Tampa.
              </p>
              <a
                  href="https://www.ut.edu/academics/degree-programs"
                  target="_blank"
                  rel="noreferrer"
                  className="help-button"
              >
                Explore Programs
              </a>
            </div>

          </div>
        </section>


        <footer>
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
          <p>© The University of Tampa</p>
        </footer>

      </div>
  );
}

export default App;
