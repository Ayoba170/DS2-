const $ = (id) => document.getElementById(id);

function creer(balise, texte) {
  const element = document.createElement(balise);
  if (texte) element.textContent = texte;
  return element;
}

async function appel(url, options) {
  let reponse;
  try {
    reponse = await fetch(url, options);
  } catch {
    throw new Error("Le serveur ne répond pas.");
  }
  const donnees = await reponse.json().catch(() => ({ erreur: "Erreur du serveur." }));
  if (!reponse.ok) throw new Error(donnees.erreur);
  return donnees;
}

async function executer(action) {
  $("message").textContent = "";
  try {
    await action();
  } catch (erreur) {
    $("message").textContent = erreur.message;
  }
}

function afficherSeance({ seance, volume }) {
  if (!$("recherche").value) $("volume").textContent = Math.round(volume);
  $("seance").replaceChildren(...seance.map((e) => {
    const ligne = creer("li");
    const bouton = creer("button", "Supprimer");
    bouton.onclick = () => executer(async () => {
      await appel(`/api/seance/${e.id}`, { method: "DELETE" });
      await chargerSeance();
    });
    ligne.append(creer("span", `${e.nom} : ${e.series} x ${e.repetitions} à ${e.poids} kg`), bouton);
    return ligne;
  }));
  if (!seance.length) $("seance").append(creer("li", "Aucun exercice."));
}

async function chargerSeance() {
  const mot = encodeURIComponent($("recherche").value);
  afficherSeance(await appel(`/api/seance?q=${mot}`));
}

function carte(exercice) {
  const bloc = creer("article");
  if (exercice.image) {
    const image = creer("img");
    image.src = exercice.image;
    image.alt = exercice.nom;
    bloc.append(image);
  }
  const bouton = creer("button", "Ajouter à la séance");
  bouton.onclick = () => executer(async () => {
    await appel("/api/seance", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        exercice,
        series: $("series").value,
        repetitions: $("repetitions").value,
        poids: $("poids").value,
      }),
    });
    $("recherche").value = "";
    await chargerSeance();
    $("message").textContent = `${exercice.nom} ajouté.`;
  });
  bloc.append(
    creer("h3", exercice.nom),
    creer("p", `Matériel : ${exercice.materiel}`),
    creer("p", exercice.description.slice(0, 140)),
    bouton
  );
  return bloc;
}

executer(async () => {
  const categories = await appel("/api/categories");
  $("categories").replaceChildren(...categories.map((c) => {
    const bouton = creer("button", c.nom);
    bouton.onclick = () => executer(async () => {
      $("exercices").textContent = "Chargement...";
      try {
        const liste = await appel(`/api/exercices/${c.id}`);
        $("exercices").replaceChildren(...liste.map(carte));
        if (!liste.length) $("exercices").textContent = "Aucun exercice trouvé.";
      } catch (erreur) {
        $("exercices").textContent = "";
        throw erreur;
      }
    });
    return bouton;
  }));
});

$("recherche").oninput = () => executer(chargerSeance);

$("repos").onclick = () => {
  let reste = 60;
  $("repos").disabled = true;
  const minuteur = setInterval(() => {
    reste -= 1;
    $("repos").textContent = reste ? `Repos ${reste} s` : "Repos 60 s";
    if (!reste) {
      clearInterval(minuteur);
      $("repos").disabled = false;
    }
  }, 1000);
};

executer(chargerSeance);