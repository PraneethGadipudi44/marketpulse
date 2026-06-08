variable "db_path" {
  description = "Path to the DuckDB database file"
  type        = string
  default     = "../marketpulse.duckdb"
}

variable "bronze_dir" {
  description = "Path to Bronze layer Parquet files"
  type        = string
  default     = "../data/bronze"
}
