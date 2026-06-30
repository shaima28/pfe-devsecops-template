# Inventaire des paramètres du template DevSecOps

## 1. Objectif

Ce document recense les valeurs spécifiques à la plateforme DevSecOps initiale
qui doivent être remplacées par des paramètres afin de rendre la solution
générique et réutilisable pour différents projets.

Les éléments recensés sont classés selon quatre catégories :

- **Paramètre** : valeur configurable selon le nouveau projet.
- **Secret** : donnée sensible qui ne doit pas être enregistrée dans Git.
- **Valeur calculée** : valeur construite automatiquement à partir d’autres paramètres.
- **Valeur commune** : valeur qui peut être conservée dans le template.
- **Option** : composant pouvant être activé ou désactivé.

---

# 2. Application

| Élément | Valeur actuelle | Emplacement actuel | Variable future | Type |
|---|---|---|---|---|
| Nom du package Node.js | `livestream-server` | `package.json` | `application.package_name` | Paramètre |
| Nom des ressources Kubernetes | `marketing-app` | Rollout, Services, Gateway, Argo CD | `application.resource_name` | Paramètre |
| Nom d’affichage | VisioMit | Documentation du projet | `application.display_name` | Paramètre |
| Technologie | Node.js | Dockerfile, workflow CI | `application.technology` | Paramètre |
| Version Node.js | `18` | Dockerfile, workflow CI | `application.runtime_version` | Paramètre |
| Image Docker de base | `node:18-alpine` | Dockerfile | `application.base_image` | Paramètre |
| Répertoire de travail | `/app` | Dockerfile | `application.workdir` | Valeur commune |
| Fichier principal | `src/app.js` | `package.json`, workflow CI | `application.entrypoint` | Paramètre |
| Commande de démarrage | `npm start` | Dockerfile, `package.json` | `application.start_command` | Paramètre |
| Commande de test | `npm test` | workflow CI | `application.test_command` | Paramètre |
| Commande d’installation CI | `npm ci` | workflow CI | `application.install_command` | Paramètre |
| Commande Docker d’installation | `npm install --omit=dev` | Dockerfile | `application.production_install_command` | Paramètre |
| Port du conteneur | `3000` | Dockerfile, Rollout, probes, Services | `application.container_port` | Paramètre |
| Port du Service | `80` | Services, VirtualService | `application.service_port` | Paramètre |
| Nombre de réplicas | `2` | `rollout.yaml` | `deployment.replicas` | Paramètre |
| Historique des révisions | `2` | `rollout.yaml` | `deployment.revision_history_limit` | Paramètre |

---

# 3. Pipeline CI

| Élément | Valeur actuelle | Emplacement actuel | Variable future | Type |
|---|---|---|---|---|
| Nom du workflow | `App CI Security` | `ci.yml` | `ci.workflow_name` | Paramètre |
| Branche principale | `main` | `ci.yml` | `git.default_branch` | Paramètre |
| Déclenchement sur push | Activé | `ci.yml` | `ci.trigger_push` | Option |
| Déclenchement sur pull request | Activé | `ci.yml` | `ci.trigger_pull_request` | Option |
| Runner GitHub | `ubuntu-latest` | `ci.yml` | `ci.runner` | Paramètre |
| Version de Node.js | `18` | `ci.yml` | `application.runtime_version` | Paramètre |
| Cache des dépendances | `npm` | `ci.yml` | `ci.package_cache` | Paramètre |
| Commande d’installation | `npm ci` | `ci.yml` | `application.install_command` | Paramètre |
| Vérification syntaxique | `node --check src/app.js` | `ci.yml` | `ci.syntax_check_command` | Paramètre |
| Commande de test | `npm test` | `ci.yml` | `application.test_command` | Paramètre |
| SonarQube activé | Oui | `ci.yml` | `features.sonarqube` | Option |
| Secret SonarQube | `SONAR_TOKEN` | GitHub Secrets | `SONAR_TOKEN` | Secret |
| URL SonarQube | `SONAR_HOST_URL` | GitHub Secrets | `SONAR_HOST_URL` | Secret |
| Temps maximal du Quality Gate | `5 minutes` | `ci.yml` | `ci.sonarqube_timeout_minutes` | Paramètre |
| Trivy activé | Oui | `ci.yml` | `features.trivy` | Option |
| Version de l’action Trivy | `v0.36.0` | `ci.yml` | `ci.trivy_action_version` | Paramètre |
| Scan du système de fichiers | Activé | `ci.yml` | `ci.trivy_filesystem_scan` | Option |
| Scan de l’image Docker | Activé | `ci.yml` | `ci.trivy_image_scan` | Option |
| Sévérités analysées | `HIGH,CRITICAL` | `ci.yml` | `security.trivy_severities` | Paramètre |
| Vulnérabilités non corrigées | Ignorées | `ci.yml` | `security.trivy_ignore_unfixed` | Paramètre |
| Image temporaire CI | `test-image` | `ci.yml` | `ci.temporary_image_name` | Valeur commune |
| Rapport filesystem | `trivy-fs-results.json` | `ci.yml` | Calculé automatiquement | Valeur calculée |
| Rapport image | `trivy-image-results.json` | `ci.yml` | Calculé automatiquement | Valeur calculée |
| Rapport SARIF | `trivy-results.sarif` | `ci.yml` | Calculé automatiquement | Valeur calculée |

---

# 4. Pipeline CD

| Élément | Valeur actuelle | Emplacement actuel | Variable future | Type |
|---|---|---|---|---|
| Nom du workflow | `App CD - Build, Scan, Push and Update GitOps` | `cd.yml` | `cd.workflow_name` | Paramètre |
| Branche déclenchante | `main` | `cd.yml` | `git.default_branch` | Paramètre |
| Déclenchement manuel | Activé | `cd.yml` | `cd.workflow_dispatch` | Option |
| Runner GitHub | `ubuntu-latest` | `cd.yml` | `cd.runner` | Paramètre |
| Project ID GCP | `pfe-devsecops-490219` | GitHub Secret, Terraform | `project.gcp_project_id` | Paramètre |
| Région Artifact Registry | `europe-west1` | `cd.yml` | `project.region` | Paramètre |
| Repository Artifact Registry | `dev-docker-repo` | `cd.yml`, Terraform | `artifact_registry.repository_name` | Paramètre |
| Nom de l’image | `livestream-server` | `cd.yml` | `application.image_name` | Paramètre |
| Tag principal | `${{ github.sha }}` | `cd.yml` | Calculé automatiquement | Valeur calculée |
| Tag secondaire | `latest` | `cd.yml` | `image.push_latest_tag` | Option |
| URL complète de l’image | `europe-west1-docker.pkg.dev/pfe-devsecops-490219/dev-docker-repo/livestream-server` | `cd.yml` | Calculée automatiquement | Valeur calculée |
| Repository GitOps | `shaima28/pfe-devsecops-gitops` | `cd.yml` | `gitops.repository` | Paramètre |
| Branche GitOps | `main` | `cd.yml` | `gitops.branch` | Paramètre |
| Fichier GitOps modifié | `apps/marketing-app/overlays/dev/kustomization.yaml` | `cd.yml` | Calculé automatiquement | Valeur calculée |
| Nom Git du bot | `github-actions[bot]` | `cd.yml` | `gitops.commit_author_name` | Valeur commune |
| Email du bot | `41898282+github-actions[bot]@users.noreply.github.com` | `cd.yml` | `gitops.commit_author_email` | Valeur commune |
| Message de commit | `Update marketing-app image to $IMAGE_TAG` | `cd.yml` | Généré automatiquement | Valeur calculée |
| Sévérité bloquante CD | `CRITICAL` | `cd.yml` | `security.cd_trivy_severities` | Paramètre |
| Code de sortie Trivy | `0` | `cd.yml` | `security.fail_cd_on_vulnerability` | Paramètre |

---

# 5. Secrets et variables GitHub

## Secrets actuellement utilisés

| Secret | Utilisation | Type futur |
|---|---|---|
| `GCP_PROJECT_ID` | Identification du projet GCP | Secret ou variable GitHub |
| `GCP_SERVICE_ACCOUNT` | Service Account utilisé par GitHub Actions | Secret |
| `GCP_WIF_PROVIDER` | Workload Identity Provider | Secret |
| `GITOPS_PAT` | Accès au dépôt GitOps | Secret |
| `SONAR_TOKEN` | Authentification SonarQube | Secret |
| `SONAR_HOST_URL` | URL du serveur SonarQube | Secret |

Aucune valeur réelle ne doit être enregistrée dans le dépôt template.

---

# 6. Configuration Google Cloud

| Élément | Valeur actuelle | Emplacement actuel | Variable future | Type |
|---|---|---|---|---|
| Project ID | `pfe-devsecops-490219` | `terraform.tfvars` | `project.gcp_project_id` | Paramètre |
| Région | `europe-west1` | Terraform, CD | `project.region` | Paramètre |
| Zone des nœuds | `europe-west1-b` | module GKE | `project.node_zone` | Paramètre |
| Version minimale Terraform | `>= 1.5.0` | providers Terraform | `terraform.required_version` | Valeur commune |
| Provider Google | `~> 7.0` | providers Terraform | `terraform.providers.google` | Paramètre |
| Provider Kubernetes | `~> 2.30` | providers Terraform | `terraform.providers.kubernetes` | Paramètre |
| Provider Helm | `~> 2.13` | providers Terraform | `terraform.providers.helm` | Paramètre |

---

# 7. Réseau GCP

| Élément | Valeur actuelle | Emplacement actuel | Variable future | Type |
|---|---|---|---|---|
| Nom du VPC | `dev-vpc` | `main.tf` | `network.vpc_name` | Paramètre |
| Nom du sous-réseau | `dev-subnet` | `main.tf` | `network.subnet_name` | Paramètre |
| CIDR du sous-réseau | `10.10.0.0/16` | `main.tf` | `network.subnet_cidr` | Paramètre |
| CIDR des pods | `10.20.0.0/16` | `main.tf` | `network.pods_cidr` | Paramètre |
| CIDR des Services | `10.30.0.0/16` | `main.tf` | `network.services_cidr` | Paramètre |
| Nom de la plage des pods | `pods-range` | module réseau | `network.pods_range_name` | Paramètre |
| Nom de la plage des Services | `services-range` | module réseau | `network.services_range_name` | Paramètre |
| Mode des sous-réseaux automatiques | Désactivé | module réseau | `network.auto_create_subnetworks` | Valeur commune |
| Nom du routeur | `${vpc_name}-router` | module réseau | Calculé automatiquement | Valeur calculée |
| Nom du Cloud NAT | `${vpc_name}-nat` | module réseau | Calculé automatiquement | Valeur calculée |
| ASN BGP | `64514` | module réseau | `network.router_bgp_asn` | Paramètre |
| Allocation d’adresses NAT | `AUTO_ONLY` | module réseau | `network.nat_ip_allocate_option` | Valeur commune |

---

# 8. Cluster GKE

| Élément | Valeur actuelle | Emplacement actuel | Variable future | Type |
|---|---|---|---|---|
| Nom du cluster | `dev-gke-cluster` | `main.tf` | `gke.cluster_name` | Paramètre |
| Région du cluster | `europe-west1` | Terraform | `project.region` | Paramètre |
| Zone des nœuds | `europe-west1-b` | module GKE | `project.node_zone` | Paramètre |
| Cluster régional | Oui | module GKE | `gke.regional` | Paramètre |
| Nombre initial de nœuds temporaire | `1` | module GKE | Valeur technique | Valeur commune |
| Suppression du node pool par défaut | `true` | module GKE | `gke.remove_default_node_pool` | Valeur commune |
| Protection contre la suppression | `false` | module GKE | `gke.deletion_protection` | Paramètre |
| Mode réseau | `VPC_NATIVE` | module GKE | `gke.networking_mode` | Valeur commune |
| Workload Identity | Activé | module GKE | `features.workload_identity` | Option |
| Nombre de nœuds | `2` | `terraform.tfvars` | `gke.node_count` | Paramètre |
| Type de machine | `e2-standard-2` | `terraform.tfvars` | `gke.machine_type` | Paramètre |
| Nom du node pool | `${cluster_name}-node-pool` | module GKE | Calculé automatiquement | Valeur calculée |
| OAuth scope | `cloud-platform` | module GKE | `gke.oauth_scopes` | Valeur commune |

---

# 9. Artifact Registry

| Élément | Valeur actuelle | Emplacement actuel | Variable future | Type |
|---|---|---|---|---|
| Nom du repository | `dev-docker-repo` | Terraform, CD | `artifact_registry.repository_name` | Paramètre |
| Région | `europe-west1` | Terraform | `project.region` | Paramètre |
| Format | Docker | module Terraform | `artifact_registry.format` | Paramètre |
| Description | `Artifact Registry for dev environment` | `main.tf` | `artifact_registry.description` | Paramètre |
| URL du repository | Générée par Terraform | output Terraform | Calculée automatiquement | Valeur calculée |

---

# 10. Stockage GCS

| Élément | Valeur actuelle | Emplacement actuel | Variable future | Type |
|---|---|---|---|---|
| Nom du bucket | `pfe-devsecops-490219-dev-bucket` | `terraform.tfvars` | `storage.bucket_name` | Paramètre |
| Région | `europe-west1` | Terraform | `storage.location` | Paramètre |
| Uniform bucket access | Activé | module GCS | `storage.uniform_bucket_level_access` | Valeur commune |
| Versioning | Paramétrable | module GCS | `storage.versioning_enabled` | Paramètre |
| Destruction forcée | Paramétrable | module GCS | `storage.force_destroy` | Paramètre |
| Classe de stockage | Paramétrable | module GCS | `storage.storage_class` | Paramètre |

---

# 11. IAM et Workload Identity

| Élément | Valeur actuelle | Emplacement actuel | Variable future | Type |
|---|---|---|---|---|
| ID du Service Account GCP | `app-gsa-dev` | `terraform.tfvars` | `iam.gcp_service_account_id` | Paramètre |
| Nom d’affichage | `Application GSA for dev environment` | `terraform.tfvars` | `iam.gcp_service_account_display_name` | Paramètre |
| Rôle Storage | `roles/storage.objectAdmin` | `terraform.tfvars` | `iam.roles` | Paramètre |
| Rôle Artifact Registry | `roles/artifactregistry.reader` | `terraform.tfvars` | `iam.roles` | Paramètre |
| Namespace Kubernetes lié | `default` | `terraform.tfvars` | `iam.kubernetes_namespace` | Paramètre |
| Kubernetes Service Account | `app-ksa` | `terraform.tfvars` | `iam.kubernetes_service_account_name` | Paramètre |
| Rôle Workload Identity | `roles/iam.workloadIdentityUser` | module IAM | Valeur commune |
| Workload Identity member | Construit automatiquement | module IAM | Calculé automatiquement | Valeur calculée |

