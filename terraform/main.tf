terraform {
    required_providers {
        aws = {
            source = "hashicorp/aws"
            version = "~> 5.0"
        }
    }
}

provider "aws" {
    region                      = "us-east-1"
    access_key                  = "test"
    secret_key                  = "test"
    skip_credentials_validation = true
    skip_metadata_api_check     = true
    skip_requesting_account_id  = true
    s3_use_path_style           = true


    endpoints {
        s3        = "http://localhost:4566"
        dynamodb  = "http://localhost:4566"
        iam       = "http://localhost:4566"
        lambda    = "http://localhost:4566"
        ec2       = "http://localhost:4566"

        # for more services
    }
}

resource "aws_security_group" "app_sg" {
    name        = "app-sg"
    description = "Allow HTTP and SSH"

    ingress {
        from_port   = 5000
        to_port     = 5000
        protocol    = "tcp"
        cidr_blocks = ["0.0.0.0/0"]  
    }
    ingress {
        from_port   = 22
        to_port     = 22
        protocol    = "tcp"
        cidr_blocks = ["0.0.0.0/0"]
    }
    egress {
        from_port   = 0
        to_port     = 0
        protocol    = "-1"
        cidr_blocks = ["0.0.0.0/0"]
    }
}

resource "aws_iam_role" "ec2_role" {
    name = "ec2-app-role"
    assume_role_policy = jsonencode({
        version = "2012-10-17"
        Statement = [{
            Action = "sts:AssumeRole"
            Effect = "Allow"
            principal = {Service = "ec2.amazonaws.com"}
        }]
    })
}

resource "aws_iam_instance_profile" "ec2_profile" {
    name = "ec2-app-profile"
    role = aws_iam_role.ec2_role.name
}

resource "aws_instance" "app_server" {
    ami                     = "ami-amazonlinux2"
    instance_type           = "t2.micro"
    vpc_security_group_ids  = [aws_security_group.app_sg.id]
    iam_instance_profile    = aws_iam_instance_profile.ec2_profile.name


user_data = <<-EOF
    #!/bin/bash
    #Docker
    yum update -y
    yum install -y docker
    systemctl start docker
    systemctl enable docker
    usermod -aG docker ec2-user
    docker run -d -p 5000:5000 --name my-app your-dockerhub-username/two-tier-app:latest
  EOF

  tags = {
    Name = "two-tier-app-server"
  }
}