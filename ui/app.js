function readStoredJson(key, fallback) {
  try {
    const value = JSON.parse(localStorage.getItem(key) || "null");
    return value && typeof value === "object" ? value : fallback;
  } catch {
    return fallback;
  }
}

let foods = readStoredJson("bml_foods", window.DEFAULT_FOODS);
if (!Array.isArray(foods)) foods = window.DEFAULT_FOODS;
foods = foods.filter(item =>
  item &&
  typeof item.id === "string" &&
  /^[A-Za-z0-9_-]+$/.test(item.id) &&
  typeof item.name === "string" &&
  typeof item.p === "number" &&
  typeof item.c === "number" &&
  typeof item.f === "number"
);
let servings = readStoredJson("bml_servings", {
  oats: 1, whey: 1, eggs: 1.5, chicken: 1.5, rice: 1.5
});
if (Array.isArray(servings)) servings = {};
let currentState = {};
let syncTimer = null;

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function showToast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.style.display = "block";
  setTimeout(() => { t.style.display = "none"; }, 3500);
}

function switchTab(tab) {
  ["nutrition", "activity", "science"].forEach(id => {
    document.getElementById("view-" + id).style.display = id === tab ? "block" : "none";
    document.getElementById("tab-" + id).classList.toggle("active", id === tab);
  });
}

function readProfile() {
  return {
    sex: document.getElementById("sex").value,
    diet: document.getElementById("diet").value,
    age: +document.getElementById("age").value,
    height: +document.getElementById("height").value,
    weight: +document.getElementById("weight").value,
    steps: +document.getElementById("steps").value,
    activity: +document.getElementById("activity").value,
    goal: document.getElementById("goal").value,
  };
}

function addCustomFood() {
  const name = document.getElementById("customName").value.trim();
  const p = parseFloat(document.getElementById("customP").value) || 0;
  const c = parseFloat(document.getElementById("customC").value) || 0;
  const f = parseFloat(document.getElementById("customF").value) || 0;
  if (!name) return showToast("Enter a food name first.");
  const id = "custom_" + Date.now();
  foods.unshift({ id, name, diet: "veg", p, c, f });
  servings[id] = 1;
  localStorage.setItem("bml_foods", JSON.stringify(foods));
  localStorage.setItem("bml_servings", JSON.stringify(servings));
  ["customName", "customP", "customC", "customF"].forEach(el => (document.getElementById(el).value = ""));
  updateAll(true);
  showToast(`Added ${name} (1x) to your active plan.`);
}

function adjustServing(id, delta) {
  const next = Math.max(0, Math.round(((servings[id] || 0) + delta) * 2) / 2);
  if (next === 0) delete servings[id];
  else servings[id] = next;
  localStorage.setItem("bml_servings", JSON.stringify(servings));
  updateAll(true);
}

async function autoFillMeals() {
  const profile = readProfile();
  const diet = profile.diet;

  let plan = currentState.plan;
  if (!plan) {
    const res = await fetch("/api/compute", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(profile),
    });
      if (!res.ok) {
        showToast("Could not compute plan. Check the entered values.");
        return;
      }
      plan = await res.json();
  }
  const targetKcal = plan.targetKcal;
  const targetProtein = plan.proteinG;

  let template = {};
  if (diet === "non-veg") {
    template = { oats: 1, whey: 1, eggs: 1.5, chicken: 1.5, rice: 1.5, banana: 1 };
  } else if (diet === "eggetarian") {
    template = { oats: 1, whey: 1.5, eggs: 2, paneer: 1, dal: 1, rice: 1.5, curd: 1 };
  } else {
    template = { oats: 1.5, whey: 1.5, paneer: 1.5, soya: 1, dal: 1, rice: 1.5, curd: 1, banana: 1 };
  }

  // Match the exact per-item formula used in syncWithServer()
  const baseKcal = (item) => Math.round(item.p * 4 + item.c * 4 + item.f * 9);

  const calcMacros = (map) => Object.entries(map).reduce((acc, [id, qty]) => {
    const item = foods.find(f => f.id === id);
    if (!item) return acc;
    acc.kcal += baseKcal(item) * qty;
    acc.p += item.p * qty;
    return acc;
  }, { kcal: 0, p: 0 });

  const proteinFirst = diet === "non-veg" ? ["chicken", "whey", "eggs"] : ["whey", "paneer", "soya"];
  const carbFatFill = ["rice", "roti", "oats", "banana", "curd"];

  let idx = 0;
  while (calcMacros(template).kcal < targetKcal - 80 && idx < 24) {
    const cur = calcMacros(template);
    const pool = cur.p < targetProtein * 0.95 ? proteinFirst : carbFatFill;
    const key = pool[idx % pool.length];
    if (foods.some(f => f.id === key)) {
      template[key] = (template[key] || 0) + 0.5;
    }
    idx++;
  }

  // Fine-tune final gap using 0.25x or 0.5x increment for an exact match
  const cur = calcMacros(template);
  const remaining = targetKcal - cur.kcal;
  if (remaining > 5) {
    const allPool = [...proteinFirst, ...carbFatFill];
    let bestKey = null;
    let bestStep = 0;
    let bestDiff = Math.abs(remaining);

    for (const id of allPool) {
      const f = foods.find(item => item.id === id);
      if (!f) continue;
      for (const step of [0.25, 0.5]) {
        const addedKcal = baseKcal(f) * step;
        const diff = Math.abs(remaining - addedKcal);
        if (diff < bestDiff) {
          bestDiff = diff;
          bestKey = id;
          bestStep = step;
        }
      }
    }
    if (bestKey && bestStep > 0) {
      template[bestKey] = (template[bestKey] || 0) + bestStep;
    }
  }

  servings = template;
  localStorage.setItem("bml_servings", JSON.stringify(servings));
  await syncWithServer(profile);
  showToast("Scaled sample day to match your exact calorie & protein targets.");
}

function clearMeals() {
  servings = {};
  localStorage.setItem("bml_servings", JSON.stringify(servings));
  updateAll(true);
}

function updateAll(immediate = false) {
  const profile = readProfile();

  document.getElementById("ageVal").textContent = `${profile.age} yrs`;
  document.getElementById("heightVal").textContent = `${profile.height} cm`;
  document.getElementById("weightVal").textContent = `${profile.weight} kg`;
  document.getElementById("stepsVal").textContent = profile.steps.toLocaleString();

  clearTimeout(syncTimer);
  if (immediate) {
    syncWithServer(profile);
  } else {
    syncTimer = setTimeout(() => syncWithServer(profile), 60);
  }
}

async function syncWithServer(profile) {
  const res = await fetch("/api/compute", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(profile),
  });
  if (!res.ok) {
    showToast("Could not update plan. Check the entered values.");
    return;
  }
  const plan = await res.json();

  document.getElementById("kpiKcal").textContent = `${plan.targetKcal.toLocaleString()} kcal`;
  document.getElementById("kpiTdee").textContent = `TDEE: ${plan.tdee.toLocaleString()} kcal`;
  document.getElementById("kpiProtein").textContent = `${plan.proteinG}g`;
  document.getElementById("kpiPPerKg").textContent = `${plan.pFactor}g / kg bodyweight`;
  document.getElementById("kpiCF").textContent = `${plan.carbsG}g / ${plan.fatG}g`;
  document.getElementById("kpiBmr").textContent = `BMR: ${plan.bmr.toLocaleString()} kcal`;
  document.getElementById("kpiStepGoal").textContent = plan.stepGoal.toLocaleString();
  document.getElementById("kpiStepDelta").textContent = `+${plan.stepDelta.toLocaleString()} vs baseline`;

  const allowedFoods = foods
    .filter(f => {
      if (profile.diet === "veg") return f.diet === "veg";
      if (profile.diet === "eggetarian") return f.diet === "veg" || f.diet === "eggetarian";
      return true;
    })
    .sort((a, b) => ((servings[b.id] || 0) > 0 ? 1 : 0) - ((servings[a.id] || 0) > 0 ? 1 : 0));

  let totKcal = 0, totP = 0, totC = 0, totF = 0;
  const loggedItems = [];
  const listEl = document.getElementById("foodList");
  listEl.innerHTML = "";

  allowedFoods.forEach(item => {
    const qty = servings[item.id] || 0;
    const baseKcal = Math.round(item.p * 4 + item.c * 4 + item.f * 9);
    const scaledKcal = Math.round(baseKcal * qty);
    const scaledP = +(item.p * qty).toFixed(1);
    const scaledC = +(item.c * qty).toFixed(1);
    const scaledF = +(item.f * qty).toFixed(1);

    if (qty > 0) {
      totKcal += baseKcal * qty;
      totP += item.p * qty;
      totC += item.c * qty;
      totF += item.f * qty;
      loggedItems.push({
        name: item.name,
        qty,
        kcal: scaledKcal,
        p: scaledP,
        c: scaledC,
        f: scaledF,
      });
    }

    const metaLine = qty > 0
      ? `<strong style="color:var(--emerald);">${scaledKcal} kcal</strong> (P: ${scaledP}g &bull; C: ${scaledC}g &bull; F: ${scaledF}g) <span style="opacity:0.7;">[${baseKcal}/unit]</span>`
      : `${baseKcal} kcal / unit &bull; P: ${item.p}g &bull; C: ${item.c}g &bull; F: ${item.f}g`;

    const div = document.createElement("div");
    div.className = "food-item" + (qty > 0 ? " selected" : "");
    div.innerHTML = `
      <div>
      <div class="food-title">${escapeHtml(item.name)}</div>
        <div class="food-meta">${metaLine}</div>
      </div>
      <div class="qty-ctrl">
        <button class="qty-btn" onclick="adjustServing('${escapeHtml(item.id)}', -0.5)">-</button>
        <span style="min-width:32px; text-align:center; font-size:12px; font-weight:700; color:${qty > 0 ? 'var(--emerald)' : 'var(--muted)'};">${qty}x</span>
        <button class="qty-btn" onclick="adjustServing('${escapeHtml(item.id)}', 0.5)">+</button>
      </div>
    `;
    listEl.appendChild(div);
  });

  const totals = {
    kcal: Math.round(totKcal),
    p: Math.round(totP),
    c: Math.round(totC),
    f: Math.round(totF),
  };

  const remKcal = plan.targetKcal - totals.kcal;
  const remP = plan.proteinG - totals.p;
  const remC = plan.carbsG - totals.c;
  const remF = plan.fatG - totals.f;

  document.getElementById("barKcalTxt").innerHTML = `${totals.kcal} / ${plan.targetKcal} <span style="color:var(--muted); font-weight:400;">(${remKcal >= 0 ? remKcal + ' left' : '+' + Math.abs(remKcal) + ' over'})</span>`;
  document.getElementById("barPTxt").innerHTML = `${totals.p} / ${plan.proteinG}g <span style="color:var(--muted); font-weight:400;">(${remP >= 0 ? remP + 'g left' : '+' + Math.abs(remP) + 'g'})</span>`;
  document.getElementById("barCTxt").innerHTML = `${totals.c} / ${plan.carbsG}g <span style="color:var(--muted); font-weight:400;">(${remC >= 0 ? remC + 'g left' : '+' + Math.abs(remC) + 'g'})</span>`;
  document.getElementById("barFTxt").innerHTML = `${totals.f} / ${plan.fatG}g <span style="color:var(--muted); font-weight:400;">(${remF >= 0 ? remF + 'g left' : '+' + Math.abs(remF) + 'g'})</span>`;

  document.getElementById("barKcal").style.width = Math.min(100, (totals.kcal / plan.targetKcal) * 100) + "%";
  document.getElementById("barP").style.width = Math.min(100, (totals.p / plan.proteinG) * 100) + "%";
  document.getElementById("barC").style.width = Math.min(100, (totals.c / plan.carbsG) * 100) + "%";
  document.getElementById("barF").style.width = Math.min(100, (totals.f / plan.fatG) * 100) + "%";

  document.getElementById("activityGrid").innerHTML = plan.activityCards
    .map(c => `<div class="split-card"><strong>${c.title}</strong><p style="font-size:12px; color:var(--muted); margin-top:4px;">${c.detail}</p></div>`)
    .join("");

  currentState = { profile, plan, loggedItems, totals };
}

async function triggerExport(fmt) {
  const filenameMap = {
    csv: "biometriclab-plan.csv",
    png: "biometriclab-summary.png",
    pdf: "biometriclab-report.pdf",
  };
  if (!currentState.profile || !currentState.plan) {
    showToast("Please wait for the plan to finish updating.");
    return;
  }
  const res = await fetch(`/api/export/${fmt}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(currentState),
  });
  if (!res.ok) {
    showToast("Export failed. Please update the plan and try again.");
    return;
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filenameMap[fmt];
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
  showToast(`Downloaded: ${filenameMap[fmt]}`);
}

document.addEventListener("DOMContentLoaded", () => updateAll(true));