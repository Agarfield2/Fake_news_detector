console.log("🔥 BACKGROUND DÉMARRÉ");

browser.runtime.onInstalled.addListener(() => {
  console.log("✅ EXTENSION INSTALLÉE");

  browser.contextMenus.create({
    id: "verify-text",
    title: "Vérifier cette affirmation",
    contexts: ["selection"]
  });

  console.log("✅ MENU CRÉÉ");
});

browser.contextMenus.onClicked.addListener(async (info, tab) => {
  console.log("✅ MENU CLIQUÉ", info);

  if (info.menuItemId === "verify-text" && info.selectionText) {
    try {
      console.log("📤 ENVOI À FLASK :", info.selectionText);

      const response = await fetch("http://localhost:5000/verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: info.selectionText.trim() })
      });

      console.log("📡 STATUT RÉPONSE :", response.status);

      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`);
      }

      const data = await response.json();
      console.log("📥 DONNÉES REÇUES :", data);

      if (!data.verdict) {
        throw new Error("Réponse invalide du serveur");
      }

      const resultData = {
        claim: data.claim,
        verdict: data.verdict,
        justification: data.justification,
        sources: data.sources || [],
        initial_prediction: data.initial_prediction || null
      };

      const cleanVerdict = String(data.verdict).toUpperCase().trim();
      const isTrue = cleanVerdict.includes("VRAI");
      // const isTrue = data.verdict === "VRAI";

      const resultUrl =
        browser.runtime.getURL("result.html") +
        `#result=${encodeURIComponent(JSON.stringify(resultData))}&isTrue=${isTrue}`;

      console.log("🧭 OUVERTURE ONGLET :", resultUrl);

      await browser.tabs.create({ url: resultUrl });

    } catch (error) {
      console.error("❌ ERREUR :", error);

      browser.notifications.create({
        type: "basic",
        title: "Erreur",
        message: error.message || "Une erreur est survenue lors de la vérification"
      });
    }
  }
});
