const sound = document.querySelector("#sound");
let audio;
function jingle(notes) {
  if (sound.getAttribute("aria-pressed") !== "true") return;
  audio ??= new AudioContext();
  audio.resume();
  notes.forEach((frequency, index) => {
    const tone = audio.createOscillator();
    const gain = audio.createGain();
    const start = audio.currentTime + index * 0.085;
    tone.type = "square";
    tone.frequency.value = frequency;
    gain.gain.setValueAtTime(0.045, start);
    gain.gain.exponentialRampToValueAtTime(0.001, start + 0.15);
    tone.connect(gain).connect(audio.destination);
    tone.start(start);
    tone.stop(start + 0.15);
  });
}
sound.onclick = () => {
  const on = sound.getAttribute("aria-pressed") !== "true";
  sound.setAttribute("aria-pressed", String(on));
  sound.querySelector("span").textContent = on ? "on" : "off";
  jingle([392, 523, 784]);
};
for (const start of document.querySelectorAll(".start")) {
  start.onclick = () => jingle([330, 440, 554, 880]);
}
const result = document.querySelector("#result");
for (const button of document.querySelectorAll("[data-action]")) {
  button.onclick = () => {
    const caught = button.dataset.action === "test";
    result.textContent =
      (caught ? "Nice catch, meatbag! " : "Ouch. You just shipped a bug! ") +
      "The new code refuses a refund on day 14. Ask the machine to restore the “or equal to” and add a test for that day.";
    result.scrollIntoView({ block: "nearest" });
    jingle(caught ? [440, 554, 659, 880] : [330, 220, 110]);
  };
}
