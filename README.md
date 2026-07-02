# Template DevSecOps Cloud-Native

Cette solution est une template DevSecOps paramétrable permettant de générer automatiquement les principaux fichiers nécessaires à la préparation, à la sécurisation et au déploiement d’une application cloud-native.

À partir d’un fichier central `project-config.yaml`, le générateur produit les workflows CI/CD, les fichiers Docker, l’infrastructure Terraform, les manifests Kubernetes, les overlays Kustomize, les applications Argo CD, les politiques de sécurité et la configuration d’observabilité.

La version actuelle est principalement adaptée aux applications **Node.js**, déployées sur **Google Cloud Platform**, **GKE** et **Kubernetes**.

---

## Objectifs

Cette template vise à :

- standardiser la mise en place d’une chaîne DevSecOps ;
- réduire les configurations manuelles ;
- intégrer la sécurité dès les premières étapes du cycle de développement ;
- rendre l’infrastructure et les déploiements reproductibles ;
- séparer les environnements `dev`, `staging` et `prod` ;
- faciliter la réutilisation de la même architecture pour plusieurs projets ;
- centraliser les paramètres dans un seul fichier de configuration.

---

## Fonctionnalités couvertes

La template génère les composants suivants :

### Intégration continue

- installation des dépendances ;
- vérification syntaxique ;
- exécution des tests ;
- génération de la couverture de code ;
- analyse SAST avec SonarQube ;
- contrôle du Quality Gate.

### Livraison continue

- authentification à GCP avec GitHub OIDC ;
- construction de l’image Docker ;
- scan de l’image avec Trivy ;
- publication dans Artifact Registry ;
- mise à jour du dépôt GitOps ;
- utilisation du SHA Git comme version d’image.

### Conteneurisation

- génération du `Dockerfile` ;
- génération du `.dockerignore` ;
- configuration du port et de l’image Node.js ;
- installation reproductible des dépendances.

### Infrastructure as Code

La partie Terraform décrit notamment :

- l’activation des API GCP ;
- le réseau VPC ;
- le sous-réseau ;
- les plages secondaires pour les pods et les services ;
- Cloud Router et Cloud NAT ;
- le cluster GKE ;
- le node pool ;
- Artifact Registry ;
- le stockage GCS ;
- les Service Accounts ;
- les rôles IAM ;
- Workload Identity.

### Kubernetes

- `Deployment` ;
- `Service` ;
- probes de disponibilité et de vitalité ;
- limites et demandes de ressources ;
- contexte de sécurité ;
- ServiceAccount Kubernetes.

### Gestion des environnements

La template utilise Kustomize pour gérer :

- l’environnement de développement ;
- l’environnement de staging ;
- l’environnement de production ;
- les namespaces ;
- les nombres de réplicas ;
- les tags d’image ;
- les configurations propres à chaque environnement.

### GitOps

La template génère des ressources Argo CD permettant de :

- surveiller le dépôt GitOps ;
- synchroniser les overlays Kustomize ;
- créer automatiquement les namespaces ;
- activer ou désactiver la synchronisation automatique ;
- activer `prune` et `selfHeal` selon l’environnement.

### Sécurité Kubernetes

La template génère :

- ServiceAccount ;
- Role ;
- RoleBinding ;
- NetworkPolicy ;
- politiques Kyverno.

Les politiques Kyverno permettent notamment de :

- refuser le tag `latest` ;
- imposer l’exécution non-root ;
- exiger des limites de ressources ;
- imposer un contexte de sécurité ;
- limiter les registres d’images autorisés.

### Sécurité applicative

- SAST avec SonarQube ;
- DAST avec OWASP ZAP ;
- scan d’image avec Trivy ;
- audit des dépendances Node.js.

### Observabilité

La configuration `kube-prometheus-stack` permet de préparer :

- Prometheus ;
- Grafana ;
- Prometheus Operator ;
- Node Exporter ;
- Kube State Metrics ;
- Alertmanager, s’il est activé.

La supervision actuelle concerne principalement l’infrastructure Kubernetes, les nœuds, les pods, les conteneurs et les objets du cluster.

---

## Architecture générale

Le fonctionnement global de la solution est le suivant :

```text
project-config.yaml
        |
        v
Générateur Python et templates Jinja2
        |
        +--> Workflows CI/CD
        +--> Dockerfile
        +--> Terraform GCP
        +--> Kubernetes et Kustomize
        +--> Applications Argo CD
        +--> Sécurité Kubernetes
        +--> SAST et DAST
        +--> Prometheus et Grafana