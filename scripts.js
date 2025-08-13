const questions = [
  "Little interest or pleasure in doing things",
  "Feeling down, depressed, or hopeless",
  "Trouble falling or staying asleep, or sleeping too much",
  "Feeling tired or having little energy",
  "Poor appetite or overeating",
  "Feeling bad about yourself — or that you are a failure or have let yourself or your family down",
  "Trouble concentrating on things, such as reading the newspaper or watching television",
  "Moving or speaking so slowly that other people could have noticed? Or the opposite — being so fidgety or restless",
  "Thoughts that you would be better off dead or of hurting yourself"
];
const choices = [
  "0 - Not at all",
  "1 - Several days",
  "2 - More than half the days",
  "3 - Nearly every day"
];

let currentQuestion = 0;
let answers = [];

const questionContainer = document.getElementById("question-container");
const resultContainer   = document.getElementById("result-container");
const resultScore       = document.getElementById("result-score");
const resultDetails     = document.getElementById("result-details");
const progressBar       = document.getElementById("progress");
const nextBtn           = document.getElementById("next-btn");
const prevBtn           = document.getElementById("prev-btn");
const actionsContainer  = document.getElementById("actions-container");

// Create particle background
function createParticles() {
  const particlesContainer = document.getElementById("particles");
  for (let i = 0; i < 20; i++) {
    const size = Math.random() * 50 + 20;
    const p = document.createElement("div");
    p.className = "particle";
    p.style.width = `${size}px`;
    p.style.height = `${size}px`;
    p.style.left = `${Math.random() * 100}%`;
    p.style.top = `${Math.random() * 100}%`;
    p.style.animationDelay = `${Math.random() * 5}s`;
    particlesContainer.appendChild(p);
  }
}

// Load a question
function loadQuestion() {
  const qEl = document.createElement("div");
  qEl.className = "question";
  qEl.innerHTML = `
    <div class="question-text">${questions[currentQuestion]}</div>
    <div class="options">
      ${choices.map((c,i) => `
        <div class="option ${answers[currentQuestion]===i?'selected':''}" data-value="${i}">
          ${c}
        </div>
      `).join("")}
    </div>
  `;

  // Option click
  qEl.querySelectorAll(".option").forEach(opt => {
    opt.addEventListener("click", e => {
      qEl.querySelectorAll(".option").forEach(o=>o.classList.remove("selected"));
      opt.classList.add("selected");
      const rv = parseInt(opt.dataset.value);
      answers[currentQuestion] = rv;
      nextBtn.disabled = false;
    });
  });

  questionContainer.innerHTML = "";
  questionContainer.appendChild(qEl);

  // Progress & buttons
  progressBar.style.width = `${((currentQuestion+1)/questions.length)*100}%`;
  prevBtn.disabled = currentQuestion === 0;
  nextBtn.textContent = currentQuestion === questions.length-1 ? "Submit" : "Next →";
  nextBtn.disabled = !(answers[currentQuestion]===0 || answers[currentQuestion]);
}

// Send to backend
function submitAnswers() {
  fetch("/api/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ phq9_scores: answers })
  })
    .then(r => r.json())
    .then(data => {
      if (data.status === "success") {
        questionContainer.style.display = "none";
        actionsContainer.style.display = "none";
        resultContainer.style.display = "block";
        resultScore.innerText = `Score: ${data.total_score} — ${data.severity}`;

        // description
        const desc = document.createElement("p");
        desc.className = "result-desc";
        desc.innerText = data.description;
        resultDetails.appendChild(desc);

        // recommendations
        const recH = document.createElement("h3"); recH.innerText = "Recommendations:";
        const ul = document.createElement("ul");
        data.recommendations.forEach(r => {
          const li = document.createElement("li"); li.innerText = r;
          ul.appendChild(li);
        });
        resultDetails.append(recH, ul);

        // meditation
        const med = data.meditation;
        if (med && med.steps) {
          const medH = document.createElement("h3"); medH.innerText = med.title;
          const medP = document.createElement("p"); medP.innerText = med.description + ` (${med.duration})`;
          const medUl = document.createElement("ol");
          med.steps.forEach(s => {
            const li = document.createElement("li"); li.innerText = s;
            medUl.appendChild(li);
          });
          resultDetails.append(medH, medP, medUl);
        }
      } else {
        resultScore.innerText = "Error: " + data.message;
      }
    })
    .catch(e => {
      resultScore.innerText = "Network error. Please try again.";
      console.error(e);
    });
}

// Next / Prev handlers
nextBtn.addEventListener("click", () => {
  if (currentQuestion < questions.length - 1) {
    currentQuestion++;
    loadQuestion();
  } else {
    submitAnswers();
  }
});
prevBtn.addEventListener("click", () => {
  if (currentQuestion > 0) {
    currentQuestion--;
    loadQuestion();
  }
});

// Init
document.addEventListener("DOMContentLoaded", () => {
  createParticles();
  loadQuestion();
});
