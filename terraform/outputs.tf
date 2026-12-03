output "app_url" {
  description = "URL of the deployed application"
  value       = "http://localhost:${var.app_external_port}"
}

output "app_container_name" {
  description = "Name of the application container"
  value       = docker_container.app.name
}

output "db_container_name" {
  description = "Name of the database container"
  value       = docker_container.db.name
}

output "network_name" {
  description = "Docker network shared by the containers"
  value       = docker_network.app_network.name
}

output "db_volume_name" {
  description = "Docker volume that stores the database"
  value       = docker_volume.db_data.name
}
