# Guide Utilisateur — Tableau de Bord Restauration Collective

## Introduction

Ce tableau de bord vous permet de suivre en temps reel la performance de votre activite de restauration collective. Il transforme les donnees operationnelles en indicateurs visuels pour faciliter la prise de decision.

**Aucune competence technique n'est requise.**

---

## Navigation

Le menu de navigation se trouve dans la barre laterale gauche. Cinq pages sont disponibles :

| Page | Ce qu'elle montre | Pour qui |
|------|-------------------|----------|
| **Vue d'ensemble** | KPIs globaux, tendances, alertes | Direction generale |
| **Performance des menus** | Popularite, gaspillage, satisfaction par menu | Chef cuisinier, Responsable qualite |
| **Conformite nutritionnelle** | Scores nutritionnels, menus non conformes | Dieteticien, Responsable qualite |
| **Analyse des couts** | Decomposition des couts, tendances, fournisseurs | Direction financiere, Acheteurs |
| **Comparaison inter-sites** | Benchmarking de tous les sites | Direction des operations |

---

## Filtres

En haut de la barre laterale, vous pouvez ajuster :

- **Periode** : choisissez les dates de debut et de fin
- **Sites** : selectionnez un ou plusieurs sites (par defaut : tous)
- **Type de menu** : filtrez par dejeuner ou diner

Les filtres s'appliquent a toutes les pages simultanement.

---

## Page par page

### Vue d'ensemble

Les 4 indicateurs en haut de page vous donnent l'essentiel :

- **Cout moyen par repas** : combien coute en moyenne un repas. La fleche indique la tendance par rapport a la periode precedente.
- **Taux de gaspillage** : pourcentage du cout total perdu en gaspillage. Objectif : < 10%.
- **Score nutritionnel** : pourcentage de conformite aux recommandations. Objectif : 100/100.
- **Repas servis** : volume total sur la periode.

En dessous, le graphique de tendance montre l'evolution jour par jour. Le graphique en barres compare les sites entre eux.

> **Alerte** : si un site depasse la moyenne de 20%, une alerte orange apparait automatiquement.

### Performance des menus

- Le **classement** montre les menus les plus commandes
- Le **graphique de dispersion** croise popularite et gaspillage : un menu populaire ET gaspille merite une optimisation des portions
- La **carte de chaleur** revele quels menus fonctionnent bien sur quels sites
- Le **tableau detaille** est exportable en CSV pour analyse dans Excel

### Conformite nutritionnelle

- Les **jauges** montrent les moyennes par critere nutritionnel (calories, proteines, glucides, lipides, fibres)
- La zone verte indique la plage recommandee
- Les **menus non conformes** sont listes avec les raisons precises de non-conformite
- Le **radar** permet de comparer visuellement un menu aux recommandations

### Analyse des couts

- La **decomposition** separe le cout alimentaire utile du gaspillage, mois par mois
- La **tendance par site** identifie les sites avec des couts anormaux
- L'**evolution du gaspillage** montre la moyenne mobile sur 4 semaines — une tendance a la baisse est positive
- La **comparaison fournisseurs** aide les acheteurs a arbitrer entre qualite, prix et delai

### Comparaison inter-sites

- Le **classement** est triable par critere (cout, gaspillage, satisfaction, volume)
- Le **radar** compare jusqu'a 4 sites sur toutes les dimensions simultanement
- Les **meilleures pratiques** identifient le site champion sur chaque axe

---

## Exporter les donnees

Sur chaque page contenant un tableau, un bouton **"Exporter CSV"** permet de telecharger les donnees au format CSV, compatible avec Excel, Google Sheets, ou tout outil d'analyse.

---

## Questions frequentes

**Q : Les donnees sont-elles en temps reel ?**
R : Les donnees sont rafraichies quotidiennement par le pipeline dbt. Le dashboard affiche toujours les derniers marts disponibles.

**Q : Comment ajouter un nouveau site ?**
R : Contactez l'equipe data pour ajouter le site dans le pipeline dbt. Le dashboard l'integrera automatiquement.

**Q : Je vois une anomalie dans les donnees, que faire ?**
R : Utilisez le bouton d'export CSV pour capturer les donnees suspectes et contactez l'equipe data avec le fichier.
