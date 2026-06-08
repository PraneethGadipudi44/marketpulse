terraform {
  required_version = ">= 1.6.0"
  required_providers {
    local = {
      source  = "hashicorp/local"
      version = "~> 2.4"
    }
  }
}

# ── Local directory scaffold ─────────────────────────────────────────────────
# This creates the data layer directories declaratively.
# In a cloud variant, swap local_file for aws_s3_bucket / google_storage_bucket.

resource "local_file" "bronze_readme" {
  filename = "${path.root}/../data/bronze/.gitkeep"
  content  = ""
}

resource "local_file" "silver_readme" {
  filename = "${path.root}/../data/silver/.gitkeep"
  content  = ""
}

resource "local_file" "gold_readme" {
  filename = "${path.root}/../data/gold/.gitkeep"
  content  = ""
}

# ── Environment config ────────────────────────────────────────────────────────
resource "local_file" "env_config" {
  filename = "${path.root}/../.env.generated"
  content  = <<-EOT
    MARKETPULSE_DB=${var.db_path}
    BRONZE_DIR=${var.bronze_dir}
  EOT
}
