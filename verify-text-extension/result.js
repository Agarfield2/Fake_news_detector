console.log("✅ result.js chargé");
// Attendre que le DOM soit chargé
document.addEventListener('DOMContentLoaded', () => {
  // Récupérer les paramètres d'URL
  const params = new URLSearchParams(window.location.hash.substring(1));
  const result = params.get('result');
  const isTrue = params.get('isTrue') === 'true';
  
  // Afficher le résultat
  const resultDiv = document.getElementById('result');
  
  try {
    // let data;
    // try {
    //   // Essayer de parser le résultat comme JSON
    //   data = JSON.parse(decodeURIComponent(result));
    // } catch (e) {
    //   // Si le parsing échoue, essayer de trouver du JSON dans le texte
    //   const jsonMatch = result?.match(/```json\n([\s\S]*?)\n```/);
    //   if (jsonMatch) {
    //     data = JSON.parse(jsonMatch[1]);
    //   } else {
    //     throw new Error("Format de résultat invalide");
    //   }
    // }
    let data;

    try {
      data = JSON.parse(decodeURIComponent(result));
    } catch (e) {
      console.error("Erreur JSON :", e);
      return;
    }

    const verdict = (data.verdict || "").toUpperCase().trim();

    const verdictClass =
      verdict === "VRAI" ? "verdict-true" :
      verdict === "FAUX" ? "verdict-false" :
      verdict === "TROMPEUR" ? "verdict-warning" :
      verdict === "INDÉTERMINÉ" ? "verdict-warning" :
      "verdict-warning";

    const verdictIcon =
      verdict === "VRAI" ? "fa-check-circle" :
      verdict === "FAUX" ? "fa-times-circle" :
      verdict === "TROMPEUR" ? "fa-exclamation-circle" :
      "fa-question-circle";


    // Créer le contenu HTML
    let html = `
      <div class="card verdict-card ${isTrue ? '' : 'false'}">
        <div class="card-header">
          <h2 class="card-title">
            <i class="fas fa-clipboard-check"></i> Affirmation vérifiée
          </h2>
        </div>
        
        <div class="mb-6">
          <p class="text-muted">Vous avez demandé la vérification de :</p>
          <div class="card" style="background-color: #f8fafc; border-left: 4px solid var(--primary);">
            <p>${data.claim || "Aucune affirmation fournie"}</p>
          </div>
        </div>

        <div class="mb-6">
          <h3 class="card-title">
            <i class="fas fa-gavel"></i> Notre verdict
          </h3>
          <div class="verdict-badge ${verdictClass}">
            <i class="fas ${verdictIcon}"></i>
            ${verdict || "INDÉTERMINÉ"}
          </div>
          ${data.justification ? `
            <div class="card mt-4" style="background-color: ${isTrue ? '#f0fdf4' : '#fef2f2'};">
              <p>${data.justification || "Aucune justification fournie"}</p>
            </div>
          ` : ''}
        </div>`;
    // Ajouter cette section après l'affichage de l'affirmation
    if (data.initial_prediction) {
    const labelText = data.initial_prediction.label === 'LABEL_0' ? 'Non-rumeur' : 
                    data.initial_prediction.label === 'LABEL_1' ? 'Rumeur' : 
                    'Incertain';
    const confidence = (data.initial_prediction.score * 100).toFixed(2);
    
    html += `
        <div class="mb-6">
        <h3 class="card-title">
            <i class="fas fa-robot"></i> Avis initial du modèle
        </h3>
        <div class="card" style="background-color: #f8fafc; border-left: 4px solid #4f46e5;">
            <p>
            <strong>Prédiction :</strong> ${labelText}<br>
            <strong>Confiance :</strong> ${confidence}%
            </p>
            <p class="text-sm text-gray-500 mt-2">
            <i class="fas fa-info-circle"></i> Cette prédiction est basée sur l'analyse du texte par notre modèle de détection de rumeurs.
            </p>
        </div>
        </div>
    `;
    }
    // Ajouter les sources si elles existent
    if (data.sources && data.sources.length > 0) {
      html += `
        <div>
          <h3 class="card-title">
            <i class="fas fa-book-open"></i> Sources utilisées
          </h3>
          <p class="text-muted mb-4">Voici les sources qui ont permis d'établir ce verdict :</p>
          <div class="grid gap-4">
      `;

      data.sources.forEach((source, index) => {
        const domain = source.url ? new URL(source.url).hostname.replace('www.', '') : '';
        const icon = domain.includes('wikipedia') ? 'wikipedia-w' : 
                   domain.includes('youtube') ? 'youtube' : 
                   domain.includes('twitter') ? 'twitter' : 
                   'external-link-alt';

        html += `
          <a href="${source.url}" target="_blank" rel="noopener noreferrer" class="source-item">
            <div class="source-icon">
              <i class="fab fa-${icon}"></i>
            </div>
            <div class="source-content">
              <div class="source-title">${source.title || domain}</div>
              <div class="source-url">${source.url}</div>
            </div>
            <i class="fas fa-chevron-right text-muted"></i>
          </a>
        `;
      });

      html += `</div></div>`;
    }

    // Ajouter la section de partage
    html += `
      <div class="mt-8">
        <h3 class="card-title">
          <i class="fas fa-share-alt"></i> Partager ce résultat
        </h3>
        <p class="text-muted mb-4">Aidez à lutter contre la désinformation en partageant ce résultat :</p>
        <div class="flex gap-4">
          <button class="btn btn-outline">
            <i class="fab fa-twitter"></i> Twitter
          </button>
          <button class="btn btn-outline">
            <i class="fab fa-facebook"></i> Facebook
          </button>
          <button class="btn btn-outline" onclick="navigator.clipboard.writeText(window.location.href)">
            <i class="fas fa-link"></i> Copier le lien
          </button>
        </div>
      </div>
    `;

    // Ajouter le pied de page
    html += `
      <div class="mt-8 pt-4 border-t border-gray-200 text-center text-sm text-gray-500">
        <p>Ce résultat a été généré automatiquement. Pour toute question, contactez-nous à contact@factcheckpro.fr</p>
        <p class="mt-2">© ${new Date().getFullYear()} FactCheck Pro - Tous droits réservés</p>
      </div>
    `;

    resultDiv.innerHTML = html;

  } catch (e) {
    console.error("Erreur lors de l'affichage du résultat :", e);
    resultDiv.innerHTML = `
      <div class="card">
        <div class="card-header">
          <h2 class="card-title">
            <i class="fas fa-exclamation-triangle text-yellow-500"></i> Erreur
          </h2>
        </div>
        <p>Une erreur est survenue lors du traitement de votre demande. Veuillez réessayer.</p>
        <div class="mt-4 p-4 bg-red-50 text-red-700 rounded">
          <p class="font-medium">Détails techniques :</p>
          <p class="text-sm mt-1">${e.message || 'Erreur inconnue'}</p>
        </div>
      </div>
    `;
  }
  
  // Gérer le bouton de fermeture
  document.getElementById('closeButton').addEventListener('click', () => {
    window.close();
  });
});