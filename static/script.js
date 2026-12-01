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
const addProjectBtn =
    document.getElementById("addProjectBtn");

const projectModal =
    document.getElementById("projectModal");

const closeProjectModal =
    document.getElementById("closeProjectModal");

const cancelProjectBtn =
    document.getElementById("cancelProjectBtn");

if(addProjectBtn){

    addProjectBtn.addEventListener("click", () => {
        projectModal.style.display = "flex";
    });

    closeProjectModal.addEventListener("click", () => {
        projectModal.style.display = "none";
    });

    cancelProjectBtn.addEventListener("click", () => {
        projectModal.style.display = "none";
    });

    window.addEventListener("click", (e) => {
        if(e.target === projectModal){
            projectModal.style.display = "none";
        }
    });
}

const projectForm = document.getElementById("projectForm");
const savedProjectsContainer = document.getElementById("savedProjects");

if (projectForm && savedProjectsContainer) {
    const projectStorageKey = "portfolioProjects";
    let savedProjects = JSON.parse(localStorage.getItem(projectStorageKey) || "[]");

    function renderProject(project) {
        const card = document.createElement("article");
        card.className = "project-card";

        const content = document.createElement("div");
        content.className = "project-content";

        const title = document.createElement("h3");
        title.textContent = project.title;
        content.appendChild(title);

        const description = document.createElement("p");
        description.textContent = project.description;
        content.appendChild(description);

        const tools = document.createElement("p");
        const toolsLabel = document.createElement("strong");
        toolsLabel.textContent = "Tools: ";
        tools.append(toolsLabel, document.createTextNode(project.tools));
        content.appendChild(tools);

        const projectUrl = new URL(project.link);
        if (projectUrl.protocol === "http:" || projectUrl.protocol === "https:") {
            const link = document.createElement("a");
            link.href = projectUrl.href;
            link.target = "_blank";
            link.rel = "noopener noreferrer";
            link.className = "project-btn";
            link.textContent = "View Project →";
            content.appendChild(link);
        }

        const removeButton = document.createElement("button");
        removeButton.type = "button";
        removeButton.className = "project-delete-btn";
        removeButton.textContent = "Remove Project";
        removeButton.addEventListener("click", () => {
            savedProjects = savedProjects.filter((savedProject) => savedProject.id !== project.id);
            localStorage.setItem(projectStorageKey, JSON.stringify(savedProjects));
            card.remove();
        });
        content.appendChild(removeButton);

        card.appendChild(content);
        savedProjectsContainer.appendChild(card);
    }

    savedProjects.forEach(renderProject);

    projectForm.addEventListener("submit", (event) => {
        event.preventDefault();

        const formData = new FormData(projectForm);
        const projectLink = document.getElementById("projectLink");
        const project = {
            id: `${Date.now()}-${Math.random().toString(36).slice(2)}`,
            title: formData.get("title").trim(),
            link: formData.get("link").trim(),
            description: formData.get("description").trim(),
            tools: formData.get("tools").trim()
        };

        let projectUrl;
        try {
            projectUrl = new URL(project.link);
        } catch {
            projectLink.setCustomValidity("Enter a valid website or GitHub URL.");
            projectLink.reportValidity();
            return;
        }

        if (projectUrl.protocol !== "http:" && projectUrl.protocol !== "https:") {
            projectLink.setCustomValidity("Project links must use http or https.");
            projectLink.reportValidity();
            return;
        }

        projectLink.setCustomValidity("");
        savedProjects.push(project);
        localStorage.setItem(projectStorageKey, JSON.stringify(savedProjects));
        renderProject(project);
        projectForm.reset();
        projectModal.style.display = "none";
    });

    document.getElementById("projectLink").addEventListener("input", (event) => {
        event.target.setCustomValidity("");
    });
}
