
# Cezzis.com Bootstrapper

This repository provides a bootstrapper for Cezzis.com, designed to facilitate the setup, configuration, and management of local development environments for Cezzis.com services. The bootstrapper automates the provisioning of essential infrastructure components, messaging systems, and storage solutions, enabling developers to quickly start and test Cezzis.com applications locally.

## Features

- **Automated Infrastructure Setup:**
	- Kafka
	- RabbitMQ
	- Azure Blob Storage
- **Modular Architecture:**
	- Organized by domain, infrastructure, and application layers
	- Extensible command structure for provisioning and configuration
- **Exception Handling & Observability:**
	- Global exception handler
	- OpenTelemetry integration for tracing
- **Configuration Management:**
	- Centralized options for each service
	- Easy customization for local development

## Usage

The bootstrapper provides a runtime process to create and configure instances of Kafka, RabbitMQ, and Azure Blob Storage. Each command is modular and can be extended or customized for additional services.

## Getting Started

### Prerequisites
- Python 3.12 through 3.14
- Poetry for dependency management
- Access to the local Kubernetes and Dapr development environment when using the recommended debug workflow

### Install Poetry

Install Poetry once for your Ubuntu user. You can run these commands from any directory:

```bash
sudo apt update
sudo apt install -y pipx
pipx ensurepath
```

Open a new terminal, then install Poetry and verify it:

```bash
pipx install poetry
poetry --version
```

`pipx` keeps Poetry and its own dependencies separate from the system Python and from project dependencies.

### Installation

Run the following commands from this repository's root directory, where `pyproject.toml` is located:

```bash
cd ~/Github/cezzis-com-accounts-api
poetry config virtualenvs.in-project true
poetry env use python3
```

This creates a separate `.venv` directory in the repository. Repeat these project setup commands for each Poetry repository; do not repeat the Poetry installation.

Install dependencies using the standard repository workflow:

```bash
make install
```

## ArgoCD Installation

Install the ArgoCD Application and ImageUpdater CR:

### K8s Cloud Sync (prod)
```shell
# Install the ArgoCD Application
kubectl apply -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-local-bootstrapper/refs/heads/main/.iac/argocd/cezzis-com-local-bootstrapper-cloudsync.yaml

# Install the ImageUpdater CR (manages automatic image updates)
kubectl apply -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-local-bootstrapper/refs/heads/main/.iac/argocd/image-updater-cloudsync.yaml

# Delete the ArgoCD Application
kubectl delete -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-local-bootstrapper/refs/heads/main/.iac/argocd/cezzis-com-local-bootstrapper-cloudsync.yaml

# Delete the ImageUpdater CR (manages automatic image updates)
kubectl delete -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-local-bootstrapper/refs/heads/main/.iac/argocd/image-updater-cloudsync.yaml

```

### K8s Loc
```shell
# Install the ArgoCD Application
kubectl apply -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-local-bootstrapper/refs/heads/main/.iac/argocd/cezzis-com-local-bootstrapper-loc.yaml

# Install the ImageUpdater CR (manages automatic image updates)
kubectl apply -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-local-bootstrapper/refs/heads/main/.iac/argocd/image-updater-loc.yaml

# Delete the ArgoCD Application
kubectl delete -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-local-bootstrapper/refs/heads/main/.iac/argocd/cezzis-com-local-bootstrapper-loc.yaml

# Delete the ImageUpdater CR (manages automatic image updates)
kubectl delete -f https://raw.githubusercontent.com/mtnvencenzo/cezzis-com-local-bootstrapper/refs/heads/main/.iac/argocd/image-updater-loc.yaml

```

## Troubleshooting

### Stuck bootstrapper Jobs after an image update

When the image updater bumps the bootstrapper image, ArgoCD force-replaces the bootstrapper Jobs (`Replace=true,Force=true`). On k3s (v1.35.x) the job controller can orphan the recreated Jobs: they stay at `Running 0/1` with no pods, the ArgoCD apps remain on "Progressing", and the topology the bootstrapper declares (RabbitMQ exchanges, queues and bindings) never appears.

Delete the stuck Jobs; ArgoCD's self-heal recreates them and they complete within seconds:

```shell
# Delete the stuck bootstrapper Jobs (safe: ArgoCD recreates them via selfHeal)
kubectl delete job -n cezzis cezzis-com-local-bootstrapper cezzis-com-local-bootstrapper-cloudsync

# Verify: both jobs should show Complete 1/1 and both apps Synced + Healthy
kubectl get jobs -n cezzis
kubectl get applications.argoproj.io -n argocd
```

## License
This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.
