import "./App.css";
import utSeal from "./assets/utampa-seal.jpeg";

function App() {
  return (
      <div className="app">

        <nav className="navbar">
          <a href="#home" className="nav-brand">
            <img src={utSeal} alt="University of Tampa Spartans logo" className="nav-logo" />
            <h2>University of Tampa</h2>
          </a>

          <div className="nav-links">
            <a href="#home">Home</a>
            <a href="#about">About</a>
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

              This is the official process for transferring credits into the University of Tampa.
            </p>

            <button onClick={() => alert("Steps: ")}>
              Get Started
            </button>
          </div>
        </section>

        <section id="about" className="about">
          <h2>Information</h2>

          <p>
            This website is designed to help make the transfer process easier for you to understand the process for transferring classes into UT.
          </p>

          <div className="cards">

            <div className="card">
              <h3>Community</h3>
              <p>
                
              </p>
            </div>

            <div className="card">
              <h3>Projects</h3>
              <p>
                
              </p>
            </div>

            <div className="card">
              <h3>Future</h3>
              <p>
                More features and pages coming in the future.
              </p>
            </div>

          </div>
        </section>

        <footer id="contact">
          <img src={utSeal} alt="University of Tampa Spartans logo" className="footer-logo" />
          <p>©The University of Tampa</p>
        </footer>

      </div>
  );
}

export default App;
