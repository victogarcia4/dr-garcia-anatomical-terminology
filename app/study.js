"use strict";
const $ = (id) => document.getElementById(id);
const video = $("film"),
  sound = $("listen"),
  experiment = $("explain");
let player = video,
  current = -1,
  shortcuts = true;
try {
  shortcuts = localStorage.getItem("dr-garcia-anatomical-terminology-keys") !== "off";
} catch {}
// Browsers commonly block external caption requests under file://.
if (location.protocol === "file:" && typeof VTTCue === "function") {
  const track = video.querySelector("track");
  track.remove();
  const local = video.addTextTrack("captions", "English", "en");
  local.mode = "hidden";
  for (const ch of chapters)
    for (const [start, end, text] of ch.lines)
      local.addCue(new VTTCue(start, end + 0.14, text));
}
const slides = [
  "cover",
  "1",
  "2",
  "3",
  "4",
  "5",
  "6",
  "7",
  "8",
  "9"
];
const descriptions = [
  "The subject’s right upper limb appears in teal on the viewer’s left. Changing the body’s orientation does not change the names of the sides.",
  "A side view places the heart between the sternum and spine. The front view shows the lungs lateral to the heart.",
  "The hand lies distal to the elbow. A cutaway reveals bone beneath muscle. Highlighted hands and feet illustrate same and opposite sides.",
  "The axial skeleton, forearm muscles and posterior calf muscles are highlighted in successive views.",
  "A plane passes through the body from side to side to reveal a sagittal view. A section through the midline of the head precedes the frontal plane separating front from back.",
  "A horizontal plane passes through the chest. Paired vessels illustrate circular, longitudinal and oblique sections.",
  "The subject’s right is on the viewer’s left. Upper and lower quadrants light up over the liver, stomach and intestinal loops.",
  "The nine regions are highlighted over the abdomen. The central column contains the epigastric, umbilical and hypogastric regions in order from top to bottom.",
  "A posterior cutaway shows the cranium and vertebral canal. The diaphragm is highlighted beneath the lungs. The heart sits between the lungs.",
  "A section through nested surfaces shows a visceral layer on the organ, fluid in the gap and a parietal layer outside. The camera returns to the thorax and abdomen."
];
const stamp = (t) =>
  String(Math.floor(t / 60)).padStart(2, "0") +
  ":" +
  String(Math.floor(t % 60)).padStart(2, "0");
const press = (el, b) => el.setAttribute("aria-pressed", String(b));
$("chapters").innerHTML = chapters
  .map(
    (ch, i) =>
      "<button><b>" + (i<9?"0":"") +
      (i + 1) +
      "</b><span>" +
      ch.title +
      "</span><time>" +
      stamp(ch.start) +
      "</time></button>",
  )
  .join("");
const buttons = [...$("chapters").children];
buttons.forEach(
  (b, i) => (b.onclick = () => jump(chapters[i].start + 0.46, !player.paused)),
);
function update() {
  const t = player.currentTime;
  const n = Math.max(
    0,
    chapters.findLastIndex((ch) => ch.start <= t),
  );
  const ch = chapters[n];
  if (n !== current) {
    buttons.forEach((b, i) => b.setAttribute("aria-current", String(i === n)));
    $("where").textContent = String(n + 1).padStart(2,"0") + "  /  " + ch.loc;
    const still = $("still").querySelector("img");
    still.src = "media/" + slides[n] + ".jpg";
    still.alt = descriptions[n];
    current = n;
  }
  const phrase = ch.lines.findLast((l) => l[0] <= t);
  $("words").textContent =
    t >= ch.end
      ? "Created by Dr. Victor Garcia Martinez, MSN-FNP, RN · Lone Star College-North Harris"
      : phrase?.[2] || descriptions[n];
  $("watch").textContent = player.ended
    ? "Replay journey"
    : player.paused
      ? "Play journey"
      : "Pause journey";
}
function toggle() {
  if (player.paused)
    player.play().catch(() => {
      $("words").textContent = "Use the media controls to start playback.";
    });
  else player.pause();
}
function jump(t, resume = false, focus = false) {
  experiment.pause();
  player.pause();
  player.currentTime = t;
  update();
  if (resume) toggle();
  if (focus) {
    $("journey").focus();
    $("journey").scrollIntoView({ block: "start" });
  }
}
function mode(reduce) {
  const next = reduce ? sound : video;
  if (next === player) return;
  player.pause();
  const t = player.currentTime;
  next.preload = "metadata";
  next.volume = player.volume;
  next.muted = player.muted;
  next.playbackRate = player.playbackRate;
  next.currentTime = t;
  player = next;
  video.hidden = reduce;
  $("still").hidden = !reduce;
  press($("motion"), reduce);
  $("cc").hidden = reduce;
  update();
}
$("watch").onclick = toggle;
$("motion").onclick = () => mode(player === video);
document.addEventListener("lsc-accessibility-change", (e) =>
  mode(e.detail.reduceMotion),
);
mode(window.LSCAccessibility?.prefersReducedMotion() || false);
for (const el of [sound, video]) {
  for (const ev of ["play", "timeupdate", "pause", "ended", "seeked"])
    el.addEventListener(ev, () => {
      if (el === player) update();
    });
  el.onplay = () => experiment.pause();
  el.onratechange = () => {
    if (el === player) {
      $("rate").value = el.playbackRate + "×";
      experiment.playbackRate = el.playbackRate;
    }
  };
  el.onvolumechange = () => {
    experiment.volume = el.volume;
    experiment.muted = el.muted;
  };
}
experiment.onplay = () => player.pause();
$("rate").onchange = () =>
  (player.defaultPlaybackRate = player.playbackRate =
    parseFloat($("rate").value));
function captions() {
  const track = video.textTracks[0];
  track.mode = track.mode === "showing" ? "disabled" : "showing";
  press($("cc"), track.mode === "showing");
}
$("cc").onclick = captions;
video.textTracks.onchange = () =>
  press($("cc"), video.textTracks[0].mode === "showing");
update();
function showDialog(script) {
  player.pause();
  experiment.pause();
  $("dialogtitle").textContent = script ? "Transcript" : "Keyboard shortcuts";
  $("inside").innerHTML = script
    ? '<a href="transcript.txt">Descriptive transcript</a>' +
      chapters
        .map(
          (ch, i) =>
            "<h3>" +
            ch.title +
            '</h3><p class="muted">' +
            descriptions[i] +
            "</p>" +
            ch.lines
              .map(
                ([t, end, s]) =>
                  '<button data-sec="' +
                  t +
                  '"><time>' +
                  stamp(t) +
                  "</time>" +
                  s +
                  "</button>",
              )
              .join(""),
        )
        .join("")
    : "<p><b>K</b> plays or pauses the journey.</p><p><b>J</b> goes back 10 seconds. <b>L</b> skips ahead 10 seconds.</p><p><b>C</b> toggles video captions.</p><p><b>T</b> opens the transcript. Select a line to hear it.</p><p><b>Alt + A</b> opens accessibility preferences.</p><p><b>Escape</b> closes a dialog.</p><p>These shortcuts are active outside media controls, form fields and dialogs.</p>";
  if (!script) {
    const label = document.createElement("label"),
      checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = shortcuts;
    checkbox.onchange = () => {
      shortcuts = checkbox.checked;
      try {
        localStorage.setItem("dr-garcia-anatomical-terminology-keys", shortcuts ? "on" : "off");
      } catch {}
    };
    label.append(checkbox, "Enable single-letter shortcuts");
    $("inside").prepend(label);
  }
  $("modal").showModal();
  $("modal").scrollTop = 0;
}
$("inside").onclick = (e) => {
  const b = e.target.closest("[data-sec]");
  if (b) {
    $("modal").close();
    jump(+b.dataset.sec, true, true);
  }
};
$("script").onclick = () => showDialog(true);
$("keys").onclick = () => showDialog(false);
$("close").onclick = () => $("modal").close();
document.addEventListener("keydown", (e) => {
  if (
    !shortcuts ||
    e.altKey ||
    e.ctrlKey ||
    e.metaKey ||
    document.querySelector("dialog[open]") ||
    e.target.closest("input,select,audio,video,textarea")
  )
    return;
  const key = e.key.toLowerCase();
  if (key === "k") toggle();
  if (key === "j" || key === "l")
    jump(
      Math.max(
        0,
        Math.min(
          player.duration || chapters.at(-1).end + 4,
          player.currentTime + (key === "j" ? -10 : 10),
        ),
      ),
      !player.paused,
    );
  if (key === "c" && player === video) captions();
  if (key === "t") showDialog(true);
});
const features = [
  [
    "Whose right is it?",
    "cover",
    0,
    0,
    "The subject’s right upper limb appears in teal on the viewer’s left. Changing the body’s orientation does not change the names of the sides.",
    0.46
  ],
  [
    "Describing location",
    "1",
    0,
    0,
    "A side view places the heart between the sternum and spine. The front view shows the lungs lateral to the heart.",
    22.855958333333334
  ],
  [
    "Along a limb",
    "2",
    0,
    0,
    "The hand lies distal to the elbow. A cutaway reveals bone beneath muscle. Highlighted hands and feet illustrate same and opposite sides.",
    39.65925
  ],
  [
    "Naming regions",
    "3",
    0,
    0,
    "The axial skeleton, forearm muscles and posterior calf muscles are highlighted in successive views.",
    58.491875
  ],
  [
    "Planes through the body",
    "4",
    0,
    0,
    "A plane passes through the body from side to side to reveal a sagittal view. A section through the midline of the head precedes the frontal plane separating front from back.",
    81.55054166666666
  ],
  [
    "Reading a slice",
    "5",
    0,
    0,
    "A horizontal plane passes through the chest. Paired vessels illustrate circular, longitudinal and oblique sections.",
    105.55441666666665
  ],
  [
    "Four quadrants",
    "6",
    0,
    0,
    "The subject’s right is on the viewer’s left. Upper and lower quadrants light up over the liver, stomach and intestinal loops.",
    129.770375
  ],
  [
    "Nine regions",
    "7",
    0,
    0,
    "The nine regions are highlighted over the abdomen. The central column contains the epigastric, umbilical and hypogastric regions in order from top to bottom.",
    152.257
  ],
  [
    "Body cavities",
    "8",
    0,
    0,
    "A posterior cutaway shows the cranium and vertebral canal. The diaphragm is highlighted beneath the lungs. The heart sits between the lungs.",
    176.91954166666667
  ],
  [
    "Slippery surfaces",
    "9",
    0,
    0,
    "A section through nested surfaces shows a visceral layer on the organ, fluid in the gap and a parietal layer outside. The camera returns to the thorax and abdomen.",
    205.1095
  ]
];
function selectFeature(i) {
  const [name, n, x, y, body] = features[i];
  $("anatomy").src = "media/" + n + ".jpg";
  $("anatomy").alt = body;
  $("structureText").innerHTML =
    "<h3>" + name + "</h3><p>" + body + "</p><button>Review the scene</button>";
  $("structureText").querySelector("button").onclick = () =>
    jump(features[i][5], true, true);
  [...$("structures").children].forEach((b, j) => press(b, i === j));
}
features.forEach(([name], i) => {
  const b = document.createElement("button");
  b.textContent = name;
  b.onclick = () => {
    player.pause();
    selectFeature(i);
  };
  $("structures").append(b);
});
selectFeature(0);
document.querySelectorAll("[data-view]").forEach(
  (b) =>
    (b.onclick = () => {
      player.pause();
      experiment.pause();
      document.querySelectorAll("[data-view]").forEach((a) => {
        press(a, a === b);
        $(a.dataset.view).hidden = a !== b;
      });
    }),
);
function condition() {
  player.pause();
  experiment.pause();
  const i = $("condition").selectedIndex;
  $("changed").textContent = $("condition").options[i].text;
  $("normal").textContent = [
  "In a front view, the subject’s right appears on your left.",
  "A perpendicular cut through a round tube gives a circle.",
  "The navel is the intersection of the quadrant lines."
][i];
  $("result").textContent = cases[i];
  experiment.defaultPlaybackRate = player.playbackRate;
  experiment.src = "media/case" + i + ".mp3";
  experiment.playbackRate = player.playbackRate;
  document.querySelector(".review").onclick = () =>
    jump([
  0.46,
  105.55441666666665,
  152.257
][i], true, true);
}
$("condition").onchange = condition;
condition();
const quiz = [
  [
    "How is the wrist related to the elbow?",
    [
      "Distal",
      "Proximal",
      "Superior"
    ],
    0,
    "The wrist is farther from the attachment of the upper limb.",
    39.65925
  ],
  [
    "A section separates front and back. Which plane is it?",
    [
      "Transverse",
      "Frontal",
      "Midsagittal"
    ],
    1,
    "A frontal or coronal plane divides anterior and posterior portions.",
    81.55054166666666
  ],
  [
    "Which quadrant usually contains the appendix?",
    [
      "LUQ",
      "RUQ",
      "RLQ"
    ],
    2,
    "The appendix usually lies in the subject’s right lower quadrant.",
    129.770375
  ],
  [
    "What region is directly above the umbilical region?",
    [
      "Epigastric",
      "Hypogastric",
      "Right lumbar"
    ],
    0,
    "Epigastric is the upper middle region.",
    152.257
  ],
  [
    "Which layer lies directly on the lung?",
    [
      "Parietal peritoneum",
      "Visceral pleura",
      "Parietal pericardium"
    ],
    1,
    "Pleura is associated with lungs and its visceral layer touches the lung.",
    205.1095
  ]
];
let index = 0,
  score = 0,
  marked = false;
function ask(focus) {
  marked = false;
  $("feedback").textContent = "";
  $("revisit").hidden = true;
  $("submit").hidden = false;
  $("submit").textContent = "Check answer";
  const [q, options] = quiz[index];
  $("practice").innerHTML =
    "<fieldset><legend>" +
    (index + 1) +
    " of 5 · " +
    q +
    "</legend>" +
    options
      .map(
        (s, i) =>
          '<label><input type="radio" name="option" value="' +
          i +
          '">' +
          s +
          "</label>",
      )
      .join("") +
    "</fieldset>";
  if (focus) $("practice").querySelector("input").focus();
}
$("reset").onclick = () => {
  index = score = 0;
  ask(true);
};
$("submit").onclick = () => {
  if (marked) {
    if (++index < quiz.length) return ask(true);
    $("submit").hidden = $("revisit").hidden = true;
    $("practice").textContent = "";
    $("feedback").textContent = "You answered " + score + " of 5 correctly.";
    $("reset").focus();
    return;
  }
  const answer = $("practice").querySelector("input:checked");
  if (!answer) {
    $("feedback").textContent = "Choose one answer first.";
    return;
  }
  const correct = +answer.value === quiz[index][2];
  if (correct) score++;
  $("feedback").textContent =
    (correct ? "Correct. " : "Review this idea. ") + quiz[index][3];
  $("practice").querySelector("fieldset").disabled = true;
  marked = true;
  $("revisit").hidden = false;
  $("revisit").onclick = () => jump(quiz[index][4], true, true);
  $("submit").textContent = index === 4 ? "See score" : "Next question";
};
ask(false);

const rounds = [
  [
    0,
    "Facing a person, where is the person’s right side?",
    [
      "Your right",
      "Your left"
    ],
    1,
    "Name the subject’s side even when facing them."
  ],
  [
    8,
    "Which cavity is immediately below the diaphragm?",
    [
      "Abdominopelvic",
      "Thoracic"
    ],
    0,
    "The diaphragm forms the upper boundary of the abdominal cavity."
  ],
  [
    5,
    "A cut separates top from bottom. What plane was used?",
    [
      "Frontal",
      "Transverse"
    ],
    1,
    "A transverse cut separates superior and inferior portions."
  ],
  [
    6,
    "Where would you expect most of the liver?",
    [
      "Left lower quadrant",
      "Right upper quadrant"
    ],
    1,
    "The right upper quadrant is on the viewer’s left in a front view."
  ],
  [
    7,
    "What region includes the navel on a nine-region map?",
    [
      "Umbilical",
      "Hypogastric"
    ],
    0,
    "The umbilical region is in the center."
  ]
];
let stage = 0;
function setStage(focus = false) {
  const [scene, q, answers, answer, why] = rounds[stage];
  const view = $("scene");
  view.src = "media/" + slides[scene] + ".jpg";
  view.alt = descriptions[scene];
  $("step").textContent =
    "Step " +
    (stage + 1) +
    " of " +
    rounds.length +
    " · " +
    chapters[scene].title;
  $("prompt").textContent = q;
  $("choices").replaceChildren();
  $("hint").textContent = "";
  $("advance").hidden = true;
  answers.forEach((a, j) => {
    const b = document.createElement("button");
    b.textContent = a;
    b.onclick = () => {
      [...$("choices").children].forEach((el) => press(el, b === el));
      $("hint").textContent =
        (j === answer ? "Correct. " : "Look again. ") + why;
      $("advance").hidden = j !== answer;
      $("advance").textContent =
        stage === rounds.length - 1 ? "Start again" : "Next step";
    };
    $("choices").append(b);
  });
  $("replay").onclick = () => jump(chapters[scene].start + 0.46, true, true);
  if (focus) $("prompt").focus();
}
$("advance").onclick = () => {
  stage = (stage + 1) % rounds.length;
  setStage(true);
};
setStage();

const bank = [
  [
    "Anatomical position",
    "Upright reference posture with eyes and palms forward.",
    "Sides are always named from the subject’s perspective.",
    0
  ],
  [
    "Superior",
    "Toward the head or above another structure.",
    "The chest is superior to the abdomen.",
    1
  ],
  [
    "Inferior",
    "Below another structure or toward the feet.",
    "The knee is inferior to the hip.",
    1
  ],
  [
    "Anterior",
    "Toward the front of the body.",
    "The sternum is anterior to the heart.",
    1
  ],
  [
    "Posterior",
    "Toward the back of the body.",
    "The spine lies posterior to the heart.",
    1
  ],
  [
    "Medial",
    "Closer to the midline.",
    "The nose is medial to the eyes.",
    1
  ],
  [
    "Lateral",
    "Farther from the midline.",
    "The ears are lateral to the nose.",
    1
  ],
  [
    "Proximal",
    "Closer to a limb’s attachment.",
    "The elbow is proximal to the wrist.",
    2
  ],
  [
    "Distal",
    "Farther from a limb’s attachment.",
    "The fingers are distal to the wrist.",
    2
  ],
  [
    "Superficial",
    "Closer to the body surface.",
    "Skin is superficial to muscle.",
    2
  ],
  [
    "Deep",
    "Farther from the surface.",
    "Muscle is deep to skin.",
    2
  ],
  [
    "Ipsilateral",
    "On the same side of the body.",
    "The left wrist and left ankle are ipsilateral.",
    2
  ],
  [
    "Contralateral",
    "On opposite sides of the body.",
    "The left wrist and right ankle are contralateral.",
    2
  ],
  [
    "Antecubital",
    "Front of the elbow.",
    "The olecranal region is the back of the elbow.",
    3
  ],
  [
    "Popliteal",
    "Back of the knee.",
    "The patellar region is the front.",
    3
  ],
  [
    "Sural",
    "Calf of the leg.",
    "The femoral region is the thigh.",
    3
  ],
  [
    "Sagittal",
    "Plane separating left and right portions.",
    "A midsagittal plane passes through the midline.",
    4
  ],
  [
    "Frontal",
    "Plane separating anterior and posterior portions.",
    "Also called coronal.",
    4
  ],
  [
    "Transverse",
    "Plane separating superior and inferior portions.",
    "A horizontal slice across the trunk is an example.",
    5
  ],
  [
    "Oblique",
    "Section taken at a slant.",
    "A circular tube may look oval in this view.",
    5
  ],
  [
    "Right upper quadrant",
    "Quarter containing most of the liver.",
    "It appears on the viewer’s left in a front view.",
    6
  ],
  [
    "Right lower quadrant",
    "Quarter containing the usual location of the appendix.",
    "Use the subject’s right.",
    6
  ],
  [
    "Umbilical",
    "Central region around the navel.",
    "The lumbar regions flank it.",
    7
  ],
  [
    "Hypogastric",
    "Lower middle abdominopelvic region.",
    "Also called pubic.",
    7
  ],
  [
    "Epigastric",
    "Upper middle abdominopelvic region.",
    "The hypochondriac regions flank it.",
    7
  ],
  [
    "Dorsal cavity",
    "Contains the brain and spinal cord in two continuous subdivisions.",
    "These are the cranial cavity and vertebral canal.",
    8
  ],
  [
    "Diaphragm",
    "Muscular boundary between thoracic and abdominopelvic cavities.",
    "It is also a major muscle of breathing.",
    8
  ],
  [
    "Visceral layer",
    "Serous membrane directly covering an organ.",
    "Fluid reduces friction as the layers slide.",
    9
  ],
  [
    "Parietal layer",
    "Serous membrane lining the cavity wall.",
    "The layer on the organ itself is visceral.",
    9
  ]
];
function shuffle(items) {
  const list = [...items];
  for (let j = list.length - 1; j > 0; j--) {
    const k = Math.floor(Math.random() * (j + 1));
    [list[j], list[k]] = [list[k], list[j]];
  }
  return list;
}
let deck, position, firstScore, attempted;
function startDeck(focus = false) {
  deck = shuffle(bank);
  position = 0;
  firstScore = 0;
  showCard(focus);
}
function showCard(focus) {
  const entry = deck[position];
  attempted = false;
  $("counter").textContent =
    "Term " + (position + 1) + " of " + deck.length;
  $("clue").textContent = entry[1];
  $("matchStatus").textContent = "";
  $("answers").replaceChildren();
  $("more").hidden = true;
  $("watchMatch").hidden = true;
  const other = shuffle(bank.filter((r) => r !== entry));
  const related = other.find((r) => r[3] === entry[3]) || other[0];
  for (const opt of shuffle([
    entry,
    related,
    other.find((r) => r !== related),
  ])) {
    const btn = document.createElement("button");
    btn.textContent = opt[0];
    btn.onclick = () => {
      if (!$("more").hidden) return;
      if (opt !== entry) {
        attempted = true;
        $("matchStatus").textContent = "Try again. " + opt[0] + " — " + opt[1];
        return;
      }
      if (!attempted) firstScore++;
      $("matchStatus").textContent =
        "Correct. " +
        entry[2] +
        (position === deck.length - 1
          ? " You matched all " +
            deck.length +
            " terms, with " +
            firstScore +
            " right on your first try."
          : "");
      $("watchMatch").hidden = false;
      $("more").hidden = false;
      $("more").textContent =
        position === deck.length - 1 ? "Play again" : "Next term";
      $("watchMatch").onclick = () =>
        jump(chapters[entry[3]].start + 0.46, true, true);
      [...$("answers").children].forEach((b) => {
        b.setAttribute("aria-disabled", "true");
        press(b, b === btn);
      });
    };
    $("answers").append(btn);
  }
  if (focus) $("clue").focus();
}
$("more").onclick = () => {
  if (++position === deck.length) startDeck(true);
  else showCard(true);
};
$("shuffle").onclick = () => startDeck(true);
startDeck();
