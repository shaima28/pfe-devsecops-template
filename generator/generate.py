from pathlib import Path
import shutil
import sys
import traceback

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined


ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT_DIR / "config" / "project-config.yaml"
TEMPLATES_DIR = ROOT_DIR / "templates"
GENERATED_DIR = ROOT_DIR / "generated"


def load_config(config_path: Path) -> dict:
    """Lire et valider le fichier de configuration YAML."""

    if not config_path.exists():
        raise FileNotFoundError(
            f"Fichier de configuration introuvable : {config_path}"
        )

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError(
            "Le fichier project-config.yaml doit contenir "
            "un objet YAML principal."
        )

    if "project" not in config:
        raise ValueError(
            "La section 'project' est absente de project-config.yaml."
        )

    if "name" not in config["project"]:
        raise ValueError(
            "La propriété 'project.name' est absente "
            "de project-config.yaml."
        )

    return config


def create_jinja_environment() -> Environment:
    """Créer l'environnement Jinja2 utilisé pour générer les fichiers."""

    if not TEMPLATES_DIR.exists():
        raise FileNotFoundError(
            f"Dossier des templates introuvable : {TEMPLATES_DIR}"
        )

    return Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        undefined=StrictUndefined,
        keep_trailing_newline=True,
        autoescape=False,
        trim_blocks=True,
        lstrip_blocks=True,
    )


def prepare_output_directory(config: dict) -> Path:
    """Créer le dossier de sortie du projet généré."""

    project_name = config["project"]["name"]

    if not isinstance(project_name, str) or not project_name.strip():
        raise ValueError(
            "La propriété 'project.name' doit contenir un nom valide."
        )

    output_directory = GENERATED_DIR / project_name.strip()

    if output_directory.exists():
        shutil.rmtree(output_directory)

    output_directory.mkdir(parents=True, exist_ok=True)

    return output_directory


def render_template(
    jinja_environment: Environment,
    template_path: str,
    output_path: Path,
    config: dict,
    extra_context: dict | None = None,
) -> None:
    """Générer un fichier à partir d'un template Jinja2."""

    template = jinja_environment.get_template(template_path)

    render_context = {
        "config": config,
        **config,
    }

    if extra_context:
        render_context.update(extra_context)

    rendered_content = template.render(**render_context)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    output_path.write_text(
        rendered_content,
        encoding="utf-8",
    )

    relative_output_path = output_path.relative_to(ROOT_DIR)

    print(f"[GÉNÉRÉ] {relative_output_path}")


def generate_application_files(
    jinja_environment: Environment,
    output_directory: Path,
    config: dict,
) -> None:
    """Générer les workflows et fichiers applicatifs."""

    ci_config = config.get("ci", {})
    cd_config = config.get("cd", {})
    docker_config = config.get("docker", {})
    application_config = config.get("application", {})

    if ci_config.get("enabled", False):
        render_template(
            jinja_environment=jinja_environment,
            template_path="application/workflows/ci.yml.j2",
            output_path=(
                output_directory
                / ".github"
                / "workflows"
                / "ci.yml"
            ),
            config=config,
        )
    else:
        print("[IGNORÉ] Workflow CI désactivé.")

    if cd_config.get("enabled", False):
        render_template(
            jinja_environment=jinja_environment,
            template_path="application/workflows/cd.yml.j2",
            output_path=(
                output_directory
                / cd_config["workflow_file"]
            ),
            config=config,
        )
    else:
        print("[IGNORÉ] Workflow CD désactivé.")

    dockerfile_path = docker_config.get(
        "dockerfile_path",
        "Dockerfile",
    )

    if (
        dockerfile_path
        and application_config.get("base_image")
    ):
        render_template(
            jinja_environment=jinja_environment,
            template_path="application/container/Dockerfile.j2",
            output_path=(
                output_directory
                / dockerfile_path
            ),
            config=config,
        )

        render_template(
            jinja_environment=jinja_environment,
            template_path="application/container/dockerignore.j2",
            output_path=output_directory / ".dockerignore",
            config=config,
        )
    else:
        print("[IGNORÉ] Configuration Docker incomplète.")
def generate_infrastructure_files(
    jinja_environment: Environment,
    output_directory: Path,
    config: dict,
) -> None:
    """Générer l'infrastructure GCP avec Terraform."""

    terraform_config = config.get("terraform", {})

    if not terraform_config:
        print("[IGNORÉ] Configuration Terraform absente.")
        return

    terraform_directory = (
        output_directory
        / "infrastructure"
        / "terraform"
    )

    terraform_templates = {
        "versions.tf.j2": "versions.tf",
        "providers.tf.j2": "providers.tf",
        "variables.tf.j2": "variables.tf",
        "apis.tf.j2": "apis.tf",
        "network.tf.j2": "network.tf",
        "gke.tf.j2": "gke.tf",
        "artifact-registry.tf.j2": "artifact-registry.tf",
        "storage.tf.j2": "storage.tf",
        "iam.tf.j2": "iam.tf",
        "outputs.tf.j2": "outputs.tf",
        "terraform.tfvars.example.j2": "terraform.tfvars.example",
    }

    for template_filename, output_filename in terraform_templates.items():
        render_template(
            jinja_environment=jinja_environment,
            template_path=(
                f"infrastructure/terraform/{template_filename}"
            ),
            output_path=(
                terraform_directory
                / output_filename
            ),
            config=config,
        )

def generate_kubernetes_files(
    jinja_environment: Environment,
    output_directory: Path,
    config: dict,
) -> None:
    """Générer les manifests Kubernetes et les overlays Kustomize."""

    kubernetes_directory = output_directory / "k8s"
    base_directory = kubernetes_directory / "base"

    render_template(
        jinja_environment=jinja_environment,
        template_path="kubernetes/base/deployment.yaml.j2",
        output_path=base_directory / "deployment.yaml",
        config=config,
    )

    render_template(
        jinja_environment=jinja_environment,
        template_path="kubernetes/base/service.yaml.j2",
        output_path=base_directory / "service.yaml",
        config=config,
    )

    render_template(
        jinja_environment=jinja_environment,
        template_path="kubernetes/base/kustomization.yaml.j2",
        output_path=base_directory / "kustomization.yaml",
        config=config,
    )

    environments = config.get("environments", {})

    if not environments:
        print("[IGNORÉ] Aucun environnement Kubernetes configuré.")
        return

    for environment_name, environment_config in environments.items():
        if not isinstance(environment_config, dict):
            print(
                f"[IGNORÉ] Configuration invalide pour "
                f"l'environnement '{environment_name}'."
            )
            continue

        if not environment_config.get("enabled", False):
            print(
                f"[IGNORÉ] Environnement Kubernetes "
                f"'{environment_name}' désactivé."
            )
            continue

        render_template(
            jinja_environment=jinja_environment,
            template_path=(
                "kubernetes/overlays/kustomization.yaml.j2"
            ),
            output_path=(
                kubernetes_directory
                / "overlays"
                / environment_name
                / "kustomization.yaml"
            ),
            config=config,
            extra_context={
                "environment_name": environment_name,
                "environment_config": environment_config,
            },
        )

def generate_istio_files(
    jinja_environment: Environment,
    output_directory: Path,
    config: dict,
) -> None:
    """Générer l'installation et les ressources Istio."""

    features = config.get("features", {})
    istio_config = config.get("istio", {})
    networking_config = config.get("networking", {})
    environments = config.get("environments", {})

    istio_enabled = (
        features.get("istio", False)
        and istio_config.get("enabled", False)
    )

    if not istio_enabled:
        print("[IGNORÉ] Istio désactivé.")
        return

    if not environments:
        print("[IGNORÉ] Aucun environnement configuré pour Istio.")
        return

    istio_directory = (
        output_directory
        / "service-mesh"
        / "istio"
    )

    # Script d'installation Helm d'Istio
    render_template(
        jinja_environment=jinja_environment,
        template_path="service-mesh/istio/install.ps1.j2",
        output_path=istio_directory / "install.ps1",
        config=config,
    )

    networking_enabled = networking_config.get("enabled", False)

    for environment_name, environment_config in environments.items():
        if not isinstance(environment_config, dict):
            print(
                f"[IGNORÉ] Configuration Istio invalide pour "
                f"l'environnement '{environment_name}'."
            )
            continue

        if not environment_config.get("enabled", False):
            print(
                f"[IGNORÉ] Environnement Istio "
                f"'{environment_name}' désactivé."
            )
            continue

        environment_istio_directory = (
            output_directory
            / "k8s"
            / "overlays"
            / environment_name
            / "istio"
        )

        extra_context = {
            "environment_name": environment_name,
            "environment_config": environment_config,
        }

        # Namespace applicatif avec injection Istio
        render_template(
            jinja_environment=jinja_environment,
            template_path=(
                "service-mesh/istio/namespace.yaml.j2"
            ),
            output_path=(
                environment_istio_directory
                / "namespace.yaml"
            ),
            config=config,
            extra_context=extra_context,
        )

        # Activation du mTLS
        render_template(
            jinja_environment=jinja_environment,
            template_path=(
                "service-mesh/istio/"
                "peer-authentication.yaml.j2"
            ),
            output_path=(
                environment_istio_directory
                / "peer-authentication.yaml"
            ),
            config=config,
            extra_context=extra_context,
        )

        # Gateway et VirtualService uniquement si
        # l'exposition réseau est activée
        if networking_enabled:
            render_template(
                jinja_environment=jinja_environment,
                template_path=(
                    "service-mesh/istio/gateway.yaml.j2"
                ),
                output_path=(
                    environment_istio_directory
                    / "gateway.yaml"
                ),
                config=config,
                extra_context=extra_context,
            )

            render_template(
                jinja_environment=jinja_environment,
                template_path=(
                    "service-mesh/istio/"
                    "virtual-service.yaml.j2"
                ),
                output_path=(
                    environment_istio_directory
                    / "virtual-service.yaml"
                ),
                config=config,
                extra_context=extra_context,
            )
        else:
            print(
                f"[IGNORÉ] Gateway et VirtualService "
                f"pour '{environment_name}' : "
                f"networking désactivé."
            )
def generate_gitops_files(
    jinja_environment: Environment,
    output_directory: Path,
    config: dict,
) -> None:
    """Générer les applications Argo CD pour chaque environnement."""

    features = config.get("features", {})
    gitops_config = config.get("gitops", {})
    argocd_config = config.get("argocd", {})
    environments = config.get("environments", {})

    gitops_enabled = (
        features.get("argocd", False)
        and gitops_config.get("enabled", False)
        and argocd_config.get("enabled", False)
    )

    if not gitops_enabled:
        print("[IGNORÉ] Génération Argo CD désactivée.")
        return

    if not environments:
        print("[IGNORÉ] Aucun environnement GitOps configuré.")
        return

    applications_directory = gitops_config.get(
        "applications_directory",
        "apps",
    )

    for environment_name, environment_config in environments.items():
        if not isinstance(environment_config, dict):
            print(
                f"[IGNORÉ] Configuration GitOps invalide pour "
                f"l'environnement '{environment_name}'."
            )
            continue

        if not environment_config.get("enabled", False):
            print(
                f"[IGNORÉ] Application Argo CD "
                f"'{environment_name}' désactivée."
            )
            continue

        render_template(
            jinja_environment=jinja_environment,
            template_path="gitops/argocd/application.yaml.j2",
            output_path=(
                output_directory
                / applications_directory
                / environment_name
                / "application.yaml"
            ),
            config=config,
            extra_context={
                "environment_name": environment_name,
                "environment_config": environment_config,
            },
        )

def generate_kubernetes_security_files(
    jinja_environment: Environment,
    output_directory: Path,
    config: dict,
) -> None:
    """Générer les ressources de sécurité Kubernetes."""

    features = config.get("features", {})
    iam_config = config.get("iam", {})
    kyverno_config = config.get("kyverno", {})
    environments = config.get("environments", {})

    security_directory = output_directory / "security"

    if iam_config.get("enabled", False):
        for environment_name, environment_config in environments.items():
            if not isinstance(environment_config, dict):
                continue

            if not environment_config.get("enabled", False):
                continue

            environment_security_directory = (
                output_directory
                / "k8s"
                / "overlays"
                / environment_name
                / "security"
            )

            extra_context = {
                "environment_name": environment_name,
                "environment_config": environment_config,
            }

            render_template(
                jinja_environment=jinja_environment,
                template_path=(
                    "security/kubernetes/rbac/"
                    "service-account.yaml.j2"
                ),
                output_path=(
                    environment_security_directory
                    / "service-account.yaml"
                ),
                config=config,
                extra_context=extra_context,
            )

            render_template(
                jinja_environment=jinja_environment,
                template_path=(
                    "security/kubernetes/rbac/role.yaml.j2"
                ),
                output_path=(
                    environment_security_directory
                    / "role.yaml"
                ),
                config=config,
                extra_context=extra_context,
            )

            render_template(
                jinja_environment=jinja_environment,
                template_path=(
                    "security/kubernetes/rbac/"
                    "role-binding.yaml.j2"
                ),
                output_path=(
                    environment_security_directory
                    / "role-binding.yaml"
                ),
                config=config,
                extra_context=extra_context,
            )

            render_template(
                jinja_environment=jinja_environment,
                template_path=(
                    "security/kubernetes/network/"
                    "network-policy.yaml.j2"
                ),
                output_path=(
                    environment_security_directory
                    / "network-policy.yaml"
                ),
                config=config,
                extra_context=extra_context,
            )
    else:
        print("[IGNORÉ] IAM et RBAC Kubernetes désactivés.")

    kyverno_enabled = (
        features.get("kyverno", False)
        and kyverno_config.get("enabled", False)
    )

    if not kyverno_enabled:
        print("[IGNORÉ] Politiques Kyverno désactivées.")
        return

    policies = kyverno_config.get("policies", {})
    kyverno_output_directory = security_directory / "kyverno"

    policy_templates = {
        "allowed_registry": "allowed-registry.yaml.j2",
        "disallow_latest": "disallow-latest.yaml.j2",
        "disallow_root": "disallow-root.yaml.j2",
        "require_resources": "require-resources.yaml.j2",
        "require_security_context": (
            "require-security-context.yaml.j2"
        ),
    }

    for policy_name, template_filename in policy_templates.items():
        policy_config = policies.get(policy_name, {})

        if not policy_config.get("enabled", False):
            print(
                f"[IGNORÉ] Politique Kyverno "
                f"'{policy_name}' désactivée."
            )
            continue

        output_filename = template_filename.replace(".j2", "")

        render_template(
            jinja_environment=jinja_environment,
            template_path=(
                f"security/kyverno/{template_filename}"
            ),
            output_path=(
                kyverno_output_directory
                / output_filename
            ),
            config=config,

        )
def generate_observability_files(
    jinja_environment: Environment,
    output_directory: Path,
    config: dict,
) -> None:
    """Générer les fichiers Prometheus et Grafana."""

    features = config.get("features", {})
    monitoring_config = config.get("monitoring", {})

    observability_enabled = (
        features.get("observability", False)
        and monitoring_config.get("enabled", False)
    )

    if not observability_enabled:
        print("[IGNORÉ] Observabilité désactivée.")
        return

    observability_directory = (
        output_directory
        / "observability"
        / "kube-prometheus-stack"
    )

    render_template(
        jinja_environment=jinja_environment,
        template_path=(
            "observability/kube-prometheus-stack/"
            "namespace.yaml.j2"
        ),
        output_path=(
            observability_directory
            / "namespace.yaml"
        ),
        config=config,
    )

    render_template(
        jinja_environment=jinja_environment,
        template_path=(
            "observability/kube-prometheus-stack/"
            "values.yaml.j2"
        ),
        output_path=(
            observability_directory
            / "values.yaml"
        ),
        config=config,
    )

    render_template(
        jinja_environment=jinja_environment,
        template_path=(
            "observability/kube-prometheus-stack/"
            "install.ps1.j2"
        ),
        output_path=(
            observability_directory
            / "install.ps1"
        ),
        config=config,
    )       
def generate_security_files(
    jinja_environment: Environment,
    output_directory: Path,
    config: dict,
) -> None:
    """Générer les fichiers SAST et DAST selon la configuration."""

    features = config.get("features", {})
    security_testing = config.get("security_testing", {})

    sast_config = security_testing.get("sast", {})
    dast_config = security_testing.get("dast", {})

    sast_enabled = (
        features.get("sast", False)
        and sast_config.get("enabled", False)
    )

    dast_enabled = (
        features.get("dast", False)
        and dast_config.get("enabled", False)
    )

    if sast_enabled:
        render_template(
            jinja_environment=jinja_environment,
            template_path=(
                "security/sast/"
                "sonar-project.properties.j2"
            ),
            output_path=(
                output_directory
                / "sonar-project.properties"
            ),
            config=config,
        )
    else:
        print("[IGNORÉ] SAST désactivé.")

    if dast_enabled:
        render_template(
            jinja_environment=jinja_environment,
            template_path="security/dast/dast.yml.j2",
            output_path=(
                output_directory
                / ".github"
                / "workflows"
                / "dast.yml"
            ),
            config=config,
        )
    else:
        print("[IGNORÉ] DAST désactivé.")


def main() -> None:
    """Point d'entrée principal du générateur."""

    try:
        print("Chargement de la configuration...")

        config = load_config(CONFIG_FILE)

        print("Préparation du dossier de sortie...")

        output_directory = prepare_output_directory(config)

        print("Initialisation de Jinja2...")

        jinja_environment = create_jinja_environment()

        print("Génération des fichiers applicatifs...")

        generate_application_files(
            jinja_environment=jinja_environment,
            output_directory=output_directory,
            config=config,
        )
        print("Génération de l'infrastructure Terraform...")

        generate_infrastructure_files(
            jinja_environment=jinja_environment,
            output_directory=output_directory,
            config=config,
        )

        print("Génération des manifests Kubernetes...")

        generate_kubernetes_files(
            jinja_environment=jinja_environment,
            output_directory=output_directory,
            config=config,
        )
        print("Génération des ressources Istio...")

        generate_istio_files(
            jinja_environment=jinja_environment,
            output_directory=output_directory,
            config=config,
        )

        print("Génération des ressources GitOps...")

        generate_gitops_files(
            jinja_environment=jinja_environment,
            output_directory=output_directory,
            config=config,
        )

        print("Génération des politiques de sécurité Kubernetes...")

        generate_kubernetes_security_files(
            jinja_environment=jinja_environment,
            output_directory=output_directory,
            config=config,
        )
        print("Génération des fichiers d'observabilité...")

        generate_observability_files(
            jinja_environment=jinja_environment,
            output_directory=output_directory,
            config=config,
        )
        print("Génération des fichiers SAST et DAST...")

        generate_security_files(
            jinja_environment=jinja_environment,
            output_directory=output_directory,
            config=config,
        )

        print()
        print("Génération terminée avec succès.")
        print(f"Dossier de sortie : {output_directory}")

    except (
        FileNotFoundError,
        KeyError,
        ValueError,
        yaml.YAMLError,
    ) as error:
        print(
            f"[ERREUR] {error}",
            file=sys.stderr,
        )
        sys.exit(1)

    except Exception as error:
        print(
            f"[ERREUR INATTENDUE] {error}",
            file=sys.stderr,
        )

        traceback.print_exc()

        sys.exit(1)


if __name__ == "__main__":
    main()