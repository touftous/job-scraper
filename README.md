# 🎯 Job Scraper - Offres d'alternance Data/AMOA

Automatisation quotidienne pour scraper les offres d'alternance en **Data Analyst, Data Engineer, Business Analyst, AMOA, Business Intelligence** dans le **sud de la France** (limite Paris nord).

## ✨ Fonctionnalités

- ✅ Scrape **8 sites d'emploi** quotidiennement
- ✅ Filtre automatique : alternance + mots-clés + géolocalisation
- ✅ Envoie un email chaque matin à 8h
- ✅ Élimine les écoles privées
- ✅ Gratuit (GitHub Actions + Mailjet)

## 🚀 Quick Start

1. Fork ce repo ou clonez-le
2. Créez un compte [Mailjet](https://www.mailjet.com) (gratuit)
3. Configurez les **Secrets GitHub** (voir `SETUP_INSTRUCTIONS.md`)
4. C'est prêt! Le scraper tourne chaque jour à 8h

## 📋 Configuration

Voir `SETUP_INSTRUCTIONS.md` pour les instructions détaillées.

## 🔧 Sites scrappés

- Pole Emploi
- Welcome to the Jungle
- APEC
- Les Jeudis
- (Plus à venir)

## 📧 Critères de filtrage

- **Localisation**: Sud de la France (limite nord = Paris)
- **Type de contrat**: Alternance uniquement
- **Mots-clés**: Data Analyst, Data Engineer, Business Analyst, AMOA, Business Intelligence
- **Exclusions**: Écoles privées, bootcamps, formations

## 📊 Exemple de résultat

Chaque matin, un email avec :
```
📊 Offres d'alternance - 24/01/2025

Vous avez 12 nouvelle(s) offre(s) :

- Data Analyst - Thales
  📍 Toulouse | 🏢 Welcome to the Jungle
  Voir l'offre → [lien]

- AMOA - Groupe SNCF
  📍 Montpellier | 🏢 APEC
  Voir l'offre → [lien]

...
```

## 🐛 Troubleshooting

Voir `SETUP_INSTRUCTIONS.md` section "Troubleshooting"

## 📝 TODO

- [ ] Ajouter plus de sites (LinkedIn, Indeed)
- [ ] Intégrer avec app de génération de lettres
- [ ] Système de favori/bookmark
- [ ] Alertes temps réel (Slack, Discord)

## 📧 Contact

Pour des questions : Consultez les logs GitHub Actions

---

**Créé pour automatiser la recherche d'alternance en Data/AMOA dans le sud de la France** 🚀
