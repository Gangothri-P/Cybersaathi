const scenarios = {
  1: {
    title: "Phishing SMS",
    steps: [
      {
        text: "You receive: “Your bank account will be blocked in 2 hours. Click https://secure-bank-login.xyz to verify now.” What do you do?",
        options: [
          { text: "Click the link and enter details", next: "wrong1" },
          { text: "Call the official bank number from the app/website", next: "correct1" },
          { text: "Reply to the SMS asking for more info", next: "wrong1" }
        ]
      },
      // you can add more steps if needed
    ],
    endings: {
      wrong1: "Wrong. Never click links in unexpected messages. Always use official channels.",
      correct1: "Correct! Always verify through official app or known phone number."
    }
  },
  2: {
    title: "Digital Arrest",
    steps: [
      {
        text: "A person on video call claims to be from cyber cell and says there is a warrant against you. They demand immediate payment. What do you do?",
        options: [
          { text: "Pay to avoid arrest", next: "wrong2" },
          { text: "Hang up and call 1930 or local police", next: "correct2" },
          { text: "Share Aadhaar / OTP to prove innocence", next: "wrong2" }
        ]
      }
    ],
    endings: {
      wrong2: "Wrong. Digital arrest is a pure scam. Police never demand money over video call.",
      correct2: "Correct. Hang up immediately and report on 1930 / cybercrime.gov.in."
    }
  },
  3: {
    title: "Malicious APK",
    steps: [
      {
        text: "A friend forwards an APK saying “This is the new free movie app”. It asks for Accessibility permission. What do you do?",
        options: [
          { text: "Install and give all permissions", next: "wrong3" },
          { text: "Refuse and only install from Play Store", next: "correct3" },
          { text: "Install but deny permissions", next: "partial3" }
        ]
      }
    ],
    endings: {
      wrong3: "Very dangerous. Accessibility + unknown APK = almost full device control.",
      correct3: "Perfect. Only install apps from official stores.",
      partial3: "Better, but still risky. Prefer official stores only."
    }
  }
};

let current = null;
let stepIndex = 0;

function startScenario(id) {
  current = scenarios[id];
  stepIndex = 0;
  document.getElementById("menu").style.display = "none";
  showStep();
}

function showStep() {
  const box = document.getElementById("scenario");
  box.style.display = "block";
  const step = current.steps[stepIndex];

  if (!step) return;

  let html = `<h2>${current.title}</h2><p>${step.text}</p>`;
  step.options.forEach(opt => {
    html += `<div class="option" onclick="choose('${opt.next}')">${opt.text}</div>`;
  });
  box.innerHTML = html;
}

function choose(key) {
  const box = document.getElementById("scenario");
  if (current.endings[key]) {
    box.innerHTML = `<h2>Result</h2><p>${current.endings[key]}</p>
                     <button onclick="location.reload()">Try Another Scenario</button>`;
  }
}