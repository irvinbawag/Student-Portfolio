const text =
  "I am Irvin Latrell L. Bawag, a 3rd Year Information Technology student and future software developer passionate about technology, programming, and innovation.";

let index = 0;

function typeWriter() {
  if (document.getElementById("typing-text") && index < text.length) {
    document.getElementById("typing-text").innerHTML += text.charAt(index);
    index++;
    setTimeout(typeWriter, 70);
  }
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
      function openImage(src){
    document.getElementById("imageModal").style.display = "flex";
    document.getElementById("modalImg").src = src;
}

function closeImage(){
    document.getElementById("imageModal").style.display = "none";
}
    });
  }
};
