terraform {
  required_version = ">= 1.5.0"

  required_providers {
    # Local, free infrastructure provider: manages resources in Docker
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {
  # Linux / macOS / WSL. On Windows Docker Desktop (without WSL) use:
  # host = "npipe:////./pipe/docker_engine"
  host = var.docker_host
}
