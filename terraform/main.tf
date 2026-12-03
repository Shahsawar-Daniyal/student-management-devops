# Infrastructure for the Student Management System, provisioned in Docker.
# Resources: network, volume, 2 images, 2 containers.

locals {
  prefix = "sms-${var.environment}"
}

# 1. Private network so the app can reach the database by name
resource "docker_network" "app_network" {
  name = "${local.prefix}-network"
}

# 2. Persistent volume for the database files
resource "docker_volume" "db_data" {
  name = "${local.prefix}-db-data"
}

# 3. PostgreSQL image and container
resource "docker_image" "postgres" {
  name         = "postgres:16-alpine"
  keep_locally = true
}

resource "docker_container" "db" {
  name    = "${local.prefix}-db"
  image   = docker_image.postgres.image_id
  restart = "unless-stopped"

  env = [
    "POSTGRES_DB=${var.db_name}",
    "POSTGRES_USER=${var.db_user}",
    "POSTGRES_PASSWORD=${var.db_password}",
  ]

  volumes {
    volume_name    = docker_volume.db_data.name
    container_path = "/var/lib/postgresql/data"
  }

  networks_advanced {
    name    = docker_network.app_network.name
    aliases = ["db"]
  }

  healthcheck {
    test     = ["CMD-SHELL", "pg_isready -U ${var.db_user} -d ${var.db_name}"]
    interval = "5s"
    timeout  = "5s"
    retries  = 10
  }

  # Terraform waits until the database is healthy before continuing
  wait         = true
  wait_timeout = 120
}

# 4. Application image, built from the project's Dockerfile
resource "docker_image" "app" {
  # Separate image name so "terraform destroy" never removes the Compose image
  name = "${local.prefix}-app:${var.app_image_tag}"

  build {
    context = "${path.module}/.."
  }

  # Rebuild the image when the application code changes
  triggers = {
    source_hash = sha1(join("", [
      for f in fileset("${path.module}/../app", "**") : filesha1("${path.module}/../app/${f}")
    ]))
  }
}

# 5. Application container
resource "docker_container" "app" {
  name    = "${local.prefix}-web"
  image   = docker_image.app.image_id
  restart = "unless-stopped"

  env = [
    "DATABASE_URL=postgresql+psycopg2://${var.db_user}:${var.db_password}@db:5432/${var.db_name}",
    "APP_VERSION=${var.app_image_tag}",
  ]

  ports {
    internal = 5000
    external = var.app_external_port
  }

  networks_advanced {
    name = docker_network.app_network.name
  }

  healthcheck {
    test     = ["CMD", "python", "-c", "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')"]
    interval = "5s"
    timeout  = "5s"
    retries  = 5
  }

  # Created only after the database container is healthy
  depends_on   = [docker_container.db]
  wait         = true
  wait_timeout = 120
}
