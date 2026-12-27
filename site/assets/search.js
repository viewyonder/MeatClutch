const controls = document.querySelector(".filters");
const search = document.querySelector("#search");
const principle = document.querySelector("#principle");
const questions = [...document.querySelectorAll("#questions a")];
function filterQuestions() {
  const words = search.value.toLowerCase().trim().split(/\s+/);
  let count = 0;
  for (const link of questions) {
    const text = (link.textContent + " " + link.dataset.title).toLowerCase();
    link.hidden = !words.every(word => text.includes(word)) ||
      (principle.value !== "" && !link.dataset.principles.split(" ").includes(principle.value));
    if (!link.hidden) count++;
  }
  document.querySelector("#count").textContent = count
    ? count + (count === 1 ? " question" : " questions")
    : "No matches. Try a shorter search or choose all principles.";
}
controls.hidden = false;
search.addEventListener("input", filterQuestions);
principle.addEventListener("change", filterQuestions);
window.addEventListener("pageshow", filterQuestions);
