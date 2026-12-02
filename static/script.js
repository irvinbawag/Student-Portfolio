const typingTextElement = document.getElementById("typing-text");
const text = typingTextElement ? typingTextElement.dataset.text : "";

let index = 0;

function typeWriter() {
  if (typingTextElement && index < text.length) {
    typingTextElement.textContent += text.charAt(index);
    index++;
    setTimeout(typeWriter, 70);
  }
}

function openImage(src) {
  document.getElementById("imageModal").style.display = "flex";
  document.getElementById("modalImg").src = src;
}

function closeImage() {
  document.getElementById("imageModal").style.display = "none";
}

window.onload = function () {
  typeWriter();

  const darkModeToggle = document.getElementById("darkModeToggle");

  if (darkModeToggle) {
    if (localStorage.getItem("theme") === "dark") {
      document.body.classList.add("dark-mode");
    }

    darkModeToggle.addEventListener("click", () => {
      document.body.classList.toggle("dark-mode");

      if (document.body.classList.contains("dark-mode")) {
        localStorage.setItem("theme", "dark");
      } else {
        localStorage.setItem("theme", "light");
      }
    });
  }
};
