variable "aws_region" {
  type        = string
  description = "The AWS region to create resources in."
  default     = "us-west-2"
}

variable "instance_type" {
  type        = string
  description = "The instance type for the EC2 instance."
  default     = "t2.micro"
}
