"use strict";

const all = (selector) => document.querySelectorAll(selector);

// Countdown timers
all(".countdown").forEach((el) => {
  const end = new Date(el.dataset.end).getTime();
  const tick = () => {
    const left = Math.floor((end - Date.now()) / 1000);
    if (left <= 0) {
      el.textContent = "Time's up! Refresh the page.";
      return;
    }
    const d = Math.floor(left / 86400), h = Math.floor(left / 3600) % 24;
    const m = Math.floor(left / 60) % 60, s = left % 60;
    el.textContent = `${el.dataset.label} ${d}d ${h}h ${m}m ${s}s`;
    setTimeout(tick, 1000);
  };
  tick();
});

// Cards fade in while scrolling
if ("IntersectionObserver" in window) {
  document.documentElement.classList.add("js");
  const watcher = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("shown");
        watcher.unobserve(entry.target);
      }
    });
  });
  all(".reveal").forEach((card) => watcher.observe(card));
}

// Campus filter buttons
all("#filters button").forEach((button) => {
  button.addEventListener("click", () => {
    all("#filters button").forEach((b) => b.classList.toggle("active", b === button));
    all(".nominee").forEach((card) => {
      const wanted = button.dataset.filter;
      card.hidden = wanted !== "all" && card.dataset.campus !== wanted;
    });
  });
});

// Ask "are you sure?" before voting
const dialog = document.getElementById("confirm");
if (dialog) {
  all(".choose").forEach((button) => {
    button.addEventListener("click", () => {
      document.getElementById("nominee-id").value = button.dataset.id;
      document.getElementById("nominee-name").textContent = button.dataset.name;
      dialog.showModal();
    });
  });
  document.getElementById("cancel").addEventListener("click", () => dialog.close());
  dialog.querySelector("form").addEventListener("submit", (event) => {
    event.target.querySelector("button").disabled = true; // no double clicks
  });
}

// Show / hide password
all("input[type=password]").forEach((input) => {
  const toggle = document.createElement("button");
  toggle.type = "button";
  toggle.className = "link";
  toggle.textContent = "Show password";
  toggle.addEventListener("click", () => {
    const hidden = input.type === "password";
    input.type = hidden ? "text" : "password";
    toggle.textContent = hidden ? "Hide password" : "Show password";
  });
  input.after(toggle);
});

// Animated result bars
setTimeout(() => {
  all(".bar span").forEach((bar) => { bar.style.width = `${bar.dataset.width}%`; });
}, 200);

// Confetti for a new vote and for the winner
if (document.querySelector(".toast.celebrate, [data-confetti]")) {
  const colors = ["#1596d8", "#f2a641", "#ee7f4b", "#7bbf6a"];
  for (let i = 0; i < 90; i++) {
    const piece = document.createElement("i");
    piece.className = "confetti";
    piece.style.left = `${Math.random() * 100}vw`;
    piece.style.background = colors[i % colors.length];
    piece.style.animationDelay = `${Math.random() * 1.5}s`;
    document.body.append(piece);
    setTimeout(() => piece.remove(), 5000);
  }
}
