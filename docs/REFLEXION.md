# Réflexion sur le modèle

## Pourquoi la MAE pour choisir ?
Elle se lit dans l'unité de la consommation : « on se trompe en moyenne de 2 296 ». On suit aussi la RMSE (punit les grosses erreurs), la MAPE (en %) et le R2. L'accuracy n'a pas de sens ici : on prédit un nombre, pas une classe.

## Pourquoi ne pas découper au hasard ?
Deux heures voisines se ressemblent beaucoup. Au hasard, 14h va dans le train et 15h du même jour dans le test : le modèle a presque vu la réponse. C'est une fuite de données. Avec le même modèle :

| Découpage | MAE |
|---|---|
| Au hasard | 1 342 (trop beau) |
| Semaines entières (retenu) | 2 158 |
| Les 20 % les plus récents | 4 355 |

## Une erreur que nous avons corrigée
Premier découpage : jours 1-18 train, 19-24 validation, 25-fin test. La validation donnait 2 615 et le test 4 372. Cause : les fins de mois étaient toujours dans le test, or la consommation monte pendant juillet et chute fin août. Nous sommes passés à des semaines entières réparties sur l'année, et avons ajouté la variable jour_annee, qui suit l'évolution à l'intérieur d'un mois.
Nous avions donc déjà vu un résultat de test avant ce changement. Le nouveau test contient d'autres semaines, mais une partie des jours est commune.

## Pourquoi la météo n'est-elle pas dans le champion ?
La température est corrélée à la consommation (0,49), mais surtout parce que les deux suivent la saison et l'heure. À mois et heure égaux, la corrélation tombe à 0,08. Avec la météo, la MAE passe de 2 158 à 2 529.

## Limites
- Une seule année de données : rien ne prouve que le modèle marche pour une autre année. Le contrôle « futur » (4 355) montre qu'il se dégrade sur une période jamais vue.
- Les fêtes et le Ramadan ne sont pas des variables, alors que leurs dates changent chaque année.
