variable "docker_host" {
  description = "Docker daemon address"
  type        = string
  default     = "unix:///var/run/docker.sock"
}

variable "environment" {
  description = "Deployment environment name, used in resource names"
  type        = string
  default     = "staging"
}

variable "app_image_tag" {
  description = "Tag for the application Docker image"
  type        = string
  default     = "1.0.0"
}

variable "app_external_port" {
  description = "Host port on which the application is exposed"
  type        = number
  default     = 8080

  validation {
    condition     = var.app_external_port > 1024 && var.app_external_port < 65536
    error_message = "Port must be between 1025 and 65535."
  }
}

variable "db_name" {
  description = "PostgreSQL database name"
  type        = string
  default     = "studentdb"
}

variable "db_user" {
  description = "PostgreSQL user"
  type        = string
  default     = "sms_user"
}

variable "db_password" {
  description = "PostgreSQL password"
  type        = string
  sensitive   = true
}
