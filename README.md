<div align="center">

<img src="assets/icon-preview.png" alt="FleXium Icon" width="420" />

# FleXium — Serveur de Recharge (Version Détail)

**Console moderne de gestion des recharges, clients et transferts GSM (Mobilis · Djezzy · Ooredoo)**

![Version](https://img.shields.io/badge/Version-v1.0.0-10B981?style=flat-square)
![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%2F%2011-0F172A?style=flat-square)
![Developer](https://img.shields.io/badge/Dev-LoaY%20Dev-059669?style=flat-square)

[**⬇ Télécharger FleXium Setup v1.0.0 (Windows)**](https://github.com/LoAy125/Flexium/releases/tag/v1.0.0)

</div>

---

## ✨ Aperçu & Nouveautés (v1.0.0)

- **Interface principale entièrement repensée (`FlexiumSRV`)** — Thème sombre professionnel (*Graphite-Slate*) sans surcharge visuelle, boutons arrondis uniformes (`Normal / Hover / Pressed`), icônes vectorielles monochromes, alignement strict et zéro texte coupé.
- **Écran de démarrage blanc moderne & animé** — Design épuré blanc (`#FFFFFF`) avec barre de progression fluide **60 FPS** et transition instantanée vers la console principale.
- **Nouvelle identité visuelle & icône multi-tailles** — Icône *Blanc + Vert Émeraude* nette en `256 / 64 / 48 / 32 / 16 px` intégrée à l'exécutable, à la barre de titre, au raccourci Bureau et à l'installateur.
- **Installateur professionnel (`Flexium_Setup.exe`)** — Assistant d'installation simple (*Suivant → Installer → Terminer*) avec choix du dossier, création automatique du raccourci Bureau et lancement direct.
- **Accès direct** — Aucun code d'activation requis, démarrage local immédiat.
- **Nettoyage complet** — Suppression intégrale des anciennes mentions/crédits et mise à jour des crédits développeur.

---

## 📸 Captures d'écran

### Interface Principale (`FlexiumSRV`)
<img src="assets/main-ui.png" alt="Interface Principale FleXium" width="100%" />

### Interface Opérationnelle Interne (`Trans en attente`)
<img src="assets/flexy-ui.png" alt="Interface Interne Flexy - Trans en attente" width="100%" />

### Exemple de Recharge (`0795111111` · `1000 DA`)
<img src="assets/flexy-recharge.png" alt="Exemple Recharge 0795111111 - 1000 DA" width="100%" />

### Offres Opérateurs (Djezzy · Mobilis · Ooredoo)
<p align="center">
  <img src="assets/offres-djezzy.png" alt="Offres Djezzy" width="32%" />
  <img src="assets/offres-mobilis.png" alt="Offres Mobilis" width="32%" />
  <img src="assets/offres-ooredoo.png" alt="Ooredoo Storm" width="32%" />
</p>

### Écran de Démarrage Blanc Animé (`60 FPS`)
<img src="assets/splash-screen.png" alt="Écran de Démarrage FleXium" width="538" />

### Assistant d'Installation (`Flexium_Setup.exe`)
<img src="assets/setup-wizard.png" alt="Assistant d'Installation FleXium" width="600" />

---

## 📡 Opérateurs pris en charge

| Opérateur | Service | Préfixe |
| :--- | :--- | :---: |
| **Mobilis** | Flexy | `06` |
| **Djezzy** | Arsselli | `07` |
| **Ooredoo** | Storm | `05` |

---

## 📦 Installation rapide (العربية / Français)

### Français
1. Rendez-vous sur la page **[Releases → v1.0.0](https://github.com/LoAy125/Flexium/releases/tag/v1.0.0)**.
2. Téléchargez **`Flexium_Setup.exe`**.
3. Lancez l'installateur, choisissez le dossier (par défaut `C:\Flexium`), puis cliquez sur **Installer** → **Terminer**.
4. Un raccourci **FleXium** est créé automatiquement sur votre Bureau.

### العربية
1. انتقل إلى صفحة الإصدارات **[Releases → v1.0.0](https://github.com/LoAy125/Flexium/releases/tag/v1.0.0)**.
2. قم بتحميل ملف **`Flexium_Setup.exe`**.
3. شغّل المثبّت، اختر مسار التثبيت (الافتراضي `C:\Flexium`)، ثم اضغط **Installer** ثم **Terminer**.
4. سيتم إنشاء اختصار **FleXium** تلقائياً على سطح المكتب مع الأيقونة الجديدة جاهزاً للتشغيل المباشر بدون أي كود تفعيل.

---

## 🗂 Structure du dépôt

```text
Flexium/
├── assets/                   # Captures d'écran & aperçu d'icône
├── tools/                    # Scripts de redesign UI, splash animé, icône & packaging
├── flexium_icon.ico          # Icône officielle multi-tailles (Blanc + Émeraude)
├── setup_wizard.py           # Code source de l'assistant d'installation (Tkinter)
├── .gitignore
└── README.md
```

---

## ⚙️ Prérequis système

- **OS :** Windows 7 / 8 / 10 / 11 (32-bit ou 64-bit)
- **Espace disque :** ~50 Mo libres

---

## 👤 Développeur & Contact

- **Développeur :** LoaY Dev
- **Email :** [lloay8945@gmail.com](mailto:lloay8945@gmail.com)
- **GitHub :** [@LoAy125](https://github.com/LoAy125)

