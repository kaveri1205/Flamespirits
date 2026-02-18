async function postJSON(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    throw new Error(`Request failed: ${res.status}`);
  }
  return res.json();
}

function parseCsv(input) {
  return input
    .split(",")
    .map((x) => x.trim())
    .filter(Boolean);
}

document.addEventListener("DOMContentLoaded", () => {
  const brandBtn = document.getElementById("btn-brand");
  const brandOut = document.getElementById("brand-output");

  const contentBtn = document.getElementById("btn-content");
  const contentOut = document.getElementById("content-output");

  const sentimentBtn = document.getElementById("btn-sentiment");
  const sentimentOut = document.getElementById("sentiment-output");

  const logoBtn = document.getElementById("btn-logo");
  const logoOut = document.getElementById("logo-output");
  const logoPreview = document.getElementById("logo-preview");

  brandBtn.addEventListener("click", async () => {
    const industry = document.getElementById("industry").value;
    const vibe = document.getElementById("vibe").value;
    const keywords = parseCsv(document.getElementById("keywords").value);

    brandOut.textContent = "Crafting your vibe...";
    try {
      const data = await postJSON("/api/brand", { industry, vibe, keywords });
      brandOut.textContent =
        `Brand: ${data.brand_name}\n` +
        `Tagline: ${data.tagline}\n\n` +
        `${data.notes.map((n) => `• ${n}`).join("\n")}\n\n` +
        `Raw strategy notes:\n${data.raw}`;

      // convenience: auto-fill other panels
      document.getElementById("content-brand").value = data.brand_name;
      document.getElementById("logo-brand").value = data.brand_name;
      document.getElementById("logo-vibe").value = vibe;
    } catch (e) {
      brandOut.textContent = "Error generating brand. Check backend logs.";
      console.error(e);
    }
  });

  contentBtn.addEventListener("click", async () => {
    const brand_name = document.getElementById("content-brand").value;
    const platform = document.getElementById("platform").value;
    const goal = document.getElementById("goal").value;
    const tone = document.getElementById("tone").value;

    contentOut.innerHTML = "<li>Spinning content ideas...</li>";
    try {
      const data = await postJSON("/api/content", {
        brand_name,
        platform,
        goal,
        tone,
      });
      contentOut.innerHTML = "";
      data.ideas.forEach((idea) => {
        const li = document.createElement("li");
        li.textContent = idea;
        contentOut.appendChild(li);
      });
    } catch (e) {
      contentOut.innerHTML = "<li>Error generating content ideas.</li>";
      console.error(e);
    }
  });

  sentimentBtn.addEventListener("click", async () => {
    const text = document.getElementById("sentiment-text").value;
    sentimentOut.textContent = "Reading your audience vibe...";
    try {
      const data = await postJSON("/api/sentiment", { text });
      sentimentOut.textContent = `Label: ${data.label} (confidence ${Math.round(
        data.score * 100
      )}%)`;
    } catch (e) {
      sentimentOut.textContent = "Error running sentiment analysis.";
      console.error(e);
    }
  });

  logoBtn.addEventListener("click", async () => {
    const brand_name = document.getElementById("logo-brand").value;
    const vibe = document.getElementById("logo-vibe").value;
    const colors = parseCsv(document.getElementById("logo-colors").value);

    logoOut.textContent = "Generating logo direction...";
    try {
      const data = await postJSON("/api/logo", { brand_name, vibe, colors });
      logoOut.textContent = data.prompt;

      if (data.image_data) {
        // Real AI-generated image from Hugging Face / Stable Diffusion
        logoPreview.src = `data:image/png;base64,${data.image_data}`;
      } else if (data.preview_url) {
        // Fallback placeholder so UI is never broken
        logoPreview.src = data.preview_url;
      }
    } catch (e) {
      logoOut.textContent = "Error generating logo brief.";
      console.error(e);
    }
  });
}
);

