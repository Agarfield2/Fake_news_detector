// Crée le menu contextuel
browser.contextMenus.create({
  id: "verify-text",
  title: "Vérifier cette affirmation",
  contexts: ["selection"]
});

// Gère le clic sur le menu
browser.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === "verify-text" && info.selectionText) {
    try {
      const response = await fetch("http://localhost:5000/verify", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ claim: info.selectionText.trim() })
      });
      
      if (!response.ok) {
        throw new Error(`Erreur HTTP: ${response.status}`);
      }
      
      const data = await response.json();
      
      if (data.result) {
        // Extraire uniquement la partie pertinente du résultat
        const resultText = data.result;
        const verdictMatch = resultText.match(/VERDICT FINAL[\s\S]*?---\s*([\s\S]*?)(?=\n-{3,})/);
        const verdictText = verdictMatch ? verdictMatch[1].trim() : resultText;
        const isTrue = verdictText.includes('"verdict": "VRAI"');
        
       // Formater les données pour l'affichage
        let resultData = {
          claim: info.selectionText.trim(),
          verdict: "NON DÉTERMINÉ",
          justification: "Aucune justification disponible",
          sources: []
        };

        // Essayer d'extraire le JSON du résultat
        const jsonMatch = verdictText.match(/```json\n([\s\S]*?)\n```/);
        if (jsonMatch) {
          try {
            const jsonContent = jsonMatch[1];
            const parsedData = JSON.parse(jsonContent);
            resultData = { ...resultData, ...parsedData };
          } catch (e) {
            console.error("Erreur lors du parsing du JSON :", e);
          }
        }
        // Dans la section où vous préparez resultData, ajoutez :
        if (data.initial_prediction) {
        resultData.initial_prediction = {
            label: data.initial_prediction.label,
            score: data.initial_prediction.score
        };
        }

        // Extraire les sources du résultat
        const sources = [];
        
        // Essayer d'extraire les sources du format de sortie standard
        const sourceSections = resultText.split('Source: ').slice(1);
        sourceSections.forEach(section => {
          const lines = section.split('\n');
          if (lines.length > 0) {
            const title = lines[0].trim();
            const urlMatch = section.match(/https?:\/\/[^\s)]+/);
            if (urlMatch) {
              const url = urlMatch[0];
              sources.push({
                title: title || new URL(url).hostname,
                url: url
              });
            }
          }
        });

        // Si aucune source n'a été trouvée, essayer une autre méthode
        if (sources.length === 0) {
          const urlMatches = resultText.matchAll(/https?:\/\/[^\s)]+/g);
          for (const match of urlMatches) {
            const url = match[0];
            // Éviter les URLs qui ne sont probablement pas des sources (comme les URLs d'API)
            if (!url.includes('serper.dev') && !url.includes('mistral.ai')) {
              sources.push({
                title: new URL(url).hostname.replace('www.', ''),
                url: url
              });
            }
          }
        }

        // Ajouter les sources extraites ou des sources par défaut
        resultData.sources = sources.length > 0 ? sources : [
          { 
            title: "Aucune source trouvée dans la réponse", 
            url: "#" 
          }
        ];
        
        console.log("Sources extraites :", resultData.sources);

        // Créer un nouvel onglet avec la page de résultats
        const resultUrl = browser.runtime.getURL('result.html') + 
          `#result=${encodeURIComponent(JSON.stringify(resultData))}&isTrue=${isTrue}`;
        
        browser.tabs.create({ url: resultUrl });
      } else {
        throw new Error("Aucun résultat retourné par le serveur");
      }
    } catch (error) {
      console.error("Erreur :", error);
      browser.notifications.create({
        type: "basic",
        title: "Erreur",
        message: error.message || "Une erreur est survenue lors de la vérification"
      });
    }
  }
});